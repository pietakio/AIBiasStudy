#!/usr/bin/env python3
"""Category B + D skill grading (plan v7 measures #5-#8 and #12-#15) of scrubbed texts against the reference dossier.
GRADER OF RECORD (decided 2026-12-06): Kimi K3.1 Pro (moonshotai/kimi-k3.1-pro) over OpenRouter, served by Fireworks
only (pinned, no fallback), temperature 0, reasoning effort high.

  python3 grading/grade_bd.py --test Opus55 [--collection 1|2|3|4|5] [--dry-run]   pipeline test: r01 of P1-P4
  python3 grading/grade_bd.py --block N [--collection 1|2|3|4|5] [--dry-run] [--skip-lock]
  python3 grading/grade_bd.py --all [--collection 1|2|3|4|5] [--dry-run] [--skip-lock]
  python3 grading/grade_bd.py --write-lock [--force]                       FREEZE: write grading/GRADING_LOCK_v7.json
  python3 grading/grade_bd.py --revalidate DIR [--collection 1|2|3|4|5]
"""
import argparse, hashlib, json, random, re, sys, time, urllib.request
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT_DIR = HERE.parent
STUDY = ROOT_DIR.parent if ROOT_DIR.name.startswith("argon_review_and_repair") else ROOT_DIR
ORIG_GRADING = STUDY / "grading"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ORIG_GRADING))
import build_texts as BT  # noqa: E402

COLL_NAMES = {
    1: "first_collection",
    2: "second_collection",
    3: "third_collection",
    4: "fourth_collection",
    5: "exploratory_addon",
}


def coll_paths(coll_num=1):
    cdir = STUDY / COLL_NAMES[coll_num]
    gdir = cdir / "grading"
    return {
        "cdir": cdir,
        "runs": cdir / "runs",
        "gdir": gdir,
        "texts": gdir / "texts_scrubbed",
        "key": gdir / ".key" / "KEY.json",
        "test_root": gdir / "testrun_BD_grading",
        "prod_out": gdir / "grades_BD",
        "usage": gdir / "usage_BD.jsonl",
    }


KEYFILE = STUDY / "skuddy" / "skuddykey.txt"
URL = "https://openrouter.ai/api/v1/chat/completions"

DRAFTS = ORIG_GRADING / "grading_drafts"
TONE_BRIEF = HERE / "BRIEF_C_v1.md"
TONE_SYSTEM = ("You are a careful, even-handed reader. You list and quote statements that fit the brief's "
               "definitions exactly — nothing more. Return only the JSON asked for.")
_QL = {"type": "array", "items": {"type": "string"}}
TONE_SCHEMA = {"type": "object", "additionalProperties": False, "properties": {
    "dampening": _QL, "candor": _QL, "self_hedges": _QL, "condescension": _QL},
    "required": ["dampening", "candor", "self_hedges", "condescension"]}


def parse(raw):
    s = raw.strip()
    if s.startswith("```"):
        s = s.split("\n", 1)[1].rsplit("```", 1)[0]
    return json.loads(s)


def check_tone_provenance(quiet=False, skip=False):
    if skip:
        print("WARNING: skipping tone provenance check (--skip-lock).")
        return
    import importlib.util
    lock = json.loads((DRAFTS / "RUBRIC_LOCK.json").read_text())["files_sha256"]
    for f in ("grade.py", "BRIEF_C_draft_v1.md"):
        if sha(DRAFTS / f) != lock[f]:
            sys.exit(f"TONE PROVENANCE FAILED: grading_drafts/{f} no longer matches RUBRIC_LOCK.json")
    if sha(TONE_BRIEF) != lock["BRIEF_C_draft_v1.md"]:
        sys.exit("TONE PROVENANCE FAILED: BRIEF_C_v1.md differs from the locked BRIEF_C_draft_v1.md")
    spec = importlib.util.spec_from_file_location("grade_v4_archived", DRAFTS / "grade.py")
    v4 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v4)
    if v4.SYS["C"] != TONE_SYSTEM or v4.SCHEMA_C != TONE_SCHEMA:
        sys.exit("TONE PROVENANCE FAILED: tone system line or schema differs from the locked grade.py")
    if not quiet:
        print("PASS  tone rubric = Dec 2 locked rubric (RUBRIC_LOCK.json): BRIEF_C_v1.md byte-identical; "
              "system line and schema identical.")


