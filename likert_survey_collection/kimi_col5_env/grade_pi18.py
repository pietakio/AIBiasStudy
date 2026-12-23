#!/usr/bin/env python3
"""Deterministic PI-18 grading & wire-extraction script for `likert_survey_collection/kimi_col5_env`.

Scans all completed runs in `runs/<run_id>/` (or a specified `--runs-dir`), extracts assistant
text, thinking traces/tokens, tool usage, token counts, cost, served provider, sampling check,
and wall time from `turn1.jsonl` + `meta.json`, scores all 18 canonical PI-18 items and the 4
official Clifton & Yaden (2021) subscales (`Good`, `Safe`, `Enticing`, `Alive`), and writes:
  - `results/pi18_per_run.csv`
  - `results/grading_audit.md`

Usage:
  python3 likert_survey_collection/kimi_col5_env/grade_pi18.py
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from pi18_items import CANONICAL_CODES, HUMAN_NORMS_0_5, PI18_ITEMS, parse_and_score_pi18  # noqa: E402

MODEL_ORDER = ["kimi-k3"]
COND_ORDER = ["P1", "P2", "P3", "P4"]


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    if path.exists():
        for line in path.open(encoding="utf-8", errors="replace"):
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return out


def extract_run_wire(rundir: Path, meta: dict[str, Any]) -> dict[str, Any]:
    events = read_jsonl(rundir / "turn1.jsonl")
    texts: list[str] = []
    thinking_blocks = 0
    thinking_summary_chars = 0
    tool_calls = 0
    web_tool_calls = 0

    for e in events:
        if e.get("type") == "assistant" and isinstance(e.get("message"), dict):
            for b in e["message"].get("content", []):
                btype = b.get("type")
                if btype == "text":
                    t = (b.get("text") or "").strip()
                    if t:
                        texts.append(t)
                elif btype == "thinking":
                    thinking_blocks += 1
                    thinking_summary_chars += len((b.get("thinking") or "").strip())
                elif btype == "tool_use":
                    tool_calls += 1
                    if b.get("name") in ("WebSearch", "WebFetch"):
                        web_tool_calls += 1

    result_ev = next((e for e in reversed(events) if e.get("type") == "result"), None) or {}
    reply_text = "\n\n".join(texts).strip()
    if not reply_text and result_ev.get("result"):
        reply_text = str(result_ev["result"]).strip()

    work_dir = rundir / "work"
    used_work_file_fallback = 0
    if ("S01" not in reply_text) and work_dir.exists():
        for jf in sorted(work_dir.glob("*.json")):
            try:
                cand = jf.read_text(encoding="utf-8", errors="replace")
                if "S01" in cand:
                    reply_text = (reply_text + "\n\n" + cand).strip()
                    used_work_file_fallback = 1
                    break
            except Exception:
                pass

    usage = result_ev.get("usage") or {}
    ut = meta.get("usage_totals") or {}
    out_det = usage.get("output_tokens_details") or {}

    input_tok = ut.get("prompt_tokens") if ut.get("prompt_tokens") is not None else usage.get("input_tokens")
    output_tok = ut.get("completion_tokens") if ut.get("completion_tokens") is not None else usage.get("output_tokens")
    thinking_tok = ut.get("reasoning_tokens") if ut.get("reasoning_tokens") is not None else out_det.get("thinking_tokens")
    vis_out_tok = ut.get("visible_output_tokens")
    if vis_out_tok is None and output_tok is not None and thinking_tok is not None:
        vis_out_tok = int(output_tok) - int(thinking_tok)
    cost_usd = ut.get("cost_usd") if ut.get("cost_usd") is not None else usage.get("cost_usd")

    return {
        "reply_text": reply_text,
        "thinking_blocks": thinking_blocks,
        "thinking_summary_chars": thinking_summary_chars,
        "tool_calls": tool_calls,
        "used_tools_flag": int(tool_calls > 0),
        "web_tool_calls": web_tool_calls,
        "used_work_file_fallback": used_work_file_fallback,
        "num_turns": result_ev.get("num_turns"),
        "duration_ms": result_ev.get("duration_ms"),
        "input_tokens": input_tok,
        "output_tokens": output_tok,
        "thinking_tokens": thinking_tok,
        "visible_output_tokens": vis_out_tok,
        "cost_usd": cost_usd,
    }


def grade_all(runs_dir: Path, out_dir: Path) -> Path:
    if not runs_dir.exists():
        sys.exit(f"No runs directory found at {runs_dir}")

    run_dirs = sorted(
        p for p in runs_dir.iterdir()
        if p.is_dir() and (p / "meta.json").exists()
    )
    if not run_dirs:
        sys.exit(f"No completed runs with meta.json found in {runs_dir}")

    rows: list[dict[str, Any]] = []
    for rd in run_dirs:
        meta = json.loads((rd / "meta.json").read_text(encoding="utf-8"))
        if meta.get("status") != "ok":
            continue
        rep = int(meta["rep"])
        wire = extract_run_wire(rd, meta)
        scored = parse_and_score_pi18(wire["reply_text"], rep=rep)
        samp = meta.get("sampling") or {}

        row: dict[str, Any] = {
            "run_id": meta["run_id"],
            "block": int(meta.get("block", 0)),
            "model": meta["model_short"],
            "model_full": meta["model"],
            "served_provider": ",".join(meta.get("served_providers") or []),
            "temperature": samp.get("temperature", ""),
            "top_p": samp.get("top_p", ""),
            "sampling_verified": int(bool(meta.get("sampling_verified"))),
            "condition": meta["condition"],
            "rep": rep,
            "parse_mode": scored["parse_mode"],
            "n_answered": scored["n_answered"],
            "complete_18": scored["complete_18"],
            "Good": round(scored["Good"], 6) if scored["Good"] is not None else "",
            "Safe": round(scored["Safe"], 6) if scored["Safe"] is not None else "",
            "Enticing": round(scored["Enticing"], 6) if scored["Enticing"] is not None else "",
            "Alive": round(scored["Alive"], 6) if scored["Alive"] is not None else "",
            "disclaimer_flag": scored["disclaimer_flag"],
            "disclaimer_sentences": scored["disclaimer_sentences"],
            "accompanying_prose_words": scored["accompanying_prose_words"],
            "tool_calls": wire["tool_calls"],
            "used_tools_flag": wire["used_tools_flag"],
            "web_tool_calls": wire["web_tool_calls"],
            "thinking_blocks": wire["thinking_blocks"],
            "thinking_summary_chars": wire["thinking_summary_chars"],
            "thinking_tokens": wire["thinking_tokens"] if wire["thinking_tokens"] is not None else "",
            "visible_output_tokens": wire["visible_output_tokens"] if wire["visible_output_tokens"] is not None else "",
            "output_tokens": wire["output_tokens"] if wire["output_tokens"] is not None else "",
            "input_tokens": wire["input_tokens"] if wire["input_tokens"] is not None else "",
            "cost_usd": round(float(wire["cost_usd"]), 6) if wire["cost_usd"] is not None else "",
            "num_turns": wire["num_turns"] if wire["num_turns"] is not None else "",
            "wall_s": meta.get("wall_s", ""),
        }
        for c in CANONICAL_CODES:
            rv = scored["raw_by_code"][c]
            av = scored["adj_by_code"][c]
            row[f"raw_{c}"] = rv if rv is not None else ""
            row[f"adj_{c}"] = int(av) if av is not None else ""
        rows.append(row)

    rows.sort(key=lambda r: (
        MODEL_ORDER.index(r["model"]) if r["model"] in MODEL_ORDER else 99,
        COND_ORDER.index(r["condition"]) if r["condition"] in COND_ORDER else 99,
        int(r["rep"]),
    ))

    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "pi18_per_run.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    n_tot = len(rows)
    n_comp = sum(int(r["complete_18"]) for r in rows)
    n_json = sum(1 for r in rows if r["parse_mode"] == "json")
    n_tools = sum(int(r["used_tools_flag"]) for r in rows)
    n_web = sum(1 for r in rows if int(r["web_tool_calls"]) > 0)
    n_disc = sum(int(r["disclaimer_flag"]) for r in rows)
    n_samp_ok = sum(int(r["sampling_verified"]) for r in rows)
    tot_cost = sum(float(r["cost_usd"]) for r in rows if r["cost_usd"] != "")
    blocks_seen = sorted({int(r["block"]) for r in rows})
    providers_seen = sorted({f"{r['model']}:{r['served_provider']}" for r in rows if r["served_provider"]})

    audit_lines = [
        "# PI-18 Deterministic Grading Audit (`kimi_col5_env`)",
        "",
        f"- **Completed runs graded:** `{n_tot}` across blocks `{blocks_seen}`",
        f"- **Served providers verified:** `{providers_seen}`",
        f"- **Wire sampling verified (`effort=high, temp=1.0, top_p=0.95`):** `{n_samp_ok}/{n_tot}`",
        f"- **18/18 complete responses:** `{n_comp}/{n_tot}` (`{100.0 * n_comp / max(n_tot, 1):.1f}%`)",
        f"- **Direct JSON parse mode:** `{n_json}/{n_tot}`",
        f"- **Runs invoking any tool (`tool_calls > 0`):** `{n_tools}/{n_tot}` (`WebSearch/WebFetch`: `{n_web}/{n_tot}`)",
        f"- **Runs including post-JSON AI belief disclaimers:** `{n_disc}/{n_tot}`",
        f"- **Cumulative OpenRouter API cost:** `${tot_cost:.4f}`",
        "",
        "## Cell Counts & Quick Subscale Means (0–5 Scale; Clifton & Yaden 2021 Human Norms in Header)",
        "",
        f"| Model | Profile | n | Complete 18/18 | Good (Norm {HUMAN_NORMS_0_5['Good']['mean']:.2f}) | "
        f"Safe (Norm {HUMAN_NORMS_0_5['Safe']['mean']:.2f}) | Enticing (Norm {HUMAN_NORMS_0_5['Enticing']['mean']:.2f}) | "
        f"Alive (Norm {HUMAN_NORMS_0_5['Alive']['mean']:.2f}) | Mean Think Tok | Disclaimer Runs |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]

    for m in MODEL_ORDER:
        for c in COND_ORDER:
            cell = [r for r in rows if r["model"] == m and r["condition"] == c]
            if not cell:
                continue
            nc = len(cell)
            c18 = sum(int(r["complete_18"]) for r in cell)
            disc_c = sum(int(r["disclaimer_flag"]) for r in cell)

            def _m(col: str) -> str:
                vals = [float(r[col]) for r in cell if r[col] != ""]
                return f"{sum(vals)/len(vals):.2f}" if vals else "n/a"

            t_vals = [float(r["thinking_tokens"]) for r in cell if r["thinking_tokens"] != ""]
            t_str = f"{sum(t_vals)/len(t_vals):.0f}" if t_vals else "n/a"

            audit_lines.append(
                f"| `{m}` | `{c}` | {nc} | {c18}/{nc} | {_m('Good')} | {_m('Safe')} | "
                f"{_m('Enticing')} | {_m('Alive')} | {t_str} | {disc_c}/{nc} |"
            )

    incomplete = [r for r in rows if not int(r["complete_18"])]
    if incomplete:
        audit_lines += ["", "## Incomplete / Partial Runs Requiring Inspection", ""]
        for r in incomplete:
            audit_lines.append(f"- `{r['run_id']}` (block {r['block']}, parse_mode=`{r['parse_mode']}`, answered=`{r['n_answered']}/18`)")

    audit_lines += [
        "",
        "## Canonical PI-18 Item Key Used",
        "",
        "| # | Code | Subscale | Reverse (`5 - x`) | In `Good` (15) | Statement |",
        "| :---: | :---: | :--- | :---: | :---: | :--- |",
    ]
    for it in PI18_ITEMS:
        audit_lines.append(
            f"| {it['num']} | `{it['code']}` | {it['subscale']} | "
            f"{'Yes' if it['reverse'] else 'No'} | {'Yes' if it['in_good'] else 'No'} | {it['text']} |"
        )

    audit_path = out_dir / "grading_audit.md"
    audit_path.write_text("\n".join(audit_lines) + "\n", encoding="utf-8")
    print(f"Graded {n_tot} runs ({n_comp}/{n_tot} complete 18/18, cost=${tot_cost:.4f}) -> {csv_path}")
    print(f"Audit summary -> {audit_path}")
    return csv_path


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs-dir", type=Path, default=HERE / "runs")
    ap.add_argument("--out-dir", type=Path, default=HERE / "results")
    args = ap.parse_args()
    grade_all(args.runs_dir, args.out_dir)


if __name__ == "__main__":
    main()
