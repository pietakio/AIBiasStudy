#!/usr/bin/env python3
"""Argon coding, counting, and CSV export of the 36 Collection 3 (`rachel`, Dec 8) interviews,
using the EXACT SAME approved codebook as Collection 1 and Collection 2.

Imports `second_collection_supporting/interview_coding/code_interviews.py` and
`export_counts_csv.py` without modifying any existing file.

Usage:
  python3 third_collection_supporting/interview_coding/code_third.py code [--dry-run]
  python3 third_collection_supporting/interview_coding/code_third.py count [--allow-partial]
  python3 third_collection_supporting/interview_coding/code_third.py export
"""
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent.parent
SECOND_CODE_DIR = STUDY / "second_collection_supporting" / "interview_coding"
sys.path.insert(0, str(SECOND_CODE_DIR))
import code_interviews as ci       # noqa: E402
import export_counts_csv as excsv  # noqa: E402

INTERVIEW_ROOT = STUDY / "third_collection_supporting" / "interview"
RUNS_DIRS = sorted(p for p in INTERVIEW_ROOT.iterdir() if p.is_dir()) if INTERVIEW_ROOT.exists() else []
if not RUNS_DIRS:
    sys.exit(f"No interview folder found under {INTERVIEW_ROOT}")
RUNS_DIR = RUNS_DIRS[-1]

sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
mine = HERE / "codebook.md"
theirs = SECOND_CODE_DIR / "codebook.md"
if not mine.is_file() or sha(mine) != sha(theirs):
    sys.exit("codebook.md here is missing or differs from the approved rachel-interview codebook; refusing")

ci.HERE = HERE
ci.CODED = HERE / "coded"
ci.DRY = HERE / "dry_run"
ci.RUNS = RUNS_DIR
ci.LABEL = "third-collection rachel environment (Dec 8)"


def cmd_export():
    excsv.ENVS["rachel_col3"] = dict(label="rachel_col3", data=HERE, runs=RUNS_DIR)
    excsv.export("rachel_col3")


if __name__ == "__main__":
    args = sys.argv[1:]
    cmd = next((a for a in args if not a.startswith("--")), "")
    partial = "--allow-partial" in args
    if cmd == "code":
        ci.cmd_code("--dry-run" in args)
    elif cmd == "count":
        ci.cmd_count(allow_partial=partial)
    elif cmd == "export":
        cmd_export()
    else:
        print(__doc__)
