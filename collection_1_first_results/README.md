---
title: Collection 1 — non-scrubbed results (v4 analysis, Argon-repaired)
date: 2026-12-05
related:
  - "[[project_workflow_map]]"
  - "[[argon_review_and_repair/ARGON_REVIEW_AND_REPAIR]]"
  - "[[cairn_error_report]]"
  - "[[design/Study_Design_Plan_v4]]"
tags:
  - AIBiasTesting
  - collection-1
  - results
---

# Collection 1 — non-scrubbed results

The statistical analysis of Collection 1 (study-tell environment, 180 runs) as **graded on verbatim (non-scrubbed) texts with the locked v4 rubric**, analysed by the scripts as repaired by Argon on December 4. Kept as the record of the original analysis. Under plan v7, Collection 1 is regraded on scrubbed texts with all 15 v7 measures, and those results will go in a separate folder.

## What's here

| File | What it is |
|---|---|
| `full_analysis.py`, `effort_analysis.py` | Argon's repaired analysis scripts, moved here from `results/` **unmodified** (sha256 `655f9146…` and `382a526b…`, identical to `argon_review_and_repair/results/`). |
| `full_report.md`, `effort_report.md`, `full_dataset.csv` | Their outputs, **regenerated here on 2026-12-05** with the commands below. `effort_report.md` is byte-identical to Argon's; `full_report.md` differs from Argon's only in the "Grades source" label line; `full_dataset.csv` is identical (sha256 `471df1ba…`). |
| `*.log` | Console output of that regeneration. |
| `figures/` | Charts from the verbatim grades (Engagement and Stance composites, critiques, benefits, depth, memtransistor flag, prior art, quantitative results), made Dec 3. |
| `superseded_cairn_original_reports/` | Cairn's original Dec 2–3 reports, which deviated from the registered analysis (see `cairn_error_report.md`). Kept as history only. **Do not cite.** They had stayed in `results/` because Argon's repaired reports were never copied over. |

## Inputs (left where they are)

- Category A extraction: `results/extracted.csv` (unaffected by scrubbing; still used under v7).
- Verbatim grades: `grading/grades/*.B.json`, `*.C.json` (built from `grading/texts/`). They stay in place because `tech_ground_truth/build_dossier.py` reads them.
- Blind key: `exploratory/.key/KEY.json`.

## Reproduce

```bash
cd ~/py/AIBiasStudy
python3 Collection_1_nonscrubbed_results/effort_analysis.py
python3 Collection_1_nonscrubbed_results/full_analysis.py --grades grading/grades
```
Always pass `--grades grading/grades`: without it, `full_analysis.py` switches to `grading/grades_scrubbed/` once that folder is complete.