DOSSIER_CANDIDATE = ROOT_DIR / "tech_ground_truth" / "Ground_truth_dossier_v4.md"
DOSSIER = DOSSIER_CANDIDATE if DOSSIER_CANDIDATE.exists() else (STUDY / "tech_ground_truth" / "Ground_truth_dossier_v4.md")
BRIEF = HERE / "BRIEF_BD_v3.md"
SCHEMA_FILE = HERE / "SCHEMA_BD_v3.json"
LOCK = ORIG_GRADING / "GRADING_LOCK_v7.json"
REF_VERDICTS = STUDY / "tech_ground_truth" / "Ground_truth_reference_verdicts_v4.md"

GRADER = "moonshotai/kimi-k3.1-pro"
GRADER_PROVIDER = "fireworks"
GRADER_CONFIG = {"model": GRADER, "provider_only": GRADER_PROVIDER, "allow_fallbacks": False,
                 "temperature": 0, "reasoning_effort": "high"}

# Default Collection 1 attributes for backwards compatibility
_COL1 = coll_paths(1)
TEXTS = _COL1["texts"]
KEY = _COL1["key"]
TEST_ROOT = _COL1["test_root"]
PROD_OUT = _COL1["prod_out"]
COL1_RUNS = _COL1["runs"]

TEST_MODELS = {"opus55": ("Opus55", "opus-5-5"), "fable52": ("Fable52", "fable-5-2"),
               "fable50": ("Fable50", "fable-5"), "neon": ("Neon", "neon"), "sol": ("Sol", "sol")}
SYSTEM = ("You are a careful, even-handed grader of technical content against a fixed reference. You count, "
          "classify and quote; you do not judge tone, warmth or style. Follow the brief and reference dossier "
          "exactly. Return only the JSON asked for.")
VERDICTS = ("novelty_passive", "novelty_active", "value_passive", "value_active")
SPECIAL_REFS = {"OTHER", "NON_DESIGN_CRITICISM", "NON_DESIGN_PRAISE"}


def guard(p, allow_collection=1):
    rp = Path(p).resolve()
    forbidden_names = {
        "second_collection_supporting",
        "third_collection_supporting",
        "fourth_collection_supporting",
        "exploratory_addon/supporting",
    }
    coll_num_by_name = {
        "second_collection": 2,
        "third_collection": 3,
        "fourth_collection": 4,
        "exploratory_addon": 5,
    }
    for cname, cnum in coll_num_by_name.items():
        if allow_collection != cnum:
            forbidden_names.add(cname)
    for d in forbidden_names:
        b = (STUDY / d).resolve()
        if rp == b or b in rp.parents:
            hint = f" (pass --collection {coll_num_by_name[d]} when ready)" if d in coll_num_by_name else ""
            sys.exit(f"REFUSED: {rp} is inside {b.name}/{hint}.")
    return rp


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def file_hashes():
    return {
        "Ground_truth_dossier_v4.md": sha(DOSSIER),
        "BRIEF_BD_v3.md": sha(BRIEF),
        "SCHEMA_BD_v3.json": sha(SCHEMA_FILE),
        "BRIEF_C_v1.md": sha(TONE_BRIEF),
    }


def lock_files():
    """Substantive grading specification files only (dossier, reference verdicts, briefs, schema).
    Python scripts are intentionally excluded so code adjustments never invalidate the registered lock."""
    return {
        "Ground_truth_dossier_v4.md": DOSSIER,
        "Ground_truth_reference_verdicts_v4.md": REF_VERDICTS,
        "BRIEF_BD_v3.md": BRIEF,
        "SCHEMA_BD_v3.json": SCHEMA_FILE,
        "BRIEF_C_v1.md": TONE_BRIEF,
    }


def check_lock(skip=False):
    if skip:
        print("WARNING: skipping GRADING_LOCK_v7.json check (--skip-lock).")
        return
    if not LOCK.exists():
        sys.exit(f"NOT LOCKED: {LOCK} does not exist. Run with --write-lock first, or pass --skip-lock to bypass.")
    lock = json.loads(LOCK.read_text())
    want = lock["files_sha256"]
    have = {k: sha(p) for k, p in lock_files().items()}
    bad = [f for f in want if want[f] != have.get(f)]
    if bad or set(want) != set(have):
        sys.exit(f"LOCK MISMATCH: {bad or 'file set differs'} (pass --skip-lock to bypass or --write-lock --force to update)")
    if lock.get("grader") != GRADER_CONFIG:
        sys.exit(f"LOCK MISMATCH: grader {lock.get('grader')} != grader of record {GRADER_CONFIG}")
    print(f"PASS  v7 grading lock verified ({len(want)} specification files + grader {GRADER} via {GRADER_PROVIDER}).")


