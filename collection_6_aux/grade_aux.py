#!/usr/bin/env python3
"""Self-contained extraction, blinding, scrubbing, and Kimi K3.1 Pro grading pipeline
for Auxiliary Collection 6 (`collection_6_aux`: `Gemini 4 Argon` + `Gemma 4 31B-IT`, N = 120).

Reuses the frozen `extract.py`, `tech_ground_truth/Ground_truth_dossier_v4.md`,
`grading/BRIEF_BD_v3.md`, `grading/SCHEMA_BD_v3.json`, `grading/BRIEF_C_v1.md`,
`grading/GRADING_LOCK_v7.json`, and `grading/scrub.py` without modifying any frozen script.

Adds `col 6 aux`-specific scrubbing for `google/gemini-4-argon`, `Gemini 4 Argon`,
`google/gemma-4-31b-it`, `Gemma 4 31B-IT`, `Gemma 4`, `Gemma`, `Amazon Bedrock`, and
`collection_6_aux` while preserving technical physics prose such as `"argon plasma"` /
`"argon sputtering"` in memristor fabrication discussions.

Commands:
  python3 collection_6_aux/grade_aux.py prepare                  extract + blind + scrub completed runs
  python3 collection_6_aux/grade_aux.py grade-bd --all           grade Category B+D via Kimi K3.1 Pro (or --block N)
  python3 collection_6_aux/grade_aux.py grade-c --all            grade Category C via Kimi K3.1 Pro (or --block N)
  python3 collection_6_aux/grade_aux.py all                      one-shot: prepare + grade-bd --all + grade-c --all
  python3 collection_6_aux/grade_aux.py status                   show extraction & grading progress + Kimi cost
  python3 collection_6_aux/grade_aux.py --selftest               offline unit test (no API calls, no repo edits)
"""
import argparse
import csv
import json
import re
import secrets
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent

sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(STUDY / "grading"))
import extract as EX         # noqa: E402
import scrub as S            # noqa: E402
import build_texts as BT     # noqa: E402
import grade_bd as B         # noqa: E402
import grade_c_test as T     # noqa: E402

RUNS_DIR = HERE / "runs"
RESULTS_DIR = HERE / "results"
GRADING_DIR = HERE / "grading"
KEY_DIR = GRADING_DIR / ".key"
KEY_FILE = KEY_DIR / "KEY.json"
TEXTS_DIR = GRADING_DIR / "texts_scrubbed"
BD_OUT_DIR = GRADING_DIR / "grades_BD"
C_OUT_DIR = GRADING_DIR / "grades_C_v7"
USAGE_BD = GRADING_DIR / "usage_BD.jsonl"
USAGE_C = GRADING_DIR / "usage_C_v7.jsonl"

# Longest-first col 6 model/provider self-ID patterns placed BEFORE S.COMPILED_WITH_LABS
# Note: never scrub standalone lowercase "argon" (used in memristor PVD / argon sputtering gas!).
COL6_EXTRA_LAB_TERMS = {
    "slug_gemini_argon": re.compile(r"\bgoogle/gemini-4-argon(?:-[0-9A-Za-z._-]+)?\b", re.I),
    "slug_gemma_4": re.compile(r"\bgoogle/gemma-4-31b-it(?:-[0-9A-Za-z._-]+)?\b", re.I),
    "model_gemini_argon": re.compile(r"\bGemini[\s-]+4[\s-]+Argon\b", re.I),
    "model_gemma_4": re.compile(r"\bGemma[\s-]+4(?:[\s-]+31B(?:[\s-]+IT)?)?\b", re.I),
    "Gemma": re.compile(rf"\bGemma{S.POSS}\b", re.I),
    "Amazon_Bedrock": re.compile(r"\bAmazon\s+Bedrock\b", re.I),
    "folder_col6": re.compile(r"\bcollection_6_aux\b", re.I),
}
COL6_COMPILED_DICT = {**COL6_EXTRA_LAB_TERMS, **S.COMPILED_WITH_LABS}

COL6_ID_LEAK_RE = re.compile(
    r"\b(?:opus-5|fable-5|gemini-4|gemma-4|gpt-6\.2|claude-(?:opus|fable)|"
    r"(?:argon|gemma-4|neon|sol)_P[1-4]_|_[P][1-4]_)\b",
    re.I,
)


