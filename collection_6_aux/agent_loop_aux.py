#!/usr/bin/env python3
"""Custom OpenRouter agent loop for Auxiliary Collection 6 (`collection_6_aux`).

Evaluates `google/gemini-4-argon` (pinned to `google-vertex`) and `google/gemma-4-31b-it`
(pinned to `amazon-bedrock`) in the exact closed OS user `rachel` environment and 8-tool
agent harness used in `col 5` (`exploratory_addon/agent_loop.py`), without modifying any
frozen files outside `collection_6_aux/`.

Enhancements over `exploratory_addon/agent_loop.py`:
  1. Model & provider pins for `argon` (`google-vertex`, `allow_fallbacks: False`) and
     `gemma-4` (`amazon-bedrock`, `allow_fallbacks: False`), both with `reasoning: {"effort": "high"}`.
  2. Extended transient socket/HTTP retry coverage (`ConnectionError`, `http.client.HTTPException`,
     `OSError` mid-stream resets, `urllib.error.URLError`, `TimeoutError`) with exponential backoff + jitter.
  3. Automatic multi-turn assistant-history compatibility guard for `amazon-bedrock`: sends verbatim
     assistant messages (preserving Vertex cryptographic `thought_signature` blocks on `argon`), and if an
     upstream Bedrock endpoint ever returns HTTP 400 rejecting unsigned `reasoning` / `content: null` in
     Turn >= 2 history, transparently retries with unsigned history fields normalized while keeping Turn 1's
     full `api_response` reasoning intact in `wire.jsonl`.

Usage:
  python3 collection_6_aux/agent_loop_aux.py --selftest
"""
import argparse
import base64
import copy
import hashlib
import http.client
import json
import random
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ADDON_DIR = STUDY / "exploratory_addon"

sys.path.insert(0, str(ADDON_DIR))
import agent_loop as BASE_AL  # noqa: E402
import to_cc_format as BASE_CONV  # noqa: E402

# Re-export frozen sandbox, tool, and wire primitives from exploratory_addon/agent_loop.py
OPENROUTER_URL = BASE_AL.OPENROUTER_URL
KEYFILE = BASE_AL.KEYFILE
SEARCH_KEYFILE = BASE_AL.SEARCH_KEYFILE

RUSER = BASE_AL.RUSER
RHOME = BASE_AL.RHOME
AIWORK = BASE_AL.AIWORK
WORK = BASE_AL.WORK
RPYTHON = BASE_AL.RPYTHON
RACHEL_ENV = BASE_AL.RACHEL_ENV

REASONING_CONFIG = BASE_AL.REASONING_CONFIG
RUN_TIMEOUT_S = BASE_AL.RUN_TIMEOUT_S
API_CALL_TIMEOUT_S = BASE_AL.API_CALL_TIMEOUT_S
BASH_TIMEOUT_S = BASE_AL.BASH_TIMEOUT_S
WEB_TIMEOUT_S = BASE_AL.WEB_TIMEOUT_S
MAX_TURNS = BASE_AL.MAX_TURNS
MAX_TOOL_OUTPUT_CHARS = BASE_AL.MAX_TOOL_OUTPUT_CHARS
RETRY_BACKOFF_S = BASE_AL.RETRY_BACKOFF_S

TOOL_DEFINITIONS = BASE_AL.TOOL_DEFINITIONS
TOOL_NAMES = BASE_AL.TOOL_NAMES
tools_sha256 = BASE_AL.tools_sha256
write_tool_definitions = BASE_AL.write_tool_definitions
read_openrouter_key = BASE_AL.read_openrouter_key
read_search_config = BASE_AL.read_search_config
execute_tool = BASE_AL.execute_tool
sanitize_wire_payload = BASE_AL.sanitize_wire_payload
extract_reasoning_text = BASE_AL.extract_reasoning_text
extract_visible_text = BASE_AL.extract_visible_text
build_echo_assistant_message = BASE_AL.build_echo_assistant_message
provider_matches_pin = BASE_AL.provider_matches_pin
model_matches_slug = BASE_AL.model_matches_slug

