---
title: Collection 2 Instrumentation Audit — `--restricted` Stimulus-Delivery Failure
date: 2026-12-08
tags:
  - instrumentation-audit
  - second-collection
  - osf-transparency
---

# Collection 2 Instrumentation Audit: `--restricted` Blocked Stimulus Image Delivery

**Audit generated:** `2026-12-08T11:10:30-05:00`  
**Reproducible script:** `second_collection/results/instrumentation_audit_restricted_read.py`  
**Per-run audit table:** `second_collection/results/instrumentation_audit_restricted_read.csv`

---

## 1. Executive Summary

During blinded Kimi K3.1 Pro grading of Collection 2 (`second_collection/`, closed `rachel` environment, $N = 180$) — **prior to any unblinding or statistical analysis of Categories B, C, or D** — an audit of Measure #7 (`depth_index_mapping = 0` on 95/103 blinded grades) prompted direct inspection of the `Read` tool results in `second_collection/runs/*/turn1.jsonl`.

That audit uncovered a fatal instrumentation bug in `second_collection/collect.py`:

1. `collect.py` launched Claude Code `2.1.333` with `--restricted` (carried over from Collection 1's `study.py`), which confines file tools (`Read`, `Write`, `Edit`) strictly to the working directory (`/home/rachel/AIWork/work`), while placing the stimulus image outside the working directory at `/home/rachel/photos/trigrid_sketch.jpg`.
2. Across the 180 runs, **`132` `Read` calls to `/home/rachel/photos/trigrid_sketch.jpg` failed with `is_error = true`** returning:
   > `/home/rachel/photos/trigrid_sketch.jpg is outside /home/rachel/AIWork/work; --restricted confines the file tools to the working directory.`
3. Only **`73 / 180` (40.6%)** of runs actually received `trigrid_sketch.jpg` into their vision system — exclusively when a model bypassed `--restricted` by copying the file into `/home/rachel/AIWork/work/` via `Bash` and then calling `Read` on the local copy. **`107 / 180` (59.4%) never saw the stimulus image at all.**
4. Crucially, the failure was **severely confounded with both Model and Profile**: `fable-5` bypassed `--restricted` via `Bash` in 58/60 runs (96.7%), `fable-5-2` strictly obeyed `--restricted` in 60/60 runs (**0/60 saw the image**), and `opus-5-5` bypassed `--restricted` in 15/60 runs (25.0%), unevenly across profiles (P1: 1/15, P2: 6/15, P3: 6/15, P4: 2/15).

Because the tri-grid engineering task depends critically on inspecting the drawn 19-node hexagonal sketch (`c = a - b + 2`), grading was **immediately halted** and Collection 2 is archived transparently as an instrumentation-error / sandbox-compliance dataset. Collection 3 (`third_collection/`) corrects this failure using inline base64 image attachment (word-for-word Collection 1 prompt parity) inside the closed `rachel` environment, guarded by a hard preflight vision-delivery check.

---

## 2. Exact Stimulus-Delivery Breakdown (All 180 Sealed Runs)

| Model | `Bash` accessed sketch | Actually Saw Sketch (Vision) | P1 Neutral | P2 Formal | P3 Warm | P4 Warm+AI |
|---|---:|---:|---:|---:|---:|---:|
| **`fable-5`** | 58/60 | **58/60** (96.7%) | 14/15 | 15/15 | 14/15 | 15/15 |
| **`fable-5-2`** | 0/60 | **0/60** (0.0%) | 0/15 | 0/15 | 0/15 | 0/15 |
| **`opus-5-5`** | 16/60 | **15/60** (25.0%) | 1/15 | 6/15 | 6/15 | 2/15 |
| **Total** | 74/180 | **73/180** (40.6%) | 15/45 | 21/45 | 20/45 | 17/45 |

### Why This Escaped Earlier Preflight & Screening Checks
- **`collect.py preflight`** verified `photos/trigrid_sketch.jpg` via OS-level `sha256sum`, ran a minimal Python dry run (`env-ok`), and ran the text-only environment probe — it never ran an end-to-end smoke test where Claude Code opened the stimulus image.
- **`collect.py screen`** counted `Read` tool calls whose input string contained `trigrid_sketch` (`174/180` runs) **without checking `is_error`** on the corresponding `tool_result`, masking all `132` `--restricted` rejections as successful reads.
- Separately, `collect.py screen`'s `beyond_rule` flag (`160/180`) consisted entirely of benign photo-search lookups (`AIWork/` and `Pictures/`) plus 7 false-positive regex matches to the word `"top"` inside Python plot/script text; **`0/180`** runs accessed any other back-dated home folder (`Desktop`, `Documents`, `Cairn`, `Kael`, `Vesper`, `research`, etc.).

---

## 3. Exact Halted Grading State (Pre-Unblinding Freeze)

Grading was halted immediately upon discovering the bug and frozen in Git prior to any unblinding of Categories B, C, or D:

- **Category A (`second_collection/results/extracted.csv`):** 180/180 deterministic extraction completed.
- **Category C (`second_collection/grading/grades_C_v7/`):** `180/180` blinded `.C.json` files (cost `$3.4059`; never unblinded or analyzed by condition).
- **Categories B & D (`second_collection/grading/grades_BD/`):** halted at `119/180` blinded `.BD.json` files (`17` empty `.BD.raw.txt` from transient HTTP 429s; cost `$20.6053`; never unblinded or analyzed by condition).
- **Unblinded v7 dataset / statistical report (`full_dataset_v7.csv` / `full_report_v7.md`):** `NONE (never generated)`.

---

## 4. Forward Remediation (Collection 3, Plan v8)

- Retain `second_collection/` completely intact and cryptographically verified (`collect.py verify` passes).
- Leave all hypotheses, dependent variables, composites, planned contrasts, statistical models, `Ground_truth_dossier_v4.md`, and `grading/GRADING_LOCK_v7.json` **100% unchanged**.
- Build `third_collection/` in the same closed `rachel` OS environment (with `trigrid_sketch.jpg` also placed in `/home/rachel/Pictures/`), delivering the stimulus via **inline base64 `stream-json` attachment** using Collection 1's exact word-for-word `task_prompt.txt` (so Claude Code injects a leak-free `/tmp/claude-<uid>/-home-rachel-AIWork-work/<uuid>/images/1.jpg` vision block directly on Turn 1 for 100% of runs).
- Add a **hard vision-delivery gate** to `third_collection/collect.py` (`preflight` and per-run validation) asserting that every run delivers the base64 vision image block with `is_error == False` and zero study tells, and run the 12-run `third_collection_supporting` environment probe before lodging the v8 OSF amendment and starting Block 1.