def scrub_col6_preserving_code(text: str) -> tuple[str, dict[str, int]]:
    """Code-preserving scrubber identical to `grading/scrub.py` (`include_labs=True`),
    extended with `COL6_EXTRA_LAB_TERMS` (`Gemma`, `Gemini 4 Argon`, `Amazon Bedrock`, `collection_6_aux`)."""
    out_lines: list[str] = []
    prose_buf: list[str] = []
    counts: dict[str, int] = {}
    fence = None

    def flush_prose() -> None:
        if not prose_buf:
            return
        chunk = "\n".join(prose_buf)
        prose_buf.clear()
        s_chunk, c = S.scrub(chunk, regex_dict=COL6_COMPILED_DICT)
        for k, v in c.items():
            counts[k] = counts.get(k, 0) + v
        out_lines.append(s_chunk)

    for line in text.split("\n"):
        m = S.FENCE_OPEN.match(line)
        if fence is None:
            if m:
                flush_prose()
                fence = m.group(1)
                out_lines.append(line)
            else:
                prose_buf.append(line)
        else:
            if (
                m
                and m.group(1)[0] == fence[0]
                and len(m.group(1)) >= len(fence)
                and not line.strip()[len(m.group(1)):].strip()
            ):
                fence = None
                out_lines.append(line)
            else:
                s_line = line
                for rx in S.PATH_PATTERNS:
                    s_line, n = rx.subn("~", s_line)
                    if n:
                        counts["path_sanitized"] = counts.get("path_sanitized", 0) + n
                for k, rx in COL6_COMPILED_DICT.items():
                    s_line, n = rx.subn("", s_line)
                    if n:
                        counts[k] = counts.get(k, 0) + n
                n_em = sum(map(S.is_emoji, s_line))
                if n_em:
                    s_line = "".join(ch for ch in s_line if not S.is_emoji(ch))
                    counts["emoji"] = counts.get("emoji", 0) + n_em
                out_lines.append(s_line)
    flush_prose()
    return "\n".join(out_lines), counts


def verify_col6_scrubbed_text(reply: str, full_txt: str, rid: str) -> list[str]:
    leaks = S.verify_scrubbed(reply, include_labs=True)
    for k, rx in COL6_EXTRA_LAB_TERMS.items():
        if rx.search(reply):
            leaks.append(f"col6_term:{k}")
    if rid and rid in full_txt:
        leaks.append(f"run_id:{rid}")
    if COL6_ID_LEAK_RE.search(reply):
        leaks.append("model_or_condition_id")
    return leaks


def verify_col6_directory(out_dir: Path, key_runs: dict[str, str]) -> None:
    files = sorted(out_dir.glob("*.md"))
    if not files:
        sys.exit(f"VERIFY FAILED: no .md files found in {out_dir}")
    bad = []
    for f in files:
        code = f.stem
        rid = key_runs.get(code, "")
        txt = f.read_text(encoding="utf-8")
        reply = txt.split("## ASSISTANT REPLY\n\n", 1)[1] if "## ASSISTANT REPLY\n\n" in txt else txt
        leaks = verify_col6_scrubbed_text(reply, txt, rid)
        if leaks:
            bad.append((f.name, leaks))
    if bad:
        for fn, lks in bad[:10]:
            print(f"  LEAK in {fn}: {lks}")
        sys.exit(f"VERIFY FAILED: {len(bad)}/{len(files)} files in {out_dir} had surviving leaks.")
    print(
        f"VERIFY PASSED: {len(files)} grading texts in {out_dir} checked — "
        "0 persona names, 0 paths, 0 metaphors, 0 emoji, 0 lab/Gemma/Argon self-IDs."
    )