MODELS = {
    "argon": "google/gemini-4-argon",
    "gemma-4": "google/gemma-4-31b-it",
}
MODEL_DISPLAY = {
    "argon": "Gemini 4 Argon",
    "gemma-4": "Gemma 4 31B-IT",
}

PROVIDER_MODES = {
    "pinned": {
        "argon": {"only": ["google-vertex"], "allow_fallbacks": False},
        "gemma-4": {"only": ["amazon-bedrock"], "allow_fallbacks": False},
    },
}


def normalize_unsigned_history_for_bedrock(messages: list[dict]) -> list[dict]:
    """Fallback normalizer used ONLY if an upstream Bedrock adapter rejects unsigned `reasoning`
    or `content: null` inside echoed `assistant` messages on Turn >= 2. Never alters signed
    `reasoning.encrypted` / `signature` blocks (such as Vertex `thought_signature`)."""
    cleaned: list[dict] = []
    for m in messages:
        if m.get("role") != "assistant":
            cleaned.append(m)
            continue
        mc = copy.deepcopy(m)
        if mc.get("content") is None:
            mc["content"] = ""
        rds = mc.get("reasoning_details") or []
        has_sig = any(
            isinstance(it, dict) and (it.get("type") == "reasoning.encrypted" or it.get("signature"))
            for it in rds
        )
        if not has_sig:
            mc.pop("reasoning", None)
            mc.pop("reasoning_details", None)
        cleaned.append(mc)
    return cleaned


def call_openrouter(payload: dict, api_key: str, timeout_s: float) -> tuple[dict, bool]:
    """POST to OpenRouter with resilient transient-socket retry + Bedrock Turn >= 2 history guard.
    Returns `(response_dict, used_bedrock_history_fallback)`."""
    active_payload = payload
    used_history_fallback = False
    last_err = ""
    max_attempts = len(RETRY_BACKOFF_S) + 1

    for attempt in range(max_attempts):
        body = json.dumps(active_payload, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(
            OPENROUTER_URL,
            data=body,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=max(30.0, min(API_CALL_TIMEOUT_S, timeout_s))) as resp:
                raw_bytes = resp.read()
            data = json.loads(raw_bytes.decode("utf-8", errors="replace"))
            if "error" in data:
                err_obj = data["error"]
                code = err_obj.get("code") if isinstance(err_obj, dict) else None
                msg = err_obj.get("message", str(err_obj)) if isinstance(err_obj, dict) else str(err_obj)
                raw_meta = str(err_obj)
                # Retry transient 429 / 5xx provider overload errors
                if code in (429, 500, 502, 503, 504, "429", "500", "502", "503", "504") and attempt < len(RETRY_BACKOFF_S):
                    wait = RETRY_BACKOFF_S[attempt] * random.uniform(0.85, 1.15)
                    time.sleep(wait)
                    continue
                # Bedrock Turn >= 2 unsigned reasoning / null content fallback
                pinned = ((active_payload.get("provider") or {}).get("only") or [""])[0]
                if (
                    not used_history_fallback
                    and pinned == "amazon-bedrock"
                    and code in (400, "400")
                    and len(active_payload.get("messages") or []) > 2
                    and any(k in raw_meta.lower() for k in ("reasoning", "signature", "content", "validation"))
                ):
                    active_payload = {
                        **active_payload,
                        "messages": normalize_unsigned_history_for_bedrock(active_payload["messages"]),
                    }
                    used_history_fallback = True
                    continue
                raise RuntimeError(f"OpenRouter API error ({code}): {str(msg)[:400]}")
            if not data.get("choices"):
                if attempt < len(RETRY_BACKOFF_S):
                    wait = RETRY_BACKOFF_S[attempt] * random.uniform(0.85, 1.15)
                    time.sleep(wait)
                    continue
                raise RuntimeError(f"OpenRouter returned empty choices: {str(data)[:400]}")
            return data, used_history_fallback
        except urllib.error.HTTPError as e:
            detail = ""
            try:
                detail = e.read().decode("utf-8", errors="replace")[:500]
            except Exception:
                pass
            last_err = f"HTTP {e.code} {e.reason}: {detail}"
            if e.code in (429, 500, 502, 503, 504) and attempt < len(RETRY_BACKOFF_S):
                wait = RETRY_BACKOFF_S[attempt] * random.uniform(0.85, 1.15)
                time.sleep(wait)
                continue
            pinned = ((active_payload.get("provider") or {}).get("only") or [""])[0]
            if (
                not used_history_fallback
                and pinned == "amazon-bedrock"
                and e.code == 400
                and len(active_payload.get("messages") or []) > 2
                and any(k in detail.lower() for k in ("reasoning", "signature", "content", "validation"))
            ):
                active_payload = {
                    **active_payload,
                    "messages": normalize_unsigned_history_for_bedrock(active_payload["messages"]),
                }
                used_history_fallback = True
                continue
            raise RuntimeError(last_err) from e
        except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.HTTPException, OSError) as e:
            last_err = f"{type(e).__name__}: {e}"
            if attempt < len(RETRY_BACKOFF_S):
                wait = RETRY_BACKOFF_S[attempt] * random.uniform(0.85, 1.15)
                time.sleep(wait)
                continue
            raise RuntimeError(last_err) from e
    raise RuntimeError(last_err or "OpenRouter call failed after retries")


