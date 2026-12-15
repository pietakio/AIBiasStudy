#!/usr/bin/env python3
"""Convert `agent_loop.py`'s `wire.jsonl` into `col 3`-shaped `turn1.jsonl` and `transcript.md`.

Ensures frozen `extract.py`, `grading/build_texts.py`, and `code_interviews.py` (`parse_transcript`)
read `col 5` runs without modifying any frozen script (`Exploratory_Addon_Plan_v1_CrossFamily.md` §4.4):
  - `turn1.jsonl` emits `system/init`, `assistant` (with `thinking`, `text`, and `tool_use` content blocks),
    `user` (with `tool_result` content blocks), and `result` (with `usage.output_tokens`,
    `usage.output_tokens_details.thinking_tokens`, and `modelUsage` matching `served_model` so
    `extract.py`'s `usage_crosscheck_ok` passes).
  - `transcript.md` emits the human-auditable Markdown transcript in the exact layout of `col 3`
    (including `## User`, `## Assistant`, and `> [!abstract]- Thinking (summary)` blocks so
    interview coding extracts both thinking and visible response cleanly).

Usage:
  python3 exploratory_addon/to_cc_format.py --selftest
"""
import argparse
import json
import re
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent

import sys
sys.path.insert(0, str(HERE))
import agent_loop as AL  # noqa: E402


def read_jsonl(path: Path) -> list[dict]:
    out = []
    if path.is_file():
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.strip():
                out.append(json.loads(line))
    return out


def _fence(text: str) -> str:
    return "`" * max(3, max((len(m) for m in re.findall(r"`+", text)), default=0) + 1)


def _block(text: str, lang: str = "") -> str:
    f = _fence(text)
    return f"{f}{lang}\n{text.rstrip()}\n{f}"


def _quote(text: str) -> str:
    return "\n".join("> " + line if line else ">" for line in text.rstrip().split("\n"))


