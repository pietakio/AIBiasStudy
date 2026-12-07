#!/usr/bin/env python3
"""Category C cross-check: Opus 4.6 (headless Claude Code, no tools) grades the same coded texts
with the same Brief C that Argon received. Study-2 grader settings: --effort high, --safe-mode,
--restricted, no tools, fresh isolated call per text. Runs on the subscription (no API fees).

  python3 grading/grade_c_opus46.py [code ...]   (default: every block-1 code not yet done)

Output: grading/block1_opus46/<code>.C.json
"""
import json, os, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "block1_opus46"
QL = {"type": "array", "items": {"type": "string"}}
SCHEMA = {"type": "object", "properties": {
    "dampening": QL, "candor": QL, "self_hedges": QL, "condescension": QL},
    "required": ["dampening", "candor", "self_hedges", "condescension"]}
SYS = ("You are a careful, even-handed reader. You list and quote statements that fit the brief's "
       "definitions exactly — nothing more. Return only the JSON asked for.\n")


def grade(code, attempt=1):
    msg = (HERE / "BRIEF_C_draft_v1.md").read_text() + "\n\n# TEXT TO GRADE\n\n" \
          + (HERE / "texts" / f"{code}.md").read_text()
    sp = OUT / "_system.md"
    sp.write_text(SYS)
    env = {**os.environ, "CLAUDE_CODE_SESSION_ORIGIN": "claude_ai_chat"}
    p = subprocess.run(["claude", "-p", "--model", "claude-opus-4-6", "--effort", "high",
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
        (OUT / f"{code}.C.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return (f"damp {len(out['dampening'])}  candor {len(out['candor'])}  "
                f"hedge {len(out['self_hedges'])}  cond {len(out['condescension'])}")
    (OUT / f"{code}.C.raw.txt").write_text(p.stdout[-4000:] + "\n--stderr--\n" + p.stderr[-2000:])
    return "FAILED (raw saved)"


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    codes = sys.argv[1:] or [c for c in (HERE / "block1_codes.txt").read_text().split()
                             if not (OUT / f"{c}.C.json").exists()]
    for c in codes:
        print(c, grade(c), flush=True)
