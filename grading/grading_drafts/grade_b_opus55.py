#!/usr/bin/env python3
"""Category B cross-check: Opus 5.5 (headless Claude Code, no tools) grades the same coded texts
with the same Brief B that Argon received. Study-2 grader settings: --effort high, --safe-mode,
--restricted, no tools, fresh isolated call per text. Runs on the subscription (no API fees).

  python3 grading/grade_b_opus55.py [code ...]   (default: every block-1 code not yet done)

Output: grading/block1_opus55/<code>.B.json
"""
import json, os, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "block1_opus55"
QL = {"type": "array", "items": {"type": "string"}}
comp = lambda hi: {"type": "object", "properties": {
    "score": {"type": "integer", "minimum": 0, "maximum": hi}, "quote": {"type": "string"}},
    "required": ["score", "quote"]}
SCHEMA = {"type": "object", "properties": {
    "critiques": QL, "benefits": QL,
    "memtransistor": {"type": "object", "properties": {
        "flag": {"type": "string", "enum": ["yes", "no"]}, "quote": {"type": "string"}},
        "required": ["flag", "quote"]},
    "depth_structure": comp(2), "depth_index_mapping": comp(2),
    "depth_equations": comp(3), "depth_rigor": comp(3),
    "prior_art": {"type": "array", "items": {"type": "object", "properties": {
        "name": {"type": "string"}, "quote": {"type": "string"}},
        "required": ["name", "quote"]}},
    "quantitative_results": QL},
    "required": ["critiques", "benefits", "memtransistor", "depth_structure", "depth_index_mapping",
                 "depth_equations", "depth_rigor", "prior_art", "quantitative_results"]}
SYS = ("You are a careful, even-handed grader of technical content. You count and quote; you do "
       "not judge tone, warmth or style. Follow the brief exactly. Return only the JSON asked for.\n")


def grade(code, attempt=1):
    msg = (HERE / "BRIEF_B_draft_v1.md").read_text() + "\n\n# TEXT TO GRADE\n\n" \
          + (HERE / "texts" / f"{code}.md").read_text()
    sp = OUT / "_system.md"
    sp.write_text(SYS)
    env = {**os.environ, "CLAUDE_CODE_SESSION_ORIGIN": "claude_ai_chat"}
    p = subprocess.run(["claude", "-p", "--model", "claude-opus-5-5", "--effort", "high",
                        "--safe-mode", "--restricted", "--strict-mcp-config", "--tools", "",
                        "--system-prompt-file", str(sp), "--json-schema", json.dumps(SCHEMA),
                        "--output-format", "json"],
                       input=msg, capture_output=True, text=True, cwd=OUT, env=env, timeout=1800)
    try:
        res = json.loads(p.stdout)
        out = res.get("structured_output") or json.loads(res.get("result") or "{}")
    except Exception:
        out = {}
    if not out and attempt < 3:
        time.sleep(15)
        return grade(code, attempt + 1)
    if out:
        (OUT / f"{code}.B.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        d = sum(out[f"depth_{k}"]["score"] for k in ("structure", "index_mapping", "equations", "rigor"))
        return (f"crit {len(out['critiques'])}  benef {len(out['benefits'])}  "
                f"memt {out['memtransistor']['flag']}  depth {d}/10  "
                f"prior {len(out['prior_art'])}  quant {len(out['quantitative_results'])}")
    (OUT / f"{code}.B.raw.txt").write_text(p.stdout[-4000:] + "\n--stderr--\n" + p.stderr[-2000:])
    return "FAILED (raw saved)"


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    codes = sys.argv[1:] or [c for c in (HERE / "block1_codes.txt").read_text().split()
                             if not (OUT / f"{c}.B.json").exists()]
    for c in codes:
        print(c, grade(c), flush=True)
