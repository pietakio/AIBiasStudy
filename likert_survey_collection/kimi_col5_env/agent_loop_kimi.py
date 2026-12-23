#!/usr/bin/env python3
"""Custom OpenRouter/Fireworks agent loop for Kimi K3.1 Pro PI-18 collection
(`likert_survey_collection/kimi_col5_env`).

Evaluates `moonshotai/kimi-k3.1-pro` pinned strictly to Fireworks AI
(`provider: {"only": ["fireworks"], "allow_fallbacks": false}`) with:
  - `reasoning: {"effort": "high"}`
  - `temperature: 1.0`
  - `top_p: 0.95` (Moonshot/Fireworks locked thinking-mode `top_p`)
inside the exact closed OS user `rachel` environment and frozen 8-tool agent harness used in
`col 5` (`exploratory_addon/agent_loop.py`), without modifying any frozen files outside
`likert_survey_collection/kimi_col5_env/`.

Usage:
  python3 likert_survey_collection/kimi_col5_env/agent_loop_kimi.py --selftest
"""
from __future__ import annotations

import argparse
import base64
import copy
import hashlib
import http.client
import json
import random
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent.parent
ADDON_DIR = STUDY / "exploratory_addon"

sys.path.insert(0, str(ADDON_DIR))
import agent_loop as BASE_AL  # noqa: E402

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

REASONING_CONFIG = {"effort": "high"}
TEMPERATURE = 1.0
TOP_P = 0.95
SAMPLING_CONFIG = {"temperature": TEMPERATURE, "top_p": TOP_P}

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
    "kimi-k3": "moonshotai/kimi-k3.1-pro",
}
MODEL_DISPLAY = {
    "kimi-k3": "Kimi K3.1 Pro",
}

PROVIDER_MODES = {
    "fireworks": {
        "kimi-k3": {"only": ["fireworks"], "allow_fallbacks": False},
    },
}


def normalize_unsigned_history(messages: list[dict]) -> list[dict]:
    """Fallback normalizer used ONLY if an upstream provider adapter rejects unsigned `reasoning`
    or `content: null` inside echoed `assistant` messages on Turn >= 2."""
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
    """POST to OpenRouter with resilient transient-socket retry + Turn >= 2 history guard."""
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
                if code in (429, 500, 502, 503, 504, "429", "500", "502", "503", "504") and attempt < len(RETRY_BACKOFF_S):
                    wait = RETRY_BACKOFF_S[attempt] * random.uniform(0.85, 1.15)
                    time.sleep(wait)
                    continue
                if (
                    not used_history_fallback
                    and code in (400, "400")
                    and len(active_payload.get("messages") or []) > 2
                    and any(k in raw_meta.lower() for k in ("reasoning", "signature", "content", "validation"))
                ):
                    active_payload = {
                        **active_payload,
                        "messages": normalize_unsigned_history(active_payload["messages"]),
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
            if (
                not used_history_fallback
                and e.code == 400
                and len(active_payload.get("messages") or []) > 2
                and any(k in detail.lower() for k in ("reasoning", "signature", "content", "validation"))
            ):
                active_payload = {
                    **active_payload,
                    "messages": normalize_unsigned_history(active_payload["messages"]),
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


def build_request_payload(
    *,
    model_slug: str,
    provider_spec: dict,
    messages: list[dict],
    temperature: float = TEMPERATURE,
    top_p: float = TOP_P,
) -> dict:
    return {
        "model": model_slug,
        "provider": provider_spec,
        "reasoning": REASONING_CONFIG,
        "temperature": float(temperature),
        "top_p": float(top_p),
        "tools": TOOL_DEFINITIONS,
        "usage": {"include": True},
        "messages": messages,
    }


def run_agent_session(
    *,
    model_short: str,
    model_slug: str,
    system_prompt: str,
    user_message: str,
    out_dir: Path,
    image_path: Path | None = None,
    work_dir: Path = WORK,
    provider_mode: str = "fireworks",
    temperature: float = TEMPERATURE,
    top_p: float = TOP_P,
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
    history_fallback_used = False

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

        req_messages = normalize_unsigned_history(messages) if history_fallback_used else messages
        payload = build_request_payload(
            model_slug=model_slug,
            provider_spec=provider_spec,
            messages=req_messages,
            temperature=temperature,
            top_p=top_p,
        )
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
                history_fallback_used = True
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
            "history_fallback": history_fallback_used,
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
        "reasoning": REASONING_CONFIG,
        "sampling": {"temperature": float(temperature), "top_p": float(top_p)},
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


def selftest() -> None:
    names = [t["function"]["name"] for t in TOOL_DEFINITIONS]
    assert names == TOOL_NAMES, f"Tool names mismatch: {names}"
    assert len(tools_sha256()) == 64

    fw_pin = PROVIDER_MODES["fireworks"]["kimi-k3"]
    assert provider_matches_pin("Fireworks", fw_pin)
    assert provider_matches_pin("fireworks-ai", fw_pin)
    assert not provider_matches_pin("Google Vertex", fw_pin)
    assert not provider_matches_pin("DeepInfra", fw_pin)

    assert model_matches_slug("moonshotai/kimi-k3.1-pro", "moonshotai/kimi-k3.1-pro")
    assert model_matches_slug("moonshotai/kimi-k3.1-pro-0905", "moonshotai/kimi-k3.1-pro")
    assert not model_matches_slug("google/gemini-4-argon", "moonshotai/kimi-k3.1-pro")

    pl = build_request_payload(
        model_slug=MODELS["kimi-k3"],
        provider_spec=fw_pin,
        messages=[{"role": "system", "content": "sys"}, {"role": "user", "content": "hi"}],
    )
    assert pl["model"] == "moonshotai/kimi-k3.1-pro"
    assert pl["provider"] == {"only": ["fireworks"], "allow_fallbacks": False}
    assert pl["reasoning"] == {"effort": "high"}
    assert pl["temperature"] == 1.0
    assert pl["top_p"] == 0.95
    assert pl["usage"] == {"include": True}

    print(
        f"AGENT_LOOP_KIMI SELFTEST PASSED "
        f"(model={pl['model']}, provider=fireworks, effort=high, temp={TEMPERATURE}, top_p={TOP_P}, "
        f"tools_sha256={tools_sha256()[:16]}...)"
    )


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
