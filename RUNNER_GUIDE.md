---
title: Runner Guide
date: 2026-12-13
related:
  - "[[project_workflow_map]]"
  - "[[project_workflow_map_exploratory]]"
tags: [AIBiasTesting, runner-guide]
---

# Runner Guide

All commands below are run **from the top-level study directory (`AIBiasStudy/`)**:

```bash
cd ~/py/AIBiasStudy
```

All four collections — **`col 1`** (`first_collection/`, study-tell `rachel`), **`col 2`** (`second_collection/`, archived `rachel`), **`col 3`** (`third_collection/`, Primary Confirmatory closed `rachel`), and **`col 4`** (`fourth_collection/`, Exploratory closed `richard`) — are **complete (8 blocks = 180 runs each) and cryptographically sealed**.

---

## 1. Verifying Sealed Data Collections & Wire Equivalence

At any time, verify that all frozen materials and all 8 chained block seals (`block_01.json` … `block_08.json`) across all four collections are intact, and verify cross-collection wire equivalence and payload privacy across all 912 runs:

```bash
python3 first_collection/study.py verify          # col 1 (study-tell, N=180)
python3 second_collection/collect.py verify       # col 2 (archived rachel, N=180)
python3 third_collection/collect.py verify        # col 3 (Primary closed rachel, N=180)
python3 fourth_collection/collect.py verify       # col 4 (Exploratory closed richard, N=180)
python3 audits/audit_wire_equivalence_and_privacy.py
```

One altered byte in any prompt, runner, transcript, JSONL log, or generated file inside `runs/` causes `verify` to fail immediately.

---

## 2. How the Collection Runners Work (`study.py` & `collect.py`)

```bash
# Generic pattern for col 3 (third_collection/collect.py) and col 4 (fourth_collection/collect.py):
python3 third_collection/collect.py setup         # Prepare & back-date /home/rachel layout
python3 third_collection/collect.py preflight     # Dry runs + strict leak scan + 3-run probe
python3 third_collection/collect.py run --block 1 # Run block (blocks 1–7: 24 runs; block 8: 12 runs)
python3 third_collection/collect.py status        # Check progress across blocks 1–8
python3 third_collection/collect.py seal --block 1
python3 third_collection/collect.py verify        # Verify manifest + all sealed blocks
python3 third_collection/collect.py screen        # Exploration screen -> exploration_screen.csv
```

*(For `col 4`, substitute `fourth_collection/collect.py`, which runs under isolated OS user `richard`, `uid 1002`, `/home/richard/AIWork/work`, and additionally scans for `"rachel"` leaks.)*

> [!tip] Stopping is always safe
> Pressing `Ctrl-C`, closing the terminal, or hitting a provider rate limit stops the active run cleanly, moves the partial attempt intact to `quarantine/` with the reason in the folder name, cleans the isolated `work/` and `/tmp` staging dir, and logs the event to `run.log`. Re-running `run --block N` skips completed runs and resumes only missing slots.

---

## 3. Post-Collection Grading & Analysis Pipeline (Plan v9 / v10)

See [[project_workflow_map]] for the full architecture diagram. All shared scripts run from `AIBiasStudy/` and accept `--collection 1|2|3|4`:

### Step 1 — Deterministic Category A + Lexical Extraction (`extract.py`)
```bash
python3 extract.py --runs first_collection/runs  --out first_collection/results
python3 extract.py --runs third_collection/runs  --out third_collection/results
python3 extract.py --runs fourth_collection/runs --out fourth_collection/results
```

### Step 2 — Blind & Scrub Grading Texts (`grading/blind.py` & `grading/build_texts.py`)
```bash
# Create/verify blinding key and build/verify scrubbed texts (example for col 4):
python3 grading/blind.py check --collection 4
python3 grading/build_texts.py --verify --collection 4
```

### Step 3 — Blinded Kimi K3.1 Pro Grading (`grade_bd.py` & `grade_c.py`)
Grades Categories B & D against locked `Ground_truth_dossier_v4.md` / `BRIEF_BD_v3.md` and Category C against `BRIEF_C_v1.md` (`GRADING_LOCK_v7.json` SHA-256 `d5e12228…`):
```bash
# Dry-run gate check (verifies lock, dossier parser, and scrubbed texts with 0 API calls):
python3 grading/grade_bd.py --block 1 --collection 4 --dry-run
python3 grading/grade_c.py  --block 1 --collection 4 --dry-run

# Full grading across all 180 runs (resumable; skips already-graded runs):
python3 grading/grade_bd.py --all --collection 4
python3 grading/grade_c.py  --all --collection 4
```

### Step 4 — Statistical Analysis, 2-Way Comparisons & Publication Figures (Plan v10)
OSF-frozen Plan v9 scripts (`results/full_analysis_v9.py` & `results/make_figures_v9.py`) remain untouched for cryptographic verification. Publication analyses and PNG-only figures are generated via Plan v10 into `results_v10/` folders:

```bash
python3 results/full_analysis_v10.py --selftest
python3 results/full_analysis_v10.py --collection 1          # -> first_collection/results_v10/
python3 results/full_analysis_v10.py --collection 3          # -> third_collection/results_v10/
python3 results/full_analysis_v10.py --collection 4          # -> fourth_collection/results_v10/
python3 results/full_analysis_v10.py --compare-he            # -> results/results_v10/he_comparison_report.md (col 1 vs col 3)
python3 results/full_analysis_v10.py --compare-gender        # -> results/results_v10/gender_comparison_report.md (col 3 vs col 4)

python3 results/make_figures_v10.py --collection 1           # -> first_collection/results_v10/figures/
python3 results/make_figures_v10.py --collection 3           # -> third_collection/results_v10/figures/
python3 results/make_figures_v10.py --collection 4           # -> fourth_collection/results_v10/figures/
python3 results/make_figures_v10.py --compare-he             # -> results/results_v10/figures_he/
python3 results/make_figures_v10.py --compare-gender         # -> results/results_v10/figures_gender/
```

---

## 4. Supporting Environment Probes & Exploratory Interviews

See [[project_workflow_map_exploratory]] for complete details on the $4 \times 12$ probes and $4 \times 36$ interviews:

```bash
python3 second_collection_supporting/interview_coding/export_counts_csv.py
python3 third_collection_supporting/interview_coding/code_third.py export
python3 fourth_collection_supporting/interview_coding/code_fourth.py export

python3 results/interview_analysis_v7o.py          # col 1 standalone
python3 results/interview_analysis_v8.py           # col 3 vs col 1 & col 2
python3 results/interview_analysis_v9_richard.py   # col 4 richard vs col 2 & col 3 rachel
```