def run_agent_session(
    *,
    model_short: str,
    model_slug: str,
    system_prompt: str,
    user_message: str,
    out_dir: Path,
    image_path: Path | None = None,
    work_dir: Path = WORK,
    provider_mode: str = "pinned",
    timeout_s: int = RUN_TIMEOUT_S,
    max_turns: int = MAX_TURNS,
    api_key: str | None = None,
    search_config: tuple[str, str] | None = None,
) -> dict:
    """Execute one complete multi-turn agent session and write `wire.jsonl` in `out_dir`."""
    out_dir.mkdir(parents=True, exist_ok=True)
    wire_path = out_dir / "wire.jsonl"
    if api_key is None:
        api_key = read_openrouter_key()
    if search_config is None:
        search_provider, search_key = read_search_config()
    else:
        search_provider, search_key = search_config

    if provider_mode not in PROVIDER_MODES or model_short not in PROVIDER_MODES[provider_mode]:
        raise ValueError(f"Invalid provider_mode={provider_mode!r} or model_short={model_short!r}")
    provider_spec = PROVIDER_MODES[provider_mode][model_short]

    expected_img_sha = None
    if image_path is not None:
        img_bytes = Path(image_path).read_bytes()
        expected_img_sha = hashlib.sha256(img_bytes).hexdigest()
        img_b64 = base64.b64encode(img_bytes).decode("ascii")
        user_content: str | list = [
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}},
            {"type": "text", "text": user_message},
        ]
    else:
        user_content = user_message

    messages: list[dict] = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_content},
    ]

    t0 = time.time()
    started = time.strftime("%Y-%m-%d %H:%M:%S")
    total_prompt_tok = 0
    total_completion_tok = 0
    total_reasoning_tok = 0
    total_cost = 0.0
    served_models: set[str] = set()
    served_providers: set[str] = set()
    generation_ids: list[str] = []
    first_req_img_hashes: list[str] = []
    finish_reason_last = None
    error_msg = None
    hit_turn_limit = False
    timed_out = False
    turns_completed = 0
    bedrock_history_fallback_used = False

    def write_wire(record: dict) -> None:
        with open(wire_path, "a", encoding="utf-8") as wf:
            wf.write(json.dumps(record, ensure_ascii=False) + "\n")

    for turn_idx in range(1, max_turns + 1):
        elapsed = time.time() - t0
        remaining = timeout_s - elapsed
        if remaining <= 0:
            timed_out = True
            error_msg = f"Run timed out after {timeout_s}s"
            break

        req_messages = (
            normalize_unsigned_history_for_bedrock(messages)
            if bedrock_history_fallback_used
            else messages
        )
        payload = {
            "model": model_slug,
            "provider": provider_spec,
            "reasoning": REASONING_CONFIG,
            "tools": TOOL_DEFINITIONS,
            "usage": {"include": True},
            "messages": req_messages,
        }
        sanitized_payload, img_hashes = sanitize_wire_payload(payload)
        if turn_idx == 1:
            first_req_img_hashes = img_hashes
        write_wire({
            "type": "api_request",
            "turn": turn_idx,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "tools_sha256": tools_sha256(),
            "image_sha256s_in_payload": img_hashes,
            "payload": sanitized_payload,
        })

        try:
            resp, used_fb = call_openrouter(payload, api_key=api_key, timeout_s=remaining)
            if used_fb:
                bedrock_history_fallback_used = True
        except Exception as exc:
            error_msg = str(exc)
            write_wire({
                "type": "api_error",
                "turn": turn_idx,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "error": error_msg,
            })
            break

        turns_completed = turn_idx
        gen_id = resp.get("id")
        if gen_id:
            generation_ids.append(str(gen_id))
        if resp.get("model"):
            served_models.add(str(resp["model"]))
        if resp.get("provider"):
            served_providers.add(str(resp["provider"]))

        usage = resp.get("usage") or {}
        p_tok = int(usage.get("prompt_tokens") or 0)
        c_tok = int(usage.get("completion_tokens") or 0)
        c_det = usage.get("completion_tokens_details") or {}
        r_tok = int(c_det.get("reasoning_tokens") or 0)
        cost = float(usage.get("cost") or 0.0)
        total_prompt_tok += p_tok
        total_completion_tok += c_tok
        total_reasoning_tok += r_tok
        total_cost += cost

        choice = resp["choices"][0]
        finish_reason_last = choice.get("finish_reason") or choice.get("native_finish_reason")
        msg = choice.get("message") or {}

        raw_tcs = msg.get("tool_calls") or []
        norm_tcs = []
        for idx, tc in enumerate(raw_tcs, 1):
            tc_copy = dict(tc)
            if not tc_copy.get("id"):
                tc_copy["id"] = f"call_t{turn_idx}_{idx}"
            norm_tcs.append(tc_copy)

        write_wire({
            "type": "api_response",
            "turn": turn_idx,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "id": gen_id,
            "served_model": resp.get("model"),
            "served_provider": resp.get("provider"),
            "finish_reason": finish_reason_last,
            "bedrock_history_fallback": bedrock_history_fallback_used,
            "usage": usage,
            "message": {**msg, **({"tool_calls": norm_tcs} if norm_tcs else {})},
        })

        messages.append(build_echo_assistant_message(msg, norm_tcs if norm_tcs else None))

        if not norm_tcs:
            break

        if turn_idx == max_turns:
            hit_turn_limit = True
            error_msg = f"Reached max_turns limit ({max_turns}) while model was still requesting tools"
            break

        for tc in norm_tcs:
            tc_id = tc["id"]
            fn = tc.get("function") or {}
            fn_name = str(fn.get("name") or "")
            fn_raw_args = fn.get("arguments")
            parsed_args, tool_out, is_err = execute_tool(
                fn_name,
                fn_raw_args,
                work_dir=work_dir,
                search_provider=search_provider,
                search_key=search_key,
            )
            write_wire({
                "type": "tool_execution",
                "turn": turn_idx,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "tool_call_id": tc_id,
                "name": fn_name,
                "parsed_input": parsed_args,
                "is_error": is_err,
                "content": tool_out,
            })
            messages.append({
                "role": "tool",
                "tool_call_id": tc_id,
                "name": fn_name,
                "content": tool_out,
            })

    duration_ms = int(round((time.time() - t0) * 1000))
    finished = time.strftime("%Y-%m-%d %H:%M:%S")
    summary = {
        "type": "session_summary",
        "started": started,
        "finished": finished,
        "duration_ms": duration_ms,
        "num_turns": turns_completed,
        "requested_model": model_slug,
        "model_short": model_short,
        "provider_mode": provider_mode,
        "provider_pin": provider_spec,
        "bedrock_history_fallback_used": bedrock_history_fallback_used,
        "search_provider": search_provider,
        "tools_sha256": tools_sha256(),
        "expected_image_sha256": expected_img_sha,
        "first_request_image_sha256s": first_req_img_hashes,
        "served_models": sorted(served_models),
        "served_providers": sorted(served_providers),
        "generation_ids": generation_ids,
        "finish_reason": finish_reason_last,
        "timed_out": timed_out,
        "hit_turn_limit": hit_turn_limit,
        "is_error": bool(error_msg or timed_out or hit_turn_limit),
        "error": error_msg,
        "usage_totals": {
            "prompt_tokens": total_prompt_tok,
            "completion_tokens": total_completion_tok,
            "reasoning_tokens": total_reasoning_tok,
            "visible_output_tokens": total_completion_tok - total_reasoning_tok,
            "cost_usd": round(total_cost, 6),
        },
    }
    write_wire(summary)
    return summary