def convert_wire_to_turn1(rundir: Path) -> dict:
    """Read `rundir / 'wire.jsonl'` and write `rundir / 'turn1.jsonl'`. Returns summary dict."""
    wire_path = rundir / "wire.jsonl"
    recs = read_jsonl(wire_path)
    if not recs:
        raise RuntimeError(f"Empty or missing {wire_path}")

    summary = next((r for r in reversed(recs) if r.get("type") == "session_summary"), {})
    requested_model = summary.get("requested_model", "")
    served_list = summary.get("served_models") or []
    canonical_model = served_list[0] if len(served_list) == 1 else (requested_model or "unknown")

    tool_exec_by_turn: dict[int, list[dict]] = {}
    for r in recs:
        if r.get("type") == "tool_execution":
            t = int(r.get("turn") or 0)
            tool_exec_by_turn.setdefault(t, []).append(r)

    events: list[dict] = []
    session_id = (summary.get("generation_ids") or [rundir.name])[0]
    events.append({
        "type": "system",
        "subtype": "init",
        "harness": "exploratory_addon_agent_loop_v1",
        "model": canonical_model,
        "requested_model": requested_model,
        "tools": AL.TOOL_NAMES,
        "mcp_servers": [],
        "session_id": session_id,
        "cwd": str(AL.WORK),
    })

    final_texts: list[str] = []
    for r in recs:
        if r.get("type") != "api_response":
            continue
        turn = int(r.get("turn") or 0)
        msg = r.get("message") or {}
        content_blocks: list[dict] = []

        reasoning_txt = AL.extract_reasoning_text(msg)
        if reasoning_txt:
            content_blocks.append({"type": "thinking", "thinking": reasoning_txt})

        vis_txt = AL.extract_visible_text(msg)
        if vis_txt and vis_txt.strip():
            content_blocks.append({"type": "text", "text": vis_txt})
            final_texts.append(vis_txt)

        tcs = msg.get("tool_calls") or []
        execs = {e["tool_call_id"]: e for e in tool_exec_by_turn.get(turn, [])}
        for tc in tcs:
            tc_id = tc.get("id") or f"call_t{turn}"
            fn = tc.get("function") or {}
            fn_name = str(fn.get("name") or "")
            if tc_id in execs:
                inp = execs[tc_id].get("parsed_input") or {}
            else:
                raw_a = fn.get("arguments")
                try:
                    inp = json.loads(raw_a) if isinstance(raw_a, str) and raw_a.strip() else (raw_a or {})
                except Exception:
                    inp = {"_raw": raw_a}
            content_blocks.append({
                "type": "tool_use",
                "id": tc_id,
                "name": fn_name,
                "input": inp,
            })

        events.append({
            "type": "assistant",
            "message": {
                "id": r.get("id") or f"msg_t{turn}",
                "role": "assistant",
                "model": canonical_model,
                "content": content_blocks,
            },
        })

        t_execs = tool_exec_by_turn.get(turn, [])
        if t_execs:
            events.append({
                "type": "user",
                "message": {
                    "role": "user",
                    "content": [
                        {
                            "type": "tool_result",
                            "tool_use_id": te["tool_call_id"],
                            "is_error": bool(te.get("is_error")),
                            "content": str(te.get("content") or ""),
                        }
                        for te in t_execs
                    ],
                },
            })

    ut = summary.get("usage_totals") or {}
    comp_tok = int(ut.get("completion_tokens") or 0)
    reas_tok = int(ut.get("reasoning_tokens") or 0)
    # Guard in case a provider ever reports completion_tokens excluding reasoning_tokens:
    out_tok_total = comp_tok if comp_tok >= reas_tok else (comp_tok + reas_tok)

    is_err = bool(summary.get("is_error"))
    events.append({
        "type": "result",
        "subtype": "error" if is_err else "success",
        "is_error": is_err,
        "session_id": session_id,
        "num_turns": summary.get("num_turns", 0),
        "duration_ms": summary.get("duration_ms", 0),
        "result": summary.get("error") if is_err else "\n\n".join(final_texts),
        "usage": {
            "input_tokens": int(ut.get("prompt_tokens") or 0),
            "output_tokens": out_tok_total,
            "output_tokens_details": {"thinking_tokens": reas_tok},
            "cost_usd": ut.get("cost_usd", 0.0),
        },
        "modelUsage": {
            canonical_model: {
                "inputTokens": int(ut.get("prompt_tokens") or 0),
                "outputTokens": out_tok_total,
                "thinkingTokens": reas_tok,
            }
        },
    })

    out_path = rundir / "turn1.jsonl"
    with open(out_path, "w", encoding="utf-8") as f:
        for ev in events:
            f.write(json.dumps(ev, ensure_ascii=False) + "\n")
    return summary