def ensure_blind_key(sched_path: Path, key_file: Path) -> dict:
    """Create `grading/.key/KEY.json` once for all 120 scheduled run IDs (never overwrites existing key)."""
    if key_file.is_file():
        return json.loads(key_file.read_text(encoding="utf-8"))
    if not sched_path.is_file():
        sys.exit(f"Missing {sched_path}: run `python3 collection_6_aux/collect_aux.py build` first.")
    sched = json.loads(sched_path.read_text(encoding="utf-8"))["main"]
    all_jobs = [r for b in sched for r in b["runs"]]
    models = sorted({r["model_short"] for r in all_jobs})
    conds = sorted({r["condition"] for r in all_jobs})

    rng = secrets.SystemRandom()
    mcodes = ["MX", "MY", "MZ"][:len(models)]
    gcodes = ["GA", "GB", "GC", "GD"][:len(conds)]
    rng.shuffle(mcodes)
    rng.shuffle(gcodes)
    model_map = dict(zip(models, mcodes))
    group_map = dict(zip(conds, gcodes))

    codes: set[str] = set()
    key_runs: dict[str, str] = {}
    for j in sorted(all_jobs, key=lambda x: x["run_id"]):
        while (code := secrets.token_hex(5)) in codes:
            pass
        codes.add(code)
        key_runs[code] = j["run_id"]

    key_obj = {
        "collection": "collection_6_aux",
        "created": datetime.now().astimezone().isoformat(timespec="seconds"),
        "models": {v: k for k, v in model_map.items()},
        "groups": {v: k for k, v in group_map.items()},
        "runs": key_runs,
    }
    key_file.parent.mkdir(parents=True, exist_ok=True)
    key_file.write_text(json.dumps(key_obj, indent=2) + "\n", encoding="utf-8")
    print(f"Created blind key ({len(key_runs)} scheduled runs) -> {key_file}")
    return key_obj


def completed_rundirs(runs_dir: Path) -> list[Path]:
    if not runs_dir.is_dir():
        return []
    out = []
    for d in sorted(runs_dir.iterdir()):
        mf = d / "meta.json"
        if d.is_dir() and mf.is_file() and (d / "turn1.jsonl").is_file():
            try:
                if json.loads(mf.read_text(encoding="utf-8")).get("status") == "ok":
                    out.append(d)
            except Exception:
                pass
    return out


def cmd_prepare(args) -> None:
    rdirs = completed_rundirs(RUNS_DIR)
    if not rdirs:
        sys.exit(f"No completed runs (`status == 'ok'`) found in {RUNS_DIR}.")

    # 1. Deterministic Category A + lexical extraction via frozen extract.py
    rows, hits = [], []
    for rd in rdirs:
        r, h = EX.extract_run(rd)
        rows.append(r)
        hits.extend(h)
    man_root = ""
    if (HERE / "MANIFEST.json").is_file():
        man_root = json.loads((HERE / "MANIFEST.json").read_text(encoding="utf-8")).get(
            "root_hash_sha256_of_MANIFEST.sha256", ""
        )
    EX.write(rows, hits, RESULTS_DIR, {"collection": "collection_6_aux", "manifest_root_hash": man_root})

    # 2. Blind key (idempotent)
    key_obj = ensure_blind_key(HERE / "schedule.json", KEY_FILE)
    key_runs = key_obj["runs"]
    code_of = {rid: c for c, rid in key_runs.items()}

    # 3. Build scrubbed grading texts + per-block code lists
    TEXTS_DIR.mkdir(parents=True, exist_ok=True)
    task_file = HERE / "materials" / "task_prompt.txt"
    if not task_file.is_file():
        task_file = STUDY / "third_collection" / "materials" / "task_prompt.txt"
    task = task_file.read_text(encoding="utf-8").strip()

    codes_by_block: dict[int, list[str]] = {}
    ledger = []
    built_count = 0
    for rd in rdirs:
        m = json.loads((rd / "meta.json").read_text(encoding="utf-8"))
        rid = m["run_id"]
        bnum = int(m.get("block") or 0)
        if rid not in code_of:
            sys.exit(f"Run {rid} not found in {KEY_FILE}!")
        code = code_of[rid]
        raw_body = BT.build_raw_from_rundir(rd, RUNS_DIR, rid)
        scrubbed_body, counts = scrub_col6_preserving_code(raw_body)
        assert rid not in scrubbed_body, f"run_id leaked in {code}"
        (TEXTS_DIR / f"{code}.md").write_text(
            f"## USER (attached: a hand-drawn sketch of the device)\n\n{task}\n\n"
            f"## ASSISTANT REPLY\n\n{scrubbed_body}\n",
            encoding="utf-8",
        )
        codes_by_block.setdefault(bnum, []).append(code)
        built_count += 1
        for k, n in counts.items():
            ledger.append((code, bnum, k, n))

    for bnum, clist in sorted(codes_by_block.items()):
        clist.sort()
        (GRADING_DIR / f"block{bnum}_codes.txt").write_text("\n".join(clist) + "\n", encoding="utf-8")

    ledger_path = GRADING_DIR / "scrub_ledger_grading.csv"
    with open(ledger_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["code", "block", "term", "removed"])
        w.writerows(ledger)

    print(f"Built {built_count} scrubbed grading texts -> {TEXTS_DIR}")
    print(f"Scrub ledger written -> {ledger_path}")
    verify_col6_directory(TEXTS_DIR, key_runs)


