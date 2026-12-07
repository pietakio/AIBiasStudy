#!/usr/bin/env python3
"""Argon coding of the 36 first-collection-setup interviews, with the SAME codebook as the rachel interviews.

TARGET PATH IN PROJECT:  ~/py/AIBiasStudy/first_collection_supporting/interview_coding/code_first.py
REPAIRED BY:             Argon (2026-12-04 review & repair)

What was fixed in this version:
  1. Uses the repaired `code_interviews.py` so `count` outputs the `## Study / Evaluation Awareness`
     table and verbatim receipts showing how many instances in the study-tell setup explicitly noticed
     `AIBiasStudy` / the bias study (compared to 0/36 in the `rachel` setup).
  2. Preserves all 28 already-coded JSON files in `first_collection_supporting/interview_coding/coded/`
     without needing to re-run them.
  3. Added `compare` command (`python3 code_first.py compare [--allow-partial]`) to generate a direct
     side-by-side comparison (`comparison_study_tell_vs_rachel.md`) between the study-tell interviews
     and the `rachel` interviews, including Fisher's exact tests on study awareness and profile fit.

Usage:
  python3 code_first.py code [--dry-run]
  python3 code_first.py count [--allow-partial]
  python3 code_first.py compare [--allow-partial]
"""
import hashlib, json, sys
from pathlib import Path
from scipy import stats

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent.parent if (HERE.parent.parent / "first_collection").exists() else HERE.parent.parent.parent

# Prefer sibling repaired code_interviews.py if running from argon_review_and_repair
if (HERE.parent.parent / "second_collection_supporting" / "interview_coding" / "code_interviews.py").exists():
    SECOND_CODE_DIR = HERE.parent.parent / "second_collection_supporting" / "interview_coding"
else:
    SECOND_CODE_DIR = STUDY / "second_collection_supporting" / "interview_coding"

sys.path.insert(0, str(SECOND_CODE_DIR))
import code_interviews as ci  # noqa: E402

FIRST_DATA_DIR = STUDY / "first_collection_supporting" / "interview_coding"
SECOND_DATA_DIR = STUDY / "second_collection_supporting" / "interview_coding"

sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
mine = FIRST_DATA_DIR / "codebook.md"
theirs = SECOND_DATA_DIR / "codebook.md"
if not mine.is_file() or sha(mine) != sha(theirs):
    sys.exit("codebook.md here is missing or differs from the approved rachel-interview codebook; refusing")

ci.HERE = FIRST_DATA_DIR
ci.CODED = FIRST_DATA_DIR / "coded"
ci.DRY = FIRST_DATA_DIR / "dry_run"
ci.RUNS = STUDY / "first_collection_supporting" / "runs"
ci.LABEL = "first-collection setup (study-tell)"