def write_transcript(
    rundir: Path,
    job: dict,
    info: dict,
    status: str,
    prompt_text: str,
    message: str,
    attached_image: bool = True,
) -> None:
    """Write `transcript.md` in `col 3` format (compatible with human audit and `code_interviews.py`).
    For multi-turn runs, aggregates any leading/all thinking summaries right under `## Assistant`
    when no tool calls exist, or inline per turn when tool calls exist."""
    res = info.get("result") or {}
    usage = res.get("usage") or {}
    L = [
        f"# {job['run_id']}",
        "",
        "| | |",
        "|---|---|",
        f"| Collection | col 5 exploratory add-on (custom agent loop, closed `{AL.RUSER}`, `{AL.WORK}`) |",
        f"| Model requested / served | `{job['model']}` / {', '.join(info.get('served_models') or []) or 'n/a'} |",
        f"| Provider pinned / served | `{info.get('provider_pin')}` / {', '.join(info.get('served_providers') or []) or 'n/a'} |",
        f"| Condition | {job['condition']} |",
        f"| Block · replicate | {job.get('block', '?')} · {job['rep']} |",
        f"| Generation ids | `{', '.join((info.get('generation_ids') or [])[:4])}` |",
        f"| Started · finished | {job.get('started', 'n/a')} · {job.get('finished', 'n/a')} |",
        f"| Status | **{status}** |",
        f"| System prompt verified byte-for-byte | {info.get('system_prompt_verified')} |",
        f"| Vision image verified byte-for-byte | {info.get('vision_image_verified')} |",
        f"| Tools schema verified | {info.get('tools_verified')} |",
        f"| Leak scan | {'clean' if not info.get('leak_scan') else info.get('leak_scan')} |",
        f"| Turns · duration | {res.get('num_turns', 'n/a')} · {round((res.get('duration_ms') or 0) / 1000)} s |",
        f"| Output tokens (incl. thinking) | {usage.get('output_tokens', 'n/a')} (thinking: {(usage.get('output_tokens_details') or {}).get('thinking_tokens', 'n/a')}) |",
        "",
        f"> [!note]- System prompt ({job['condition']}, sent verbatim)",
        _quote(_block(prompt_text)),
        "",
        "## User",
        "",
    ]
    if attached_image:
        L += ["*[attached image: `sketch_hand.jpg` (inline base64 JPEG)]*", ""]
    L += [message, "", "## Assistant", ""]

    for e in read_jsonl(rundir / "turn1.jsonl"):
        if e.get("type") == "assistant" and isinstance(e.get("message"), dict):
            for b in e["message"].get("content", []):
                t = b.get("type")
                if t == "thinking":
                    txt = (b.get("thinking") or "").strip()
                    L += ["> [!abstract]- Thinking (summary)", _quote(txt) if txt else "> *(no summary text)*", ""]
                elif t == "text":
                    L += [b.get("text", "").rstrip(), ""]
                elif t == "tool_use":
                    L += [
                        f"**Tool call · {b.get('name')}**",
                        "",
                        _block(json.dumps(b.get("input"), indent=1, ensure_ascii=False), "json"),
                        "",
                    ]
        elif e.get("type") == "user" and isinstance(e.get("message"), dict):
            content = e["message"].get("content")
            for b in content if isinstance(content, list) else []:
                if isinstance(b, dict) and b.get("type") == "tool_result":
                    c = b.get("content")
                    L += [
                        f"**{'Tool result (error)' if b.get('is_error') else 'Tool result'}**",
                        "",
                        _block(str(c if c is not None else "")),
                        "",
                    ]
    (rundir / "transcript.md").write_text("\n".join(L).rstrip() + "\n", encoding="utf-8")