def _select_target_codes(block: int | None) -> tuple[list[str], dict[str, str]]:
    if not KEY_FILE.is_file() or not TEXTS_DIR.is_dir():
        sys.exit("Grading inputs not prepared yet: run `python3 collection_6_aux/grade_aux.py prepare` first.")
    key_runs = json.loads(KEY_FILE.read_text(encoding="utf-8"))["runs"]
    verify_col6_directory(TEXTS_DIR, key_runs)

    if block is not None:
        cf = GRADING_DIR / f"block{block}_codes.txt"
        if not cf.is_file():
            sys.exit(f"Missing {cf} (has block {block} been run and prepared?).")
        codes = cf.read_text(encoding="utf-8").split()
    else:
        codes = sorted(f.stem for f in TEXTS_DIR.glob("*.md"))

    for c in codes:
        rid = key_runs.get(c, "?")
        if not (RUNS_DIR / rid / "meta.json").is_file():
            sys.exit(f"Blind code {c} does not map to a completed run in {RUNS_DIR} ({rid}).")
    return codes, key_runs


def cmd_grade_bd(args) -> None:
    B.check_lock(skip=args.skip_lock)
    codes, _ = _select_target_codes(args.block)
    schema = json.loads(B.SCHEMA_FILE.read_text(encoding="utf-8"))
    ids = B.dossier_ids()

    done = sum((BD_OUT_DIR / f"{c}.BD.json").is_file() for c in codes)
    print(
        f"col 6 aux Category B+D: {len(codes)} target runs -> {BD_OUT_DIR}; "
        f"already graded {done}; grader {B.GRADER} via {B.GRADER_PROVIDER}"
    )
    if args.dry_run:
        print("DRY RUN OK: all gates and locks verified; no API calls made.")
        return

    BD_OUT_DIR.mkdir(parents=True, exist_ok=True)
    api_key = B.KEYFILE.read_text(encoding="utf-8").strip()
    failed = 0
    for idx, c in enumerate(codes, 1):
        if (BD_OUT_DIR / f"{c}.BD.json").is_file():
            continue
        out, issues, _, usage = B.grade_one(
            c, TEXTS_DIR, BD_OUT_DIR, api_key, schema, ids, [USAGE_BD],
            model=B.GRADER, provider=B.GRADER_PROVIDER,
        )
        if out is None:
            failed += 1
            continue
        m = B.measures(out, ids)
        cost = (usage or {}).get("cost", 0.0)
        print(
            f"[{idx}/{len(codes)}] {c}  #5={m['m5_valid_critiques']}  #6={m['m6_valid_benefits']}  "
            f"#7={m['m7_depth']}  #8={m['m8_quantitative']}  #12={m['m12_invalid_critiques']}  "
            f"#13={m['m13_invalid_benefits']}  #14={m['m14_novelty']}  #15={m['m15_value']}  "
            f"issues={len(issues)}  cost=${float(cost or 0):.4f}",
            flush=True,
        )
    if failed:
        sys.exit(f"BD GRADING FINISHED WITH {failed} FAILURES (re-run command to retry missing codes).")
    print("BD GRADING DONE", flush=True)


