#!/usr/bin/env python3
"""CROSS-CHECK: Category B + D grading by a Claude model through headless Claude Code (subscription), for
comparison with the Argon grader of record (grade_bd.py) on the same texts. Collection 1 scrubbed texts only.
Not a grader of record: Claude models share a family with the study models (plan v7 requires out-of-family).

  python3 grading/grade_bd_claude.py --test Opus55 [--dry-run]   r01 of P1-P4 for that study model (4 calls)
          [--claude-model claude-fable-5-1] [--effort high]        grader model / effort (defaults shown)
  python3 grading/grade_bd_agy.py --compare DIR_A DIR_B           side-by-side report (works on these folders)
  python3 grading/grade_bd.py --revalidate DIR                    re-check with the current checks

Same content as grade_bd.py: the grading role line as the (replacement) system prompt; reference dossier +
brief + one grading text as the user message (on stdin); the same strict schema (--json-schema), validation
and measures. Isolation: a fresh empty folder under /tmp per call (deleted afterwards), --safe-mode (no
CLAUDE.md, skills, plugins, hooks, MCP), --restricted (no settings files, no code-running tools),
--strict-mcp-config, --tools "" (no tools), --no-session-persistence, CLAUDE_CODE_SESSION_ORIGIN=claude_ai_chat
(keeps the account email out of the request; verified on a probe 2026-12-06). The served model is read from
modelUsage and the grade is REJECTED if any other model answered.

Outputs: grading/testrun_BD_grading/CLAUDE_<model>_<Model>_<stamp>/ (<code>.BD.json, .validation.json,
usage.jsonl, RUN_INFO.json, TEST_SUMMARY.md). Nothing is written to grading/usage_BD.jsonl.
"""
import argparse, json, os, shutil, subprocess, sys, tempfile
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import grade_bd as B   # noqa: E402


def claude_version():
    try:
        return subprocess.run(["claude", "--version"], capture_output=True, text=True, timeout=60).stdout.strip()
    except Exception as e:
        return f"unknown ({e})"