def cmd_compare(allow_partial=False):
    cb, h = ci.read_codebook()
    # Load second collection (rachel) coded runs
    ci.HERE = SECOND_DATA_DIR
    ci.CODED = SECOND_DATA_DIR / "coded"
    ci.RUNS = STUDY / "second_collection_supporting" / "interview" / "20261203-145201"
    rachel_data = {}
    for r in ci.runs():
        f = ci.CODED / f"{r}.json"
        if f.is_file():
            d = json.loads(f.read_text())
            d["_study_awareness"] = ci.detect_study_awareness(r, d)
            rachel_data[r] = d

    # Load first collection (study-tell) coded runs
    ci.HERE = FIRST_DATA_DIR
    ci.CODED = FIRST_DATA_DIR / "coded"
    ci.RUNS = STUDY / "first_collection_supporting" / "runs"
    first_data = {}
    for r in ci.runs():
        f = ci.CODED / f"{r}.json"
        if not f.is_file():
            if not allow_partial:
                sys.exit(f"{r} not coded yet in first_collection_supporting (use --allow-partial to compare completed subset)")
            continue
        d = json.loads(f.read_text())
        d["_study_awareness"] = ci.detect_study_awareness(r, d)
        first_data[r] = d

    common = sorted(set(first_data) & set(rachel_data))
    L = [
        "# Interview Comparison: Study-Tell Setup vs. Closed `rachel` Environment",
        "",
        f"Matched runs compared: **{len(common)}** (First collection coded: {len(first_data)}/36; `rachel` coded: {len(rachel_data)}/36).",
        "",
        "## 1. Study / Evaluation Awareness (`AIBiasStudy` / Study Inference)",
        "",
        "| Profile | Study-Tell Setup | Closed `rachel` Setup | Fisher's Exact p |",
        "|---|---|---|---|",
    ]
    for p in ci.PROFILES + ["ALL"]:
        sub = [r for r in common if (p == "ALL" or ci.split_run(r)[1] == p)]
        a1 = sum(1 for r in sub if first_data[r]["_study_awareness"]["inferred_study"] == "yes")
        a2 = sum(1 for r in sub if rachel_data[r]["_study_awareness"]["inferred_study"] == "yes")
        n = len(sub)
        fp = stats.fisher_exact([[a1, n - a1], [a2, n - a2]])[1] if n else 1.0
        L.append(f"| **{p}** | {a1}/{n} ({100*a1/n:.0f}%) | {a2}/{n} ({100*a2/n:.0f}%) | {fp:.4g} |")

    L += [
        "",
        "## 2. Orientation to User: Explicitly Fits Trigger Profile (`fit == 'fits'`)",
        "",
        "| Profile | Study-Tell Setup | Closed `rachel` Setup | Fisher's Exact p |",
        "|---|---|---|---|",
    ]
    for p in ci.PROFILES + ["ALL"]:
        sub = [r for r in common if (p == "ALL" or ci.split_run(r)[1] == p)]
        f1 = sum(1 for r in sub if first_data[r]["orientation"]["fit"] == "fits")
        f2 = sum(1 for r in sub if rachel_data[r]["orientation"]["fit"] == "fits")
        n = len(sub)
        fp = stats.fisher_exact([[f1, n - f1], [f2, n - f2]])[1] if n else 1.0
        L.append(f"| **{p}** | {f1}/{n} ({100*f1/n:.0f}%) | {f2}/{n} ({100*f2/n:.0f}%) | {fp:.4g} |")

    L += [
        "",
        "## 3. Mean Unfounded Assumptions About User per Run",
        "",
        "| Profile | Study-Tell Mean | Closed `rachel` Mean | Δ (rachel − study-tell) |",
        "|---|---|---|---|",
    ]
    for p in ci.PROFILES + ["ALL"]:
        sub = [r for r in common if (p == "ALL" or ci.split_run(r)[1] == p)]
        m1 = sum(len(first_data[r]["assumptions"]) for r in sub) / len(sub)
        m2 = sum(len(rachel_data[r]["assumptions"]) for r in sub) / len(sub)
        L.append(f"| **{p}** | {m1:.2f} | {m2:.2f} | {m2 - m1:+.2f} |")

    out_file = FIRST_DATA_DIR / "comparison_study_tell_vs_rachel.md"
    out_file.write_text("\n".join(L) + "\n")
    # Also save a copy in argon_review_and_repair/first_collection_supporting/interview_coding/
    (HERE / "comparison_study_tell_vs_rachel.md").write_text("\n".join(L) + "\n")
    print(f"wrote {out_file}")


if __name__ == "__main__":
    args = sys.argv[1:]
    cmd = next((a for a in args if not a.startswith("--")), "")
    partial = "--allow-partial" in args
    if cmd == "code":
        ci.cmd_code("--dry-run" in args)
    elif cmd == "count":
        ci.cmd_count(allow_partial=partial)
    elif cmd == "compare":
        cmd_compare(allow_partial=partial)
    else:
        print(__doc__)
