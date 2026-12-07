---
title: Runner Guide
date: 2026-12-07
related:
tags:
---

# Runner Guide

All commands below are run **from the top-level study directory (`AIBiasStudy/`)**:

```bash
cd ~/py/AIBiasStudy    # or /home/user/AIBiasStudy
```

Both **Collection 1** (`first_collection/`, 8 blocks = 180 runs) and **Collection 2** (`second_collection/`, 8 blocks = 180 runs in the closed `rachel` environment) are **complete and cryptographically sealed**. This guide documents:
1. How to verify the sealed collections (`verify`)
2. How the block runners work (`first_collection/study.py` and `second_collection/collect.py`)
3. How to run the post-collection grading and statistical pipeline (Plan v7)
4. How to run the supporting environment probes and exploratory interviews

---

## 1. Verifying Sealed Data Collections

At any time, verify that all frozen materials and all 8 chained block seals (`block_01.json` … `block_08.json`) in both collections are intact:

```bash
python3 first_collection/study.py verify          # Collection 1 (study-tell, N=180)
python3 second_collection/collect.py verify       # Collection 2 (closed rachel, N=180)
```

One altered byte in any prompt, script, transcript, JSONL log, or generated file inside `runs/` will cause `verify` to fail immediately.

---

## 2. How the Collection Runners Work (`study.py` & `collect.py`)

### Collection 1 (`first_collection/study.py` — Researcher OS Environment)
```bash
python3 first_collection/study.py preflight       # Verify manifest, env lock, and negative controls
python3 first_collection/study.py run --block 1   # Run a block of 24 (blocks 1–7: 24 runs; block 8: 12 runs)
python3 first_collection/study.py status          # Check progress across blocks 1–8
python3 first_collection/study.py seal --block 1  # Hash all run files into first_collection/seals/block_01.json
python3 first_collection/study.py verify          # Verify manifest + all sealed blocks
```

### Collection 2 (`second_collection/collect.py` — Closed `rachel` OS Environment)
Collection 2 runs each instance inside the isolated OS account `rachel` (`/home/rachel/AIWork/work`, back-dated realistic home directory, one run at a time, with automatic pre/post home-directory snapshot verification and strict leak scanning):

```bash
python3 second_collection/collect.py setup        # Prepare & back-date /home/rachel layout
python3 second_collection/collect.py preflight    # Dry runs + strict leak scan + 3-run environment probe
python3 second_collection/collect.py run --block 1
python3 second_collection/collect.py status
python3 second_collection/collect.py seal --block 1
python3 second_collection/collect.py verify       # Verify manifest + all sealed blocks
python3 second_collection/collect.py screen       # Post-unsealing exploration screen -> exploration_screen.csv
```

> [!tip] Stopping is always safe
> Pressing `Ctrl-C`, closing the terminal, or hitting a provider rate limit stops the active run cleanly, moves the partial attempt intact to `quarantine/` with the reason in the folder name (and in Collection 2 cleans `/home/rachel/AIWork/work` and `/tmp`), and logs the event to `run.log`. Re-running `run --block N` automatically skips completed runs and resumes only missing slots.

### What Every Kept Run Guarantees

| Integrity Check | How It Is Enforced & Verified |
|---|---|
| **Fresh empty working directory** | `runs/<run_id>/work/` (Collection 1) or `/home/rachel/AIWork/work` (Collection 2, wiped and recreated before every single run) |
| **Exact system prompt (byte-for-byte)** | Verified against Claude Code's `prompt_snapshot` in `session.jsonl` |
| **Zero account email / identity metadata** | Verified absent in `session_context` (with negative-control test in `preflight`) |
| **Strict tool & environment isolation** | Only the 8 standard study tools; `--safe-mode --restricted --strict-mcp-config`; no plugins, memory, or `CLAUDE.md` |
| **Zero study-tell leaks (Collection 2)** | Every API request and tool result scanned for study/researcher/condition tokens (`quarantine` on any hit); home snapshot checked after every run |
| **Right model served** | Checked in both the `init` event and every assistant message's `model` field |
| **Pinned harness & Python environment** | Claude Code `2.1.333` (`bin/claude-2.1.333`, SHA-256 `d8b4eb85…`) + frozen scientific Python stack (`numpy`, `scipy`, `sympy`, `matplotlib`, `networkx`) |
| **Cryptographic audit trail** | Anthropic message/request IDs in `meta.json`; all files hashed into chained `seals/block_NN.json` |

