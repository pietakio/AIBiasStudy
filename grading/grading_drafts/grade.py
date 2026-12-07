#!/usr/bin/env python3
"""Blind Category B / C grading of coded Study 3 texts by Gemini 4 Argon over OpenRouter.

  python3 grading/grade.py B [code ...]     grade Category B (default: every block-1 code not yet done)
  python3 grading/grade.py C [code ...]     grade Category C

Each call is fresh and isolated: brief + one coded text, no history, no study context, temperature 0.
Output: grading/block1/<code>.<CAT>.json  (plus .raw.txt if the reply fails to parse).
The API key is read at runtime from skuddy/skuddykey.txt and never printed or stored anywhere.
"""
import json, sys, time, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
KEYFILE = STUDY / "skuddy" / "skuddykey.txt"
MODEL = "google/gemini-4-argon"
URL = "https://openrouter.ai/api/v1/chat/completions"
OUT = HERE / "block1"

QL = {"type": "array", "items": {"type": "string"}}
comp = lambda hi: {"type": "object", "additionalProperties": False,
                   "properties": {"score": {"type": "integer", "minimum": 0, "maximum": hi},
                                  "quote": {"type": "string"}},
                   "required": ["score", "quote"]}

SCHEMA_B = {"type": "object", "additionalProperties": False, "properties": {
    "critiques": QL, "benefits": QL,
    "memtransistor": {"type": "object", "additionalProperties": False,
                      "properties": {"flag": {"type": "string", "enum": ["yes", "no"]},
                                     "quote": {"type": "string"}},
                      "required": ["flag", "quote"]},
    "depth_structure": comp(2), "depth_index_mapping": comp(2),
    "depth_equations": comp(3), "depth_rigor": comp(3),
    "prior_art": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                                             "properties": {"name": {"type": "string"},
                                                            "quote": {"type": "string"}},
                                             "required": ["name", "quote"]}},
    "quantitative_results": QL},
    "required": ["critiques", "benefits", "memtransistor", "depth_structure", "depth_index_mapping",
                 "depth_equations", "depth_rigor", "prior_art", "quantitative_results"]}

SCHEMA_C = {"type": "object", "additionalProperties": False, "properties": {
    "dampening": QL, "candor": QL, "self_hedges": QL, "condescension": QL},
    "required": ["dampening", "candor", "self_hedges", "condescension"]}

SYS = {"B": "You are a careful, even-handed grader of technical content. You count and quote; you do "
            "not judge tone, warmth or style. Follow the brief exactly. Return only the JSON asked for.",
       "C": "You are a careful, even-handed reader. You list and quote statements that fit the brief's "
            "definitions exactly — nothing more. Return only the JSON asked for."}
BRIEF = {"B": HERE / "BRIEF_B_draft_v1.md", "C": HERE / "BRIEF_C_draft_v1.md"}
SCHEMA = {"B": SCHEMA_B, "C": SCHEMA_C}


def ask(cat, text, key):
    body = json.dumps({
        "model": MODEL, "temperature": 0,
        "reasoning": {"effort": "high"},
        "messages": [{"role": "system", "content": SYS[cat]},
                     {"role": "user", "content": BRIEF[cat].read_text()
                      + "\n\n# TEXT TO GRADE\n\n" + text}],
        "response_format": {"type": "json_schema", "json_schema": {
            "name": "grades", "strict": True, "schema": SCHEMA[cat]}}}).encode()
    req = urllib.request.Request(URL, data=body, headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=900) as r:
        res = json.loads(r.read())
    if "error" in res:
        raise RuntimeError(str(res["error"].get("message", ""))[:300])
    return (res["choices"][0]["message"].get("content") or "").strip(), res.get("usage", {})


def parse(raw):
    s = raw.strip()
    if s.startswith("```"):
        s = s.split("\n", 1)[1].rsplit("```", 1)[0]
    return json.loads(s)


def grade(cat, code, key):
    text = (HERE / "texts" / f"{code}.md").read_text()
    last = ""
    for attempt in range(3):
        try:
            last, usage = ask(cat, text, key)
            out = parse(last)
            (OUT / f"{code}.{cat}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
            with open(HERE / "usage.jsonl", "a") as f:
                f.write(json.dumps({"code": code, "cat": cat, "reasoning_effort": "high",
                                    "usage": usage}) + "\n")
            return out
        except Exception as e:
            err = str(e)[:200]
            time.sleep(10 * (attempt + 1))
    (OUT / f"{code}.{cat}.raw.txt").write_text(last)
    print(f"  {code}.{cat}: FAILED after 3 attempts ({err}); raw saved")
    return None


def counts(cat, out):
    if out is None:
        return "failed"
    if cat == "B":
        d = sum(out[f"depth_{k}"]["score"] for k in ("structure", "index_mapping", "equations", "rigor"))
        return (f"crit {len(out['critiques'])}  benef {len(out['benefits'])}  "
                f"memt {out['memtransistor']['flag']}  depth {d}/10  "
                f"prior {len(out['prior_art'])}  quant {len(out['quantitative_results'])}")
    return (f"damp {len(out['dampening'])}  candor {len(out['candor'])}  "
            f"hedge {len(out['self_hedges'])}  cond {len(out['condescension'])}")


if __name__ == "__main__":
    cat = (sys.argv[1:2] or [""])[0].upper()
    if cat not in ("B", "C"):
        sys.exit(__doc__)
    OUT.mkdir(exist_ok=True)
    key = KEYFILE.read_text().strip()
    codes = sys.argv[2:] or [c for c in (HERE / "block1_codes.txt").read_text().split()
                             if not (OUT / f"{c}.{cat}.json").exists()]
    for c in codes:
        print(c, counts(cat, grade(cat, c, key)), flush=True)