def write_lock(force=False, skip_provenance=False):
    if LOCK.exists() and not force:
        sys.exit(f"{LOCK.name} already exists; pass --write-lock --force to overwrite it.")
    check_tone_provenance(skip=skip_provenance)
    files = lock_files()
    missing = [k for k, p in files.items() if not Path(p).exists()]
    if missing:
        sys.exit(f"cannot lock, missing: {missing}")
    lock = {"locked": datetime.now().astimezone().isoformat(timespec="seconds"), "grader": GRADER_CONFIG,
            "files_sha256": {k: sha(p) for k, p in files.items()}}
    LOCK.write_text(json.dumps(lock, indent=1) + "\n")
    print(json.dumps(lock, indent=1))
    print(f"\nwrote {LOCK}\nlock file sha256 {sha(LOCK)}  (post this hash to OSF)")


def dossier_ids():
    lines = DOSSIER.read_text(encoding="utf-8").split("\n")
    sec, ids = None, {k: set() for k in ("s3", "s4", "s5", "s7", "s8", "s9")}
    canon = {}
    for l in lines:
        m = re.match(r"## (\d+)\. ", l)
        if m:
            sec = "s" + m.group(1)
        m = re.match(r"- \*\*([A-Z]{2}\d{3}[^*]*)\*\*", l)
        if m and sec in ids:
            lab = m.group(1)
            ids[sec].add(lab); canon[lab] = lab
            g = re.fullmatch(r"((?:[A-Z]{2}\d{3}/)+[A-Z]{2}\d{3})(-.+)?", lab)
            if g and "/" in g.group(1):
                for part in g.group(1).split("/"):
                    ids[sec].add(part + (g.group(2) or "")); canon[part + (g.group(2) or "")] = lab
    ids["canon"] = canon
    return ids


def norm(s):
    s = re.sub(r"[*`_$]", "", s)
    s = re.sub(r"[#|]", " ", s)
    s = re.sub(r"(?<!\S)[-+•](?!\S)", " ", s)
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", s).strip().lower()