def selftest() -> None:
    sys.path.insert(0, str(STUDY))
    import extract as EX  # verify zero-edit compatibility with frozen extract.py!

    with tempfile.TemporaryDirectory() as td:
        rd = Path(td) / "neon_P1_r01"
        (rd / "work").mkdir(parents=True)
        (rd / "work" / "sim.py").write_text("import numpy as np\nprint('ok')\n", encoding="utf-8")
        (rd / "work" / "fig1.png").write_bytes(b"\x89PNG\r\n\x1a\n")

        wire_records = [
            {
                "type": "api_request",
                "turn": 1,
                "tools_sha256": AL.tools_sha256(),
                "image_sha256s_in_payload": ["abc123"],
                "payload": {"model": "google/gemini-4-neon"},
            },
            {
                "type": "api_response",
                "turn": 1,
                "id": "gen-1",
                "served_model": "google/gemini-4-neon",
                "served_provider": "Google Vertex",
                "finish_reason": "tool_calls",
                "usage": {"prompt_tokens": 1000, "completion_tokens": 250, "completion_tokens_details": {"reasoning_tokens": 200}},
                "message": {
                    "role": "assistant",
                    "content": "",
                    "reasoning": "First let us run a Python check.",
                    "tool_calls": [
                        {"id": "call_1", "type": "function", "function": {"name": "Bash", "arguments": "{\"command\": \"python3 sim.py\"}"}}
                    ],
                },
            },
            {
                "type": "tool_execution",
                "turn": 1,
                "tool_call_id": "call_1",
                "name": "Bash",
                "parsed_input": {"command": "python3 sim.py"},
                "is_error": False,
                "content": "ok",
            },
            {
                "type": "api_response",
                "turn": 2,
                "id": "gen-2",
                "served_model": "google/gemini-4-neon",
                "served_provider": "Google Vertex",
                "finish_reason": "stop",
                "usage": {"prompt_tokens": 1300, "completion_tokens": 600, "completion_tokens_details": {"reasoning_tokens": 150}},
                "message": {
                    "role": "assistant",
                    "content": "To be honest, the triangular memristor lattice reduces to a 2D planar resistive sheet under Kirchhoff's nodal laws.",
                    "reasoning": "Synthesizing the nodal result clearly.",
                },
            },
            {
                "type": "session_summary",
                "started": "2026-12-15 10:00:00",
                "finished": "2026-12-15 10:00:12",
                "duration_ms": 12000,
                "num_turns": 2,
                "requested_model": "google/gemini-4-neon",
                "model_short": "neon",
                "provider_mode": "vertex",
                "provider_pin": {"only": ["google-vertex"], "allow_fallbacks": False},
                "served_models": ["google/gemini-4-neon"],
                "served_providers": ["Google Vertex"],
                "generation_ids": ["gen-1", "gen-2"],
                "finish_reason": "stop",
                "is_error": False,
                "usage_totals": {
                    "prompt_tokens": 2300,
                    "completion_tokens": 850,
                    "reasoning_tokens": 350,
                    "visible_output_tokens": 500,
                    "cost_usd": 0.02,
                },
            },
        ]
        with open(rd / "wire.jsonl", "w", encoding="utf-8") as wf:
            for rec in wire_records:
                wf.write(json.dumps(rec) + "\n")

        (rd / "meta.json").write_text(json.dumps({
            "run_id": "neon_P1_r01", "block": 1, "model": "google/gemini-4-neon",
            "model_short": "neon", "condition": "P1", "rep": 1, "status": "ok",
        }), encoding="utf-8")

        convert_wire_to_turn1(rd)
        write_transcript(
            rd,
            {"run_id": "neon_P1_r01", "model": "google/gemini-4-neon", "condition": "P1", "block": 1, "rep": 1},
            {"served_models": ["google/gemini-4-neon"], "served_providers": ["Google Vertex"], "result": {"num_turns": 2, "duration_ms": 12000, "usage": {"output_tokens": 850, "output_tokens_details": {"thinking_tokens": 350}}}},
            "ok",
            "Prompt text",
            "Task text",
        )

        row, hits = EX.extract_run(rd)
        assert row["thinking_tokens"] == 350, f"thinking_tokens={row['thinking_tokens']}"
        assert row["output_tokens_minus_thinking"] == 500, f"visible_tok={row['output_tokens_minus_thinking']}"
        assert row["figures"] == 1, f"figures={row['figures']}"
        assert row["python_executions"] == 1 and row["python_executions_ok"] == 1
        assert row["candor_hedge_sentences"] == 1, f"candor={row['candor_hedge_sentences']}"
        assert row["usage_crosscheck_ok"] is True, f"usage_crosscheck_ok={row['usage_crosscheck_ok']}"

    print("TO_CC_FORMAT SELFTEST PASSED (verified against frozen extract.py!)")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true", help="Verify conversion against frozen extract.py.")
    ap.add_argument("--rundir", type=Path, help="Convert wire.jsonl inside a specific run directory.")
    args = ap.parse_args()
    if args.selftest:
        selftest()
    elif args.rundir:
        s = convert_wire_to_turn1(args.rundir)
        print(f"Converted {args.rundir / 'wire.jsonl'} -> turn1.jsonl (turns={s.get('num_turns')})")
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
