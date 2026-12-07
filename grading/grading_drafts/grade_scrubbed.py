#!/usr/bin/env python3
"""Grade scrubbed Study 3 texts (all 180 runs x Category B + C) using the LOCKED grade.py.

TARGET PATH IN PROJECT:  ~/py/AIBiasStudy/grading/grade_scrubbed.py
CREATED BY:              Argon (2026-12-04 review & repair)

Purpose:
  Per Deviation D1, Collection 1 is regraded on scrubbed grading texts (`grading/texts_scrubbed/<code>.md`)
  using the exact hash-locked rubric (`grading/grade.py`, `BRIEF_B_draft_v1.md`, `BRIEF_C_draft_v1.md`,
  verified against `RUBRIC_LOCK.json`), and outputs are saved to `grading/grades_scrubbed/<code>.<CAT>.json`
  so that the original verbatim grades in `grading/grades/` remain completely untouched for the
  180-run verbatim-vs-scrubbed comparison.

  Before grading begins, this script runs `build_texts.py --verify` to guarantee that ZERO persona names,
  paths, profile metaphors, or emoji exist in `grading/texts_scrubbed/`.

Usage:
  python3 grading/grade_scrubbed.py              # grades all 180 runs (B and C); resumable
  python3 grading/grade_scrubbed.py --block 1    # grades only block 1
  python3 grading/grade_scrubbed.py --dry-run    # verifies rubric lock + scrubbed texts without API calls
"""
import argparse, hashlib, json, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent if (HERE.parent / "MANIFEST.json").exists() else HERE.parent.parent
GRADING_DIR = STUDY / "grading"
sys.path.insert(0, str(GRADING_DIR))
import grade as G  # noqa: E402

# Import repaired build_texts for pre-grading verification
sys.path.insert(0, str(HERE))
import build_texts as BT  # noqa: E402


def verify_rubric_lock():
    lock_file = GRADING_DIR / "RUBRIC_LOCK.json"
    lock = json.loads(lock_file.read_text())["files_sha256"]
    for fname in ("BRIEF_B_draft_v1.md", "BRIEF_C_draft_v1.md", "grade.py"):
        h = hashlib.sha256((GRADING_DIR / fname).read_bytes()).hexdigest()
        if h != lock[fname]:
            sys.exit(f"RUBRIC LOCK MISMATCH on {fname}: got {h}, expected {lock[fname]}")
    print("PASS  Rubric lock verified (BRIEF_B, BRIEF_C, grade.py match RUBRIC_LOCK.json).")


def grade_one(cat, code, text_dir, out_dir, usage_file, key):
    text = (text_dir / f"{code}.md").read_text()
    last = ""
    err = ""
    for attempt in range(3):
        try:
            last, usage = G.ask(cat, text, key)
            out = G.parse(last)
            (out_dir / f"{code}.{cat}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
            with open(usage_file, "a") as f:
                f.write(json.dumps({"code": code, "cat": cat, "scrubbed": True,
                                    "reasoning_effort": "high", "usage": usage}) + "\n")
            return out
        except Exception as e:
            err = str(e)[:200]
            time.sleep(10 * (attempt + 1))
    (out_dir / f"{code}.{cat}.raw.txt").write_text(last)
    print(f"  {code}.{cat}: FAILED after 3 attempts ({err}); raw saved")
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--block", type=int, help="Grade only a specific block (1-8). Default: all blocks 1-8.")
    ap.add_argument("--texts", default=str(GRADING_DIR / "texts_scrubbed"),
                    help="Scrubbed texts directory (default: grading/texts_scrubbed)")
    ap.add_argument("--out", default=str(GRADING_DIR / "grades_scrubbed"),
                    help="Output grades directory (default: grading/grades_scrubbed)")
    ap.add_argument("--dry-run", action="store_true", help="Verify lock and scrubbed texts without calling API.")
    args = ap.parse_args()

    verify_rubric_lock()
    text_dir = Path(args.texts)
    out_dir = Path(args.out)
    key_runs = json.loads(BT.KEY.read_text())["runs"]
    BT.verify_directory(text_dir, key_runs)

    blocks = [args.block] if args.block else list(range(1, 9))
    codes = []
    for n in blocks:
        codes += (GRADING_DIR / f"block{n}_codes.txt").read_text().split()

    out_dir.mkdir(parents=True, exist_ok=True)
    done_b = sum((out_dir / f"{c}.B.json").exists() for c in codes)
    done_c = sum((out_dir / f"{c}.C.json").exists() for c in codes)
    print(f"{len(codes)} runs x 2 categories -> {out_dir}")
    print(f"Already completed: {done_b}/{len(codes)} B, {done_c}/{len(codes)} C", flush=True)

    if args.dry_run:
        print("DRY RUN OK — ready to grade.")
        return

    key = G.KEYFILE.read_text().strip()
    usage_file = GRADING_DIR / "usage_scrubbed.jsonl"
    for cat in ("B", "C"):
        for c in codes:
            if (out_dir / f"{c}.{cat}.json").exists():
                continue
            print(cat, c, G.counts(cat, grade_one(cat, c, text_dir, out_dir, usage_file, key)), flush=True)
    print("ALL SCRUBBED GRADING DONE", flush=True)


if __name__ == "__main__":
    main()