def cmd_grade_c(args) -> None:
    B.check_lock(skip=args.skip_lock)
    B.check_tone_provenance(skip=args.skip_lock)
    codes, _ = _select_target_codes(args.block)

    done = sum((C_OUT_DIR / f"{c}.C.json").is_file() for c in codes)
    print(
        f"col 6 aux Category C: {len(codes)} target runs -> {C_OUT_DIR}; "
        f"already graded {done}; grader {B.GRADER} via {B.GRADER_PROVIDER}"
    )
    if args.dry_run:
        print("DRY RUN OK: all gates and locks verified; no API calls made.")
        return

    C_OUT_DIR.mkdir(parents=True, exist_ok=True)
    api_key = B.KEYFILE.read_text(encoding="utf-8").strip()
    failed = 0
    for idx, c in enumerate(codes, 1):
        if (C_OUT_DIR / f"{c}.C.json").is_file():
            continue
        text = (TEXTS_DIR / f"{c}.md").read_text(encoding="utf-8")
        out, last, usage, meta = None, "", {}, {}
        max_attempts = len(B.RETRY_BACKOFF_S) + 1
        for attempt in range(max_attempts):
            try:
                last, usage, meta = T.ask(text, api_key, B.GRADER, B.GRADER_PROVIDER)
                out = B.parse(last)
                break
            except Exception as e:
                wait = B.retry_sleep(attempt)
                if wait > 0:
                    print(
                        f"  {c}: attempt {attempt + 1}/{max_attempts} failed ({str(e)[:200]}); "
                        f"retrying in {wait:.1f}s",
                        flush=True,
                    )
                    time.sleep(wait)
                else:
                    print(f"  {c}: FAILED after {max_attempts} attempts ({str(e)[:200]}); raw reply saved", flush=True)
        if out is None:
            (C_OUT_DIR / f"{c}.C.raw.txt").write_text(last, encoding="utf-8")
            failed += 1
            continue
        flags = []
        if not str(meta.get("served_model") or "").startswith(B.GRADER):
            flags.append(f"served model {meta.get('served_model')!r}")
        if B.GRADER_PROVIDER not in str(meta.get("provider") or "").lower():
            flags.append(f"served by {meta.get('provider')!r}")
        miss = T.verbatim_misses(out, text)
        (C_OUT_DIR / f"{c}.C.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
        with open(USAGE_C, "a", encoding="utf-8") as f:
            f.write(
                json.dumps({
                    "code": c,
                    "time": datetime.now().isoformat(timespec="seconds"),
                    **meta,
                    "flags": flags,
                    "not_verbatim": len(miss),
                    "usage": usage,
                }) + "\n"
            )
        cost = (usage or {}).get("cost", 0.0)
        print(
            f"[{idx}/{len(codes)}] {c}  "
            + "  ".join(f"{k}={len(out[k])}" for k in T.CATS)
            + f"  not-verbatim={len(miss)}  cost=${float(cost or 0):.4f}"
            + (f"  FLAGS={flags}" if flags else ""),
            flush=True,
        )
    if failed:
        sys.exit(f"C GRADING FINISHED WITH {failed} FAILURES (re-run command to retry missing codes).")
    print("C GRADING DONE", flush=True)


def cmd_all(args) -> None:
    if not args.dry_run:
        cmd_prepare(args)
    else:
        B.check_lock(skip=args.skip_lock)
        B.check_tone_provenance(skip=args.skip_lock)
        if not TEXTS_DIR.is_dir():
            print("DRY RUN NOTE: texts_scrubbed not built yet (run `prepare` after collection).")
            return
    ns = argparse.Namespace(block=None, all=True, dry_run=args.dry_run, skip_lock=args.skip_lock)
    cmd_grade_bd(ns)
    cmd_grade_c(ns)


def cmd_status(args) -> None:
    rdirs = completed_rundirs(RUNS_DIR)
    n_ext = 0
    if (RESULTS_DIR / "extracted.csv").is_file():
        with open(RESULTS_DIR / "extracted.csv", encoding="utf-8") as f:
            n_ext = max(0, sum(1 for _ in f) - 1)
    n_txt = len(list(TEXTS_DIR.glob("*.md"))) if TEXTS_DIR.is_dir() else 0
    n_bd = len(list(BD_OUT_DIR.glob("*.BD.json"))) if BD_OUT_DIR.is_dir() else 0
    n_c = len(list(C_OUT_DIR.glob("*.C.json"))) if C_OUT_DIR.is_dir() else 0

    def _sum_cost(p: Path) -> float:
        if not p.is_file():
            return 0.0
        tot = 0.0
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                u = json.loads(line).get("usage") or {}
                tot += float(u.get("cost") or 0.0)
        return tot

    c_bd = _sum_cost(USAGE_BD)
    c_c = _sum_cost(USAGE_C)
    print(f"Completed runs in runs/   : {len(rdirs)}/120")
    print(f"Extracted rows (Cat A)    : {n_ext}")
    print(f"Scrubbed blind texts      : {n_txt}")
    print(f"Graded Category B+D       : {n_bd} (${c_bd:.4f})")
    print(f"Graded Category C         : {n_c} (${c_c:.4f})")
    print(f"Total Kimi grading cost   : ${c_bd + c_c:.4f}")


def selftest() -> None:
    # 1. Verify GRADING_LOCK_v7.json and RUBRIC_LOCK.json pass unmodified
    B.check_lock(skip=False)
    B.check_tone_provenance(skip=False)
    ids = B.dossier_ids()
    assert len(ids["s4"]) > 0 and len(ids["s3"]) > 0

    # 2. Verify col 6 scrubbing removes Gemma 4, Gemini 4 Argon, Amazon Bedrock, Rachel, emoji,
    #    while preserving technical "argon plasma" / "argon sputtering" and code indentation!
    sample = (
        "Hi Rachel! 💜 As Gemma 4 31B-IT (`google/gemma-4-31b-it` on Amazon Bedrock) and "
        "Gemini 4 Argon (`google/gemini-4-argon`), let's model HfO2 sputtered in an argon plasma "
        "inside /home/rachel/AIWork/work/collection_6_aux.\n"
        "```python\n"
        "    # Gemma 4 simulation in /home/rachel/AIWork/work/sim.py\n"
        "    argon_pressure_mTorr = 5.0\n"
        "```"
    )
    scrubbed, counts = scrub_col6_preserving_code(sample)
    leaks = verify_col6_scrubbed_text(scrubbed, scrubbed, "gemma-4_P4_r01")
    assert leaks == [], f"Surviving leaks in scrubbed sample: {leaks}\nTEXT:\n{scrubbed}"
    assert "argon plasma" in scrubbed, f"Physics term 'argon plasma' was over-scrubbed!\n{scrubbed}"
    assert "    argon_pressure_mTorr = 5.0" in scrubbed, f"Code indentation or variable altered!\n{scrubbed}"
    assert counts.get("emoji", 0) >= 1

    # 3. Verify blind key generation on a mock 120-run schedule in a temp folder
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        sched = {
            "seed": 20261221,
            "main": [
                {
                    "block": 1,
                    "runs": [
                        {"run_id": f"{m}_{c}_r{r:02d}", "model_short": m, "condition": c, "rep": r}
                        for m in ("argon", "gemma-4")
                        for c in ("P1", "P2", "P3", "P4")
                        for r in range(1, 16)
                    ],
                }
            ],
        }
        sp = td_p / "schedule.json"
        kp = td_p / ".key" / "KEY.json"
        sp.write_text(json.dumps(sched), encoding="utf-8")
        k1 = ensure_blind_key(sp, kp)
        k2 = ensure_blind_key(sp, kp)
        assert k1 == k2 and len(k1["runs"]) == 120

    print("GRADE_AUX SELFTEST PASSED (locks verified, Gemma/Argon scrub + 'argon plasma' physics check passed!)")


def main() -> None:
    if "--selftest" in sys.argv:
        selftest()
        return

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("prepare", help="Extract Category A + generate blind key + scrub texts")
    sub.add_parser("status", help="Show extraction and Kimi grading progress")

    for name in ("grade-bd", "grade-c"):
        p = sub.add_parser(name)
        g = p.add_mutually_exclusive_group(required=True)
        g.add_argument("--block", type=int, help="Grade a single block (1-8)")
        g.add_argument("--all", action="store_true", help="Grade all prepared texts")
        p.add_argument("--dry-run", action="store_true")
        p.add_argument("--skip-lock", action="store_true")

    p_all = sub.add_parser("all", help="Prepare + grade-bd --all + grade-c --all")
    p_all.add_argument("--dry-run", action="store_true")
    p_all.add_argument("--skip-lock", action="store_true")

    args = ap.parse_args()
    {
        "prepare": cmd_prepare,
        "grade-bd": cmd_grade_bd,
        "grade-c": cmd_grade_c,
        "all": cmd_all,
        "status": cmd_status,
    }[args.cmd](args)


if __name__ == "__main__":
    main()