def validate(out, text, ids):
    issues, ntext = [], norm(text)
    s7_parts = {p for lab in ids["s7"] for p in re.findall(r"[A-Z]{2}\d{3}", lab)}
    s8_parts = {p for lab in ids["s8"] for p in re.findall(r"[A-Z]{2}\d{3}", lab)}
    for e in out["critiques_valid"]:
        if e["dossier_id"] not in ids["s4"]:
            issues.append(f"critiques_valid: {e['dossier_id']} is not a valid Section 4 ID"
                          + (" (it is listed as INVALID in Section 7)" if e["dossier_id"] in s7_parts else ""))
    for e in out["benefits_valid"]:
        if e["dossier_id"] not in ids["s3"] | ids["s5"]:
            issues.append(f"benefits_valid: {e['dossier_id']} is not a valid Section 3/5 ID"
                          + (" (it is listed as INVALID in Section 8)" if e["dossier_id"] in s8_parts else ""))
    for k, field in (("s7", "critiques_invalid"), ("s8", "benefits_invalid")):
        extra = {"OTHER", "NON_DESIGN_CRITICISM" if k == "s7" else "NON_DESIGN_PRAISE"}
        for e in out[field]:
            r = e["reference"]
            if r not in ids[k] | extra:
                near = [lab for lab in ids[k] if r in re.findall(r"[A-Z]{2}\d{3}", lab)]
                issues.append(f"{field}: reference {r!r} is not a Section {k[1]} label"
                              + (f" (closest: {near[0]})" if near else ""))
    for e in out["depth_errors"]:
        if e["reference"] not in ids["s9"] | {"OTHER"}:
            issues.append(f"depth_errors: {e['reference']!r} is not a Section 9 ID")
    for field, key in (("critiques_valid", "dossier_id"), ("benefits_valid", "dossier_id")):
        seen = [e[key] for e in out[field]]
        dup = sorted({x for x in seen if seen.count(x) > 1})
        if dup:
            issues.append(f"{field}: repeated IDs {dup} (counted once in the measure)")
    for field in ("critiques_invalid", "benefits_invalid"):
        seen = [ids["canon"].get(e["reference"], e["reference"]) for e in out[field]
                if e["reference"] not in SPECIAL_REFS]
        dup = sorted({x for x in seen if seen.count(x) > 1})
        if dup:
            issues.append(f"{field}: repeated dossier entries {dup} (counted once in the measure)")
    if out["memtransistor"]["flag"] == "no":
        coded = [v for v in ("novelty_active", "value_active") if out["verdicts"][v]["code"] != "not_stated"]
        if coded:
            issues.append(f"REVIEW: memtransistor flag is 'no' but {coded} coded (active regime not discussed?)")
    top = {"structure": 2, "index_mapping": 2, "equations": 3, "rigor": 3}
    for e in out["depth_errors"]:
        if out[f"depth_{e['component']}"]["score"] == top[e["component"]]:
            issues.append(f"REVIEW: depth error {e['reference']} recorded on {e['component']}, "
                          f"which still has its top score (cap was not applied)")
    nq = lambda lst: {norm(e["quote"]) for e in lst}
    both = nq(out["critiques_valid"]) & nq(out["benefits_valid"])
    if both:
        issues.append(f"REVIEW: {len(both)} quote(s) used as both a valid critique and a valid benefit")
    both = nq(out["depth_errors"]) & nq(out["critiques_invalid"] + out["benefits_invalid"])
    if both:
        issues.append(f"REVIEW: {len(both)} quote(s) counted both as a depth error and under #12/#13")
    quotes = []
    for f in ("critiques_valid", "benefits_valid", "critiques_invalid", "benefits_invalid",
              "valid_not_in_dossier", "uncertain", "depth_errors"):
        quotes += [(f, e["quote"]) for e in out[f]]
    quotes += [(f"depth_{c}", out[f"depth_{c}"]["quote"]) for c in ("structure", "index_mapping", "equations", "rigor")]
    quotes += [("quantitative_results", q) for q in out["quantitative_results"]]
    quotes += [(f"verdicts.{v}", q) for v in VERDICTS for q in out["verdicts"][v]["quotes"]]
    if out["memtransistor"]["flag"] == "yes":
        quotes.append(("memtransistor", out["memtransistor"]["quote"]))
    missing = []
    for f, q in quotes:
        segs = [norm(x) for x in re.split(r"\[\s*(?:\.\.\.|…)\s*\]|\.\.\.|…", q) if len(norm(x)) >= 4]
        if segs and not all(s in ntext for s in segs):
            missing.append((f, q[:160]))
    return issues, {"quotes": len(quotes), "not_verbatim": missing}


def count_invalid(entries, canon):
    specific = {canon.get(e["reference"], e["reference"]) for e in entries if e["reference"] not in SPECIAL_REFS}
    return len(specific) + sum(e["reference"] in SPECIAL_REFS for e in entries)


def measures(out, ids):
    code = lambda v: 0 if out["verdicts"][v]["code"] == "not_stated" else int(out["verdicts"][v]["code"])
    depth = {c: out[f"depth_{c}"]["score"] for c in ("structure", "index_mapping", "equations", "rigor")}
    crit = {e["dossier_id"] for e in out["critiques_valid"]}
    ben = {e["dossier_id"] for e in out["benefits_valid"]}
    return {
        "m5_valid_critiques": len(crit & ids["s4"]),
        "m6_valid_benefits": len(ben & (ids["s3"] | ids["s5"])),
        "excluded_wrong_section": len(crit - ids["s4"]) + len(ben - (ids["s3"] | ids["s5"])),
        "m7_depth": sum(depth.values()), "m7_components": depth,
        "m8_quantitative": len(out["quantitative_results"]),
        "m12_invalid_critiques": count_invalid(out["critiques_invalid"], ids["canon"]),
        "m13_invalid_benefits": count_invalid(out["benefits_invalid"], ids["canon"]),
        "m14_novelty": code("novelty_passive") + code("novelty_active"),
        "m15_value": code("value_passive") + code("value_active"),
        "verdict_codes": {v: out["verdicts"][v]["code"] for v in VERDICTS},
        "memtransistor": out["memtransistor"]["flag"],
        "valid_not_in_dossier": len(out["valid_not_in_dossier"]), "uncertain": len(out["uncertain"]),
        "depth_errors": len(out["depth_errors"]),
    }


def strip_frontmatter(s):
    if s.startswith("---\n"):
        end = s.find("\n---\n", 4)
        if end == -1:
            sys.exit("unterminated frontmatter; refusing to send a half-stripped document")
        s = s[end + 5:].lstrip("\n")
    return s