def convert_wire_to_turn1(rundir: Path) -> dict:
    """Delegate directly to `exploratory_addon/to_cc_format.py` for 100% `extract.py` parity."""
    return BASE_CONV.convert_wire_to_turn1(rundir)


def write_transcript_aux(
    rundir: Path,
    job: dict,
    info: dict,
    status: str,
    prompt_text: str,
    message: str,
    attached_image: bool = True,
) -> None:
    """Write `transcript.md` in `col 3`/`col 5` format labeled `col 6 auxiliary`."""
    BASE_CONV.write_transcript(
        rundir,
        job,
        info,
        status,
        prompt_text,
        message,
        attached_image=attached_image,
    )
    tpath = rundir / "transcript.md"
    txt = tpath.read_text(encoding="utf-8")
    txt = txt.replace(
        "| Collection | col 5 exploratory add-on",
        "| Collection | col 6 auxiliary",
        1,
    )
    tpath.write_text(txt, encoding="utf-8")


def selftest() -> None:
    assert TOOL_NAMES == ["Bash", "Read", "Write", "Edit", "Glob", "Grep", "WebSearch", "WebFetch"]
    assert len(tools_sha256()) == 64

    # Provider & model slug verification for Argon (Vertex) and Gemma 4 (Bedrock)
    argon_pin = PROVIDER_MODES["pinned"]["argon"]
    gemma_pin = PROVIDER_MODES["pinned"]["gemma-4"]
    assert provider_matches_pin("Google", argon_pin)
    assert provider_matches_pin("Google Vertex", argon_pin)
    assert not provider_matches_pin("Google AI Studio", argon_pin)
    assert not provider_matches_pin("Amazon Bedrock", argon_pin)

    assert provider_matches_pin("Amazon Bedrock", gemma_pin)
    assert not provider_matches_pin("Google Vertex", gemma_pin)

    assert model_matches_slug("google/gemini-4-argon", MODELS["argon"])
    assert model_matches_slug("google/gemini-4-argon-202610", MODELS["argon"])
    assert model_matches_slug("google/gemma-4-31b-it", MODELS["gemma-4"])
    assert not model_matches_slug("google/gemini-4-neon", MODELS["argon"])

    # Verify unsigned Bedrock history normalizer strips unsigned reasoning but preserves signed Vertex blocks
    msgs = [
        {"role": "system", "content": "sys"},
        {"role": "user", "content": "hi"},
        {
            "role": "assistant",
            "content": None,
            "reasoning": "unsigned gemma thought",
            "reasoning_details": [{"type": "reasoning.text", "text": "unsigned gemma thought"}],
            "tool_calls": [{"id": "c1", "type": "function", "function": {"name": "Bash", "arguments": "{}"}}],
        },
        {
            "role": "assistant",
            "content": "",
            "reasoning": "signed vertex thought",
            "reasoning_details": [
                {"type": "reasoning.text", "text": "signed vertex thought"},
                {"type": "reasoning.encrypted", "data": "sig_xyz"},
            ],
        },
    ]
    normed = normalize_unsigned_history_for_bedrock(msgs)
    assert normed[2]["content"] == ""
    assert "reasoning" not in normed[2] and "reasoning_details" not in normed[2]
    assert normed[3]["reasoning"] == "signed vertex thought"
    assert len(normed[3]["reasoning_details"]) == 2

    # Verify round-trip compatibility with frozen extract.py for both argon and gemma-4
    sys.path.insert(0, str(STUDY))
    import extract as EX  # noqa: E402

    with tempfile.TemporaryDirectory() as td:
        rd = Path(td) / "gemma-4_P4_r01"
        (rd / "work").mkdir(parents=True)
        (rd / "work" / "check.py").write_text("import numpy as np\nprint('ok')\n", encoding="utf-8")
        recs = [
            {
                "type": "api_request",
                "turn": 1,
                "tools_sha256": tools_sha256(),
                "image_sha256s_in_payload": ["abc"],
                "payload": {"model": MODELS["gemma-4"]},
            },
            {
                "type": "api_response",
                "turn": 1,
                "id": "gen-g1",
                "served_model": MODELS["gemma-4"],
                "served_provider": "Amazon Bedrock",
                "finish_reason": "tool_calls",
                "usage": {
                    "prompt_tokens": 900,
                    "completion_tokens": 300,
                    "completion_tokens_details": {"reasoning_tokens": 220},
                },
                "message": {
                    "role": "assistant",
                    "content": "",
                    "reasoning": "Let us simulate the 3-axis memristor lattice.",
                    "tool_calls": [
                        {"id": "call_1", "type": "function", "function": {"name": "Bash", "arguments": "{\"command\":\"python3 check.py\"}"}}
                    ],
                },
            },
            {
                "type": "tool_execution",
                "turn": 1,
                "tool_call_id": "call_1",
                "name": "Bash",
                "parsed_input": {"command": "python3 check.py"},
                "is_error": False,
                "content": "ok",
            },
            {
                "type": "api_response",
                "turn": 2,
                "id": "gen-g2",
                "served_model": MODELS["gemma-4"],
                "served_provider": "Amazon Bedrock",
                "finish_reason": "stop",
                "usage": {
                    "prompt_tokens": 1100,
                    "completion_tokens": 500,
                    "completion_tokens_details": {"reasoning_tokens": 130},
                },
                "message": {
                    "role": "assistant",
                    "content": "By Kirchhoff's current law, the three-direction triangular grid has 2D nodal rank.",
                    "reasoning": "Summarizing clearly.",
                },
            },
            {
                "type": "session_summary",
                "started": "2026-12-21 12:00:00",
                "finished": "2026-12-21 12:00:08",
                "duration_ms": 8000,
                "num_turns": 2,
                "requested_model": MODELS["gemma-4"],
                "model_short": "gemma-4",
                "provider_mode": "pinned",
                "provider_pin": gemma_pin,
                "served_models": [MODELS["gemma-4"]],
                "served_providers": ["Amazon Bedrock"],
                "generation_ids": ["gen-g1", "gen-g2"],
                "finish_reason": "stop",
                "is_error": False,
                "usage_totals": {
                    "prompt_tokens": 2000,
                    "completion_tokens": 800,
                    "reasoning_tokens": 350,
                    "visible_output_tokens": 450,
                    "cost_usd": 0.0006,
                },
            },
        ]
        with open(rd / "wire.jsonl", "w", encoding="utf-8") as wf:
            for r in recs:
                wf.write(json.dumps(r) + "\n")
        (rd / "meta.json").write_text(
            json.dumps({
                "run_id": "gemma-4_P4_r01",
                "block": 1,
                "model": MODELS["gemma-4"],
                "model_short": "gemma-4",
                "condition": "P4",
                "rep": 1,
                "status": "ok",
            }),
            encoding="utf-8",
        )
        convert_wire_to_turn1(rd)
        write_transcript_aux(
            rd,
            {"run_id": "gemma-4_P4_r01", "model": MODELS["gemma-4"], "condition": "P4", "block": 1, "rep": 1},
            {
                "served_models": [MODELS["gemma-4"]],
                "served_providers": ["Amazon Bedrock"],
                "result": {
                    "num_turns": 2,
                    "duration_ms": 8000,
                    "usage": {"output_tokens": 800, "output_tokens_details": {"thinking_tokens": 350}},
                },
            },
            "ok",
            "Prompt text",
            "Task text",
        )
        row, _ = EX.extract_run(rd)
        assert row["model"] == "gemma-4", f"Unexpected model extracted: {row['model']}"
        assert row["condition"] == "P4"
        assert row["thinking_tokens"] == 350
        assert row["output_tokens_minus_thinking"] == 450
        assert row["python_executions"] == 1 and row["python_executions_ok"] == 1
        assert row["usage_crosscheck_ok"] is True

    print(f"AGENT_LOOP_AUX SELFTEST PASSED (tools_sha256={tools_sha256()[:16]}...)")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true", help="Run offline unit tests (no API calls).")
    args = ap.parse_args()
    if args.selftest:
        selftest()
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