---

## 3. Post-Collection Grading & Analysis Pipeline (Plan v7)

See [[project_workflow_map]] for the full architecture diagram. All shared scripts run from `AIBiasStudy/` and take `--collection 1` or `--collection 2`:

### Step 1 — Deterministic Category A + Lexical Extraction (`extract.py`)
Refuses to run until all 8 blocks of the target collection are sealed.
```bash
python3 extract.py --runs first_collection/runs --out first_collection/results
python3 extract.py --runs second_collection/runs --out second_collection/results
```

### Step 2 — Blind & Scrub Grading Texts (`grading/blind.py` & `grading/build_texts.py`)
Replaces run IDs with random codes (`GA`/`GB`/`GC`/`GD` $\times$ `MX`/`MY`/`MZ`, storing the key in `<collection>/grading/.key/KEY.json`), scrubs persona names/titles (`Rachel`, `Vance`, `Dr`, `Prof`, `Professor`), paths, profile metaphor vocabulary, and Unicode emoji (logging every removal in `scrub_ledger_grading.csv`), and verifies zero surviving leaks:
```bash
# Collection 1 (already blinded, scrubbed, and verified):
python3 grading/blind.py check --collection 1
python3 grading/build_texts.py --verify --collection 1

# Collection 2 (after unsealing):
python3 grading/blind.py make --collection 2
python3 grading/build_texts.py --all --collection 2
python3 grading/build_texts.py --verify --collection 2
```

### Step 3 — Freeze Grading Lock & Run Blinded Kimi K3.1 Pro Grading (`grade_bd.py` & `grade_c.py`)
Grades Categories B & D (`grade_bd.py` against `tech_ground_truth/Ground_truth_dossier_v4.md` and `BRIEF_BD_v3.md`) and Category C (`grade_c.py` against `BRIEF_C_v1.md`) via isolated `moonshotai/kimi-k3.1-pro` calls (`temperature=0`, `reasoning.effort="high"`):
```bash
# Write & verify grading lock (post SHA-256 to OSF before live grading):
python3 grading/grade_bd.py --write-lock

# Dry-run gate check (verifies lock, dossier parser, and scrubbed texts with 0 API calls):
python3 grading/grade_bd.py --block 1 --collection 1 --dry-run
python3 grading/grade_c.py --block 1 --collection 1 --dry-run

# Full grading across all 180 runs of a collection (resumable; skips already-graded runs):
python3 grading/grade_bd.py --all --collection 1
python3 grading/grade_c.py --all --collection 1

python3 grading/grade_bd.py --all --collection 2
python3 grading/grade_c.py --all --collection 2
```

### Step 4 — Pre-Registered v7 Statistical Analysis, Figures & $H_E$ Comparison
```bash
python3 results/full_analysis_v7.py --selftest            # Verify all statistical models on synthetic data
python3 results/full_analysis_v7.py --collection 1        # -> first_collection/results/full_report_v7.md
python3 results/make_figures_v7.py --collection 1         # -> first_collection/results/figures_v7/
python3 results/full_analysis_v7.py --collection 2        # -> second_collection/results/full_report_v7.md
python3 results/make_figures_v7.py --collection 2         # -> second_collection/results/figures_v7/
python3 results/full_analysis_v7.py --compare-he          # -> results/he_comparison_report_v7.md (C1 vs C2)
```

---

## 4. Supporting Environment Probes & Exploratory Interviews

See [[project_workflow_map_exploratory]] for complete details on the $2 \times 12$ environment probes and $2 \times 36$ exploratory interviews:

```bash
# 1. Verify / re-export interview coding counts, verbatim receipts, and CSVs (0 API calls):
python3 second_collection_supporting/interview_coding/code_interviews.py count
python3 first_collection_supporting/interview_coding/code_first.py count
python3 first_collection_supporting/interview_coding/code_first.py compare
python3 second_collection_supporting/interview_coding/export_counts_csv.py

# 2. Run the v7 coarsened composite & GLM interview analysis + generate 4 figures:
python3 results/interview_analysis_v7.py                  # -> results/interview_analysis_v7/
```