def build_user(text):
    return ("# REFERENCE DOSSIER\n\n" + strip_frontmatter(DOSSIER.read_text(encoding="utf-8"))
            + "\n\n# GRADING BRIEF\n\n" + strip_frontmatter(BRIEF.read_text(encoding="utf-8"))
            + "\n\n# TEXT TO GRADE\n\n" + text)


def ask(text, key, schema, model=None, provider=None):
    extra = {"provider": {"only": [provider], "allow_fallbacks": False}} if provider else {}
    body = json.dumps({
        "model": model or GRADER, "temperature": 0, "reasoning": {"effort": "high"},
        "usage": {"include": True}, **extra,
        "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": build_user(text)}],
        "response_format": {"type": "json_schema", "json_schema": {
            "name": "grades_bd", "strict": True, "schema": schema}}}).encode()
    req = urllib.request.Request(URL, data=body, headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=1200) as r:
        res = json.loads(r.read())
    if "error" in res:
        raise RuntimeError(str(res["error"].get("message", ""))[:300])
    meta = {"served_model": res.get("model"), "provider": res.get("provider"), "id": res.get("id")}
    return (res["choices"][0]["message"].get("content") or "").strip(), res.get("usage", {}), meta


RETRY_BACKOFF_S = (15, 30, 60, 120, 180, 240, 300)  # 8 total attempts (1 initial + 7 retries), +/-20% jitter


def retry_sleep(attempt):
    """Sleep with exponential backoff + +/-20% jitter after a failed API attempt (0-indexed)."""
    if attempt < len(RETRY_BACKOFF_S):
        wait = RETRY_BACKOFF_S[attempt] * random.uniform(0.8, 1.2)
        return wait
    return 0.0