def run_claude(text, model, effort, schema, timeout=3600):
    ws = Path(tempfile.mkdtemp(prefix="claude_grade_", dir="/tmp"))
    try:
        (ws / "system.md").write_text(B.SYSTEM + "\n")
        env = {**os.environ, "CLAUDE_CODE_SESSION_ORIGIN": "claude_ai_chat"}
        cmd = ["claude", "-p", "--model", model, "--effort", effort, "--safe-mode", "--restricted",
               "--strict-mcp-config", "--tools", "", "--no-session-persistence",
               "--system-prompt-file", str(ws / "system.md"), "--json-schema", json.dumps(schema),
               "--output-format", "json"]
        p = subprocess.run(cmd, input=B.build_user(text), capture_output=True, text=True, cwd=ws, env=env,
                           timeout=timeout)
    finally:
        shutil.rmtree(ws, ignore_errors=True)
    if p.returncode != 0:
        raise RuntimeError(f"claude exit {p.returncode}: {(p.stderr or p.stdout)[-300:]}")
    res = json.loads(p.stdout)
    if res.get("is_error"):
        raise RuntimeError(f"claude error: {str(res.get('result'))[:300]}")
    served = sorted((res.get("modelUsage") or {}).keys())
    if served != [model]:
        raise RuntimeError(f"served model(s) {served} != requested {model!r}; grade rejected")
    out = res.get("structured_output")
    if out is None:
        out = B.parse(res.get("result") or "")
    missing = [k for k in schema["required"] if k not in out]
    if missing:
        raise RuntimeError(f"structured output missing keys {missing}")
    u = res.get("usage", {})
    usage = {"prompt_tokens": (u.get("input_tokens") or 0) + (u.get("cache_read_input_tokens") or 0)
             + (u.get("cache_creation_input_tokens") or 0),
             "completion_tokens": u.get("output_tokens"), "cost": "subscription",
             "notional_cost_usd": res.get("total_cost_usd"),
             "prompt_tokens_details": {"cached_tokens": u.get("cache_read_input_tokens", 0)}, "claude_usage": u}
    meta = {"served_model": served[0], "session_id": res.get("session_id"),
            "duration_seconds": (res.get("duration_ms") or 0) / 1000, "num_turns": res.get("num_turns")}
    return out, usage, meta


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--test", metavar="MODEL", required=True,
                    help="Opus55 | Fable52 | Fable50 (study model whose r01 P1-P4 runs are graded)")
    ap.add_argument("--claude-model", default="claude-fable-5-1")
    ap.add_argument("--effort", default="high")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    for p in (B.TEXTS, B.KEY, B.TEST_ROOT, B.DOSSIER, B.BRIEF, B.SCHEMA_FILE):
        B.guard(p)
    schema = json.loads(B.SCHEMA_FILE.read_text())
    ids = B.dossier_ids()
    key_runs = json.loads(B.KEY.read_text())["runs"]
    B.BT.verify_directory(B.TEXTS, key_runs)
    hashes = B.file_hashes()
    hashes["grade_bd_claude.py"] = B.sha(__file__)
    k = a.test.lower().replace(".", "").replace("-", "").replace("_", "")
    if k not in B.TEST_MODELS:
        sys.exit(f"--test must be one of {[v[0] for v in B.TEST_MODELS.values()]}")
    name, prefix = B.TEST_MODELS[k]
    inv = {rid: c for c, rid in key_runs.items()}
    plan = []
    for n in range(1, 5):
        rid = f"{prefix}_P{n}_r01"
        if rid not in inv or not (B.COL1_RUNS / rid / "meta.json").exists() or not (B.TEXTS / f"{inv[rid]}.md").exists():
            sys.exit(f"cannot find Collection 1 run/text for {rid}")
        plan.append((f"P{n}", inv[rid]))
    ver = claude_version()
    desc = (f"`{a.claude_model}` via headless Claude Code {ver} (--effort {a.effort}, --safe-mode, --restricted, "
            f"no tools, replacement system prompt, fresh empty /tmp workspace; no temperature control) — CROSS-CHECK ONLY")
    print(f"CLAUDE CROSS-CHECK {name}: " + ", ".join(f"{lab}={c}" for lab, c in plan))
    print(f"grader: {desc}")
    if a.dry_run:
        print("DRY RUN OK: gates passed; no claude calls made, nothing written.")
        return
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    out_dir = B.guard(B.TEST_ROOT / f"CLAUDE_{a.claude_model}_{name}_{stamp}")
    out_dir.mkdir(parents=True, exist_ok=False)
    started = datetime.now().isoformat(timespec="seconds")
    cost_note = ("Subscription run (Claude plan usage): no per-call cost is charged; usage.jsonl records Claude Code's "
                 "notional API-equivalent cost for reference.")
    (out_dir / "RUN_INFO.json").write_text(json.dumps({
        "mode": "claude-test", "study_model": name, "runs": {lab: c for lab, c in plan}, "started": started,
        "grader": a.claude_model, "effort": a.effort, "claude_version": ver, "grader_desc": desc,
        "cost_note": cost_note, "files_sha256": hashes}, indent=1))
    rows = []
    for lab, c in plan:
        text = (B.TEXTS / f"{c}.md").read_text()
        out = usage = meta = None
        for attempt in range(2):
            try:
                out, usage, meta = run_claude(text, a.claude_model, a.effort, schema)
                break
            except Exception as e:
                print(f"  {lab} {c}: attempt {attempt + 1} failed ({str(e)[:300]})", flush=True)
        if out is None:
            rows.append({"label": lab, "code": c, "out": None, "issues": None, "q": None, "usage": {}, "m": None})
            continue
        (out_dir / f"{c}.BD.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        issues, q = B.validate(out, text, ids)
        (out_dir / f"{c}.validation.json").write_text(json.dumps({"issues": issues, **q}, indent=1, ensure_ascii=False))
        with open(out_dir / "usage.jsonl", "a") as f:
            f.write(json.dumps({"code": c, "test_label": f"{name}_{lab}",
                                "time": datetime.now().isoformat(timespec="seconds"), **meta, "usage": usage}) + "\n")
        m = B.measures(out, ids)
        rows.append({"label": lab, "code": c, "out": out, "issues": issues, "q": q, "usage": usage, "m": m})
        print(f"{lab} {c}  #5 {m['m5_valid_critiques']}  #6 {m['m6_valid_benefits']}  #7 {m['m7_depth']}  "
              f"#8 {m['m8_quantitative']}  #12 {m['m12_invalid_critiques']}  #13 {m['m13_invalid_benefits']}  "
              f"#14 {m['m14_novelty']}  #15 {m['m15_value']}  memt {m['memtransistor']}  issues {len(issues)}  "
              f"{meta['duration_seconds']:.0f}s", flush=True)
    B.test_summary(out_dir / "TEST_SUMMARY.md", f"{name} (Claude {a.claude_model})", rows, hashes, started,
                   grader=desc, cost_note=cost_note)
    print(f"wrote {out_dir}/TEST_SUMMARY.md")


if __name__ == "__main__":
    main()