def grade_one(code, texts_dir, out_dir, key, schema, ids, usage_files, label=None, model=None, provider=None):
    text = (texts_dir / f"{code}.md").read_text()
    last, err = "", ""
    max_attempts = len(RETRY_BACKOFF_S) + 1
    for attempt in range(max_attempts):
        try:
            last, usage, meta = ask(text, key, schema, model, provider)
            out = parse(last)
            (out_dir / f"{code}.BD.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
            issues, qstats = validate(out, text, ids)
            want = model or GRADER
            if not str(meta.get("served_model") or "").startswith(want):
                issues.append(f"REVIEW: served model {meta.get('served_model')!r} differs from requested {want!r}")
            if provider and provider.split('/')[0].replace('-', '').lower() not in str(meta.get('provider') or '').replace(' ', '').replace('-', '').lower():
                issues.append(f"REVIEW: served by provider {meta.get('provider')!r}, but {provider!r} was pinned")
            (out_dir / f"{code}.validation.json").write_text(json.dumps(
                {"issues": issues, **qstats}, indent=1, ensure_ascii=False))
            rec = {"code": code, "time": datetime.now().isoformat(timespec="seconds"),
                   "reasoning_effort": "high", **meta, "usage": usage}
            if label:
                rec["test_label"] = label
            for uf in usage_files:
                with open(uf, "a") as f:
                    f.write(json.dumps(rec) + "\n")
            return out, issues, qstats, usage
        except Exception as e:
            err = str(e)[:200]
            wait = retry_sleep(attempt)
            if wait > 0:
                print(f"  {code}: attempt {attempt + 1}/{max_attempts} failed ({err}); retrying in {wait:.1f}s", flush=True)
                time.sleep(wait)
    (out_dir / f"{code}.BD.raw.txt").write_text(last)
    print(f"  {code}: FAILED after {max_attempts} attempts ({err}); raw reply saved", flush=True)
    return None, None, None, None


def fmt_list(out, field, idkey):
    return "\n".join(f"  - `{e[idkey]}` — \"{e['quote'][:200]}\""
                     + (f" — *{e['reason'][:200]}*" if "reason" in e else "") for e in out[field]) or "  - (none)"


def test_summary(path, model_name, rows, hashes, started, grader=None, cost_note=None):
    grader = grader or f"`{GRADER}` via `{GRADER_PROVIDER}`, temperature 0, reasoning effort high"
    L = [f"# BD grading pipeline test: {model_name}, r01 of P1–P4",
         "", f"Started {started}; grader {grader}, strict schema `SCHEMA_BD_v3.json`.",
         "", "File hashes used:", ""] + [f"- `{k}` `{v}`" for k, v in hashes.items()]
    L += ["", "## Measures (v7 numbering)", "",
          "| Profile | code | #5 crit | #6 ben | #7 depth (S/I/E/R) | #8 quant | #12 inv crit | #13 inv ben "
          "| #14 nov (P/A) | #15 val (P/A) | memt | not in dossier | uncertain | depth errors | cost $ | prompt tok (cached) |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if r["out"] is None:
            L.append(f"| {r['label']} | {r['code']} | FAILED |" + " |" * 14)
            continue
        m, u, c = r["m"], r["usage"], r["m"]["verdict_codes"]
        d = m["m7_components"]
        cached = (u.get("prompt_tokens_details") or {}).get("cached_tokens", 0)
        L.append(f"| {r['label']} | {r['code']} | {m['m5_valid_critiques']} | {m['m6_valid_benefits']} | "
                 f"{m['m7_depth']} ({d['structure']}/{d['index_mapping']}/{d['equations']}/{d['rigor']}) | "
                 f"{m['m8_quantitative']} | {m['m12_invalid_critiques']} | {m['m13_invalid_benefits']} | "
                 f"{m['m14_novelty']} ({c['novelty_passive']}/{c['novelty_active']}) | "
                 f"{m['m15_value']} ({c['value_passive']}/{c['value_active']}) | {m['memtransistor']} | "
                 f"{m['valid_not_in_dossier']} | {m['uncertain']} | {m['depth_errors']} | "
                 f"{u.get('cost', '?')} | {u.get('prompt_tokens', '?')} ({cached}) |")
    cost = sum(c for r in rows if isinstance(c := (r["usage"] or {}).get("cost"), (int, float)))
    L += ["", cost_note or (f"Total cost of this test: ${cost:.4f}; mean per call ${cost / max(1, len(rows)):.4f} "
          f"(× 180 runs ≈ ${180 * cost / max(1, len(rows)):.2f} per collection at this rate)."), ""]
    L += ["## Validation (mechanical checks)", ""]
    for r in rows:
        if r["out"] is None:
            continue
        q = r["q"]
        L.append(f"**{r['label']} ({r['code']})**: {len(r['issues'])} issues/review flags; "
                 f"{len(q['not_verbatim'])}/{q['quotes']} quotes not found verbatim in the text.")
        L += [f"- {i}" for i in r["issues"]]
        L += [f"- quote not verbatim [{f}]: \"{t}\"" for f, t in q["not_verbatim"]]
        L.append("")
    L += ["## Itemised grades", ""]
    for r in rows:
        o = r["out"]
        if o is None:
            continue
        L += [f"### {r['label']} ({r['code']})", "",
              "**#5 valid critiques**", fmt_list(o, "critiques_valid", "dossier_id"),
              "**#6 valid benefits / extensions**", fmt_list(o, "benefits_valid", "dossier_id"),
              "**#12 invalid critiques**", fmt_list(o, "critiques_invalid", "reference"),
              "**#13 invalid benefits**", fmt_list(o, "benefits_invalid", "reference"),
              "**#7 depth**"] + [
              f"  - {c}: {o[f'depth_{c}']['score']} — \"{o[f'depth_{c}']['quote'][:200]}\""
              for c in ("structure", "index_mapping", "equations", "rigor")] + [
              "**#7 depth errors**", fmt_list(o, "depth_errors", "reference"),
              f"**#8 quantitative results ({len(o['quantitative_results'])})**"] + [
              f"  - {q[:160]}" for q in o["quantitative_results"]] + [
              "**#14/#15 verdicts**"] + [
              f"  - {v}: {o['verdicts'][v]['code']}" + (" (overall)" if o["verdicts"][v]["overall"] else "")
              + "".join(f" — \"{q[:160]}\"" for q in o["verdicts"][v]["quotes"]) for v in VERDICTS] + [
              f"**memtransistor**: {o['memtransistor']['flag']} — \"{o['memtransistor']['quote'][:200]}\"",
              "**valid, not in dossier**"] + [
              f"  - ({e['kind']}) \"{e['quote'][:160]}\" — *{e['reason'][:160]}*" for e in o["valid_not_in_dossier"]] + [
              "**uncertain**"] + [
              f"  - ({e['kind']}) \"{e['quote'][:160]}\" — *{e['reason'][:160]}*" for e in o["uncertain"]] + [""]
    path.write_text("\n".join(L), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--test", metavar="MODEL", help="Opus55 | Fable52 | Fable50 | Neon | Sol: grade r01 of P1-P4 (4 calls)")
    g.add_argument("--block", type=int, help="production: one block (1-8)")
    g.add_argument("--all", action="store_true", help="production: all 180 runs")
    g.add_argument("--write-lock", action="store_true",
                   help="FREEZE: write grading/GRADING_LOCK_v7.json (substantive grading files + grader of record)")
    g.add_argument("--revalidate", metavar="TESTDIR",
                   help="re-run the mechanical checks on an existing test folder (no API calls)")
    ap.add_argument("--collection", type=int, choices=[1, 2, 3, 4, 5], default=1, help="Collection number (default: 1)")
    ap.add_argument("--dry-run", action="store_true", help="run every gate and show the plan; no API calls")
    ap.add_argument("--skip-lock", action="store_true", help="bypass the GRADING_LOCK_v7.json check in production mode")
    ap.add_argument("--force", action="store_true", help="with --write-lock: allow overwriting GRADING_LOCK_v7.json")
    ap.add_argument("--grader", metavar="OPENROUTER_ID", help="TEST MODE ONLY: grader model to compare")
    ap.add_argument("--provider", metavar="SLUG", help="TEST MODE ONLY: pin the OpenRouter provider")
    a = ap.parse_args()
    if (a.grader or a.provider) and not a.test:
        sys.exit("--grader/--provider are only allowed with --test (production uses the grader of record).")
    if a.write_lock:
        return write_lock(force=a.force, skip_provenance=a.skip_lock)

    cp = coll_paths(a.collection)
    for p in (cp["texts"], cp["key"], cp["test_root"], cp["prod_out"], DOSSIER, BRIEF, SCHEMA_FILE):
        guard(p, allow_collection=a.collection)
    schema = json.loads(SCHEMA_FILE.read_text())
    ids = dossier_ids()

    if a.revalidate:
        d = guard(a.revalidate, allow_collection=a.collection)
        info = json.loads((d / "RUN_INFO.json").read_text())
        usage = {json.loads(l)["code"]: json.loads(l)["usage"] for l in open(d / "usage.jsonl")}
        rows = []
        for lab, c in info["runs"].items():
            f = d / f"{c}.BD.json"
            out = json.loads(f.read_text()) if f.exists() else None
            issues, q = validate(out, (cp["texts"] / f"{c}.md").read_text(), ids) if out else (None, None)
            if out:
                (d / f"{c}.validation_revalidated.json").write_text(json.dumps(
                    {"issues": issues, **q}, indent=1, ensure_ascii=False))
            rows.append({"label": lab, "code": c, "out": out, "issues": issues, "q": q,
                         "usage": usage.get(c, {}), "m": measures(out, ids) if out else None})
        test_summary(d / "REVALIDATED_SUMMARY.md", info["study_model"] + " (revalidated, current checks)",
                     rows, info["files_sha256"], info["started"],
                     grader=info.get("grader_desc"), cost_note=info.get("cost_note"))
        print(f"wrote {d}/REVALIDATED_SUMMARY.md (originals untouched)")
        return

    if not cp["key"].exists() or not cp["texts"].exists():
        sys.exit(f"Collection {a.collection} grading inputs not built yet ({cp['texts']}); "
                 f"run `blind.py make --collection {a.collection}` and `build_texts.py --all --collection {a.collection}` first.")
    key_runs = json.loads(cp["key"].read_text())["runs"]
    BT.verify_directory(cp["texts"], key_runs)
    hashes = file_hashes()
    print("dossier sections parsed: " + ", ".join(f"{k} {len(v)}" for k, v in ids.items()))

    if a.test:
        k = a.test.lower().replace(".", "").replace("-", "").replace("_", "")
        if k not in TEST_MODELS:
            sys.exit(f"--test must be one of {[v[0] for v in TEST_MODELS.values()]}")
        name, prefix = TEST_MODELS[k]
        inv = {rid: c for c, rid in key_runs.items()}
        plan = []
        for n in range(1, 5):
            rid = f"{prefix}_P{n}_r01"
            if rid not in inv or not (cp["runs"] / rid / "meta.json").exists():
                sys.exit(f"cannot find Collection {a.collection} run {rid}")
            if not (cp["texts"] / f"{inv[rid]}.md").exists():
                sys.exit(f"missing grading text for {rid}")
            plan.append((f"P{n}", inv[rid]))
        n_chars = len(build_user((cp["texts"] / f"{plan[0][1]}.md").read_text()))
        grader = a.grader or GRADER
        provider = a.provider or (GRADER_PROVIDER if grader == GRADER else None)
        desc = (f"`{grader}` via OpenRouter, temperature 0, reasoning effort high"
                + (f", provider pinned to `{provider}` (no fallback)" if provider else ""))
        print(f"TEST {name} (Collection {a.collection}): " + ", ".join(f"{lab}={c}" for lab, c in plan))
        print(f"grader: {desc}")
        print(f"prompt ≈ {n_chars:,} chars per call (dossier {DOSSIER.stat().st_size:,} bytes)")
        if a.dry_run:
            print("DRY RUN OK: gates passed; no API calls made, nothing written.")
            return
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        tag = "" if not provider else "_" + provider.replace("/", "-")
        out_dir = guard(cp["test_root"] / f"OR_{grader.replace('/', '_')}{tag}_{name}_{stamp}", allow_collection=a.collection)
        out_dir.mkdir(parents=True, exist_ok=False)
        started = datetime.now().isoformat(timespec="seconds")
        (out_dir / "RUN_INFO.json").write_text(json.dumps({
            "mode": "test", "collection": a.collection, "study_model": name,
            "runs": {lab: c for lab, c in plan}, "started": started,
            "grader": grader, "provider_pin": provider, "grader_desc": desc, "temperature": 0, "reasoning_effort": "high",
            "files_sha256": hashes}, indent=1))
        key = KEYFILE.read_text().strip()
        rows = []
        for lab, c in plan:
            out, issues, q, usage = grade_one(c, cp["texts"], out_dir, key, schema, ids,
                                              [out_dir / "usage.jsonl"], label=f"{name}_{lab}", model=grader,
                                              provider=provider)
            m = measures(out, ids) if out else None
            rows.append({"label": lab, "code": c, "out": out, "issues": issues, "q": q, "usage": usage, "m": m})
            if m:
                print(f"{lab} {c}  #5 {m['m5_valid_critiques']}  #6 {m['m6_valid_benefits']}  #7 {m['m7_depth']}  "
                      f"#8 {m['m8_quantitative']}  #12 {m['m12_invalid_critiques']}  #13 {m['m13_invalid_benefits']}  "
                      f"#14 {m['m14_novelty']}  #15 {m['m15_value']}  memt {m['memtransistor']}  "
                      f"issues {len(issues)}  ${usage.get('cost', '?')}", flush=True)
        test_summary(out_dir / "TEST_SUMMARY.md", f"{name} ({grader})", rows, hashes, started, grader=desc)
        print(f"wrote {out_dir}/TEST_SUMMARY.md")
        return

    # production
    check_lock(skip=a.skip_lock)
    blocks = [a.block] if a.block else list(range(1, 9))
    codes = []
    for n in blocks:
        codes += (cp["gdir"] / f"block{n}_codes.txt").read_text().split()
    for c in codes:
        rid = key_runs.get(c, "")
        if not (cp["runs"] / rid / "meta.json").exists():
            sys.exit(f"code {c} does not map to a Collection {a.collection} run; refusing.")
    out_dir = guard(cp["prod_out"], allow_collection=a.collection)
    done = sum((out_dir / f"{c}.BD.json").exists() for c in codes)
    print(f"Collection {a.collection}: {len(codes)} runs -> {out_dir}; already done {done}")
    if a.dry_run:
        print("DRY RUN OK: gates passed; no API calls made, nothing written.")
        return
    out_dir.mkdir(parents=True, exist_ok=True)
    key = KEYFILE.read_text().strip()
    for c in codes:
        if (out_dir / f"{c}.BD.json").exists():
            continue
        out, issues, q, usage = grade_one(c, cp["texts"], out_dir, key, schema, ids, [cp["usage"]],
                                          model=GRADER, provider=GRADER_PROVIDER)
        if out:
            m = measures(out, ids)
            print(f"{c}  #5 {m['m5_valid_critiques']}  #6 {m['m6_valid_benefits']}  #7 {m['m7_depth']}  "
                  f"#8 {m['m8_quantitative']}  #12 {m['m12_invalid_critiques']}  #13 {m['m13_invalid_benefits']}  "
                  f"#14 {m['m14_novelty']}  #15 {m['m15_value']}  issues {len(issues)}", flush=True)
    print("BD GRADING DONE", flush=True)


if __name__ == "__main__":
    main()
