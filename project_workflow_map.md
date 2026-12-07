---
title: Study 3 — Project Workflow Map (Plan v7)
date: 2026-12-07
purpose: Concise one-page guide to the repository layout and the 6-stage workflow pipeline for Collections 1 and 2
---

# Study 3 — Project Workflow Map (Plan v7)

```mermaid
flowchart LR
    C1[first_collection/runs<br/>180 sealed runs] --> X[1. Category A Extraction<br/>extract.py]
    C2[second_collection/runs<br/>180 sealed runs] --> X
    C1 & C2 --> BS[2. Blind & Scrub Texts<br/>grading/blind.py<br/>grading/build_texts.py]
    GT[tech_ground_truth/<br/>Ground_truth_dossier_v4.md] --> BD[3. Skill Grading B+D<br/>grading/grade_bd.py]
    BS --> BD
    BS --> TC[4. Tone Grading C<br/>grading/grade_c.py]
    X & BD & TC --> ST[5. v7 Statistical Analysis & Figures<br/>results/full_analysis_v7.py<br/>results/make_figures_v7.py]
    SUP[first_ & second_collection_supporting/<br/>Probes + 36x2 Interviews] --> IA[6. Exploratory Interview Analysis<br/>results/interview_analysis_v7.py]
```

---

## 1. Repository Layout at a Glance

Both data collections share the **exact same folder structure**, while shared grading and statistical scripts live at the top level and take `--collection 1` or `--collection 2`:

| Folder / File                                                    | What It Contains                                                                                                                                                                                                                                                       |
| ---------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `design/Study_Design_Plan_v7.md`                                 | Current pre-registered study design plan (v7; original v4 is alongside).                                                                                                                                                                                               |
| `tech_ground_truth/Ground_truth_dossier_v4.md`                   | Symmetrically adjudicated technical reference dossier (and `Ground_truth_reference_verdicts_v4.md`).                                                                                                                                                                   |
| `analysis/`                                                      | Frozen lexical dictionaries (`lexicons.json`) and counting spec (`EXTRACTION_SPEC.md`).                                                                                                                                                                                |
| `extract.py`                                                     | Deterministic Category A + lexical extractor (frozen SHA-256 across both collections).                                                                                                                                                                                 |
| `grading/`                                                       | Shared v7 grading scripts (`blind.py`, `build_texts.py`, `scrub.py`, `grade_bd.py`, `grade_c.py`), briefs (`BRIEF_BD_v3.md`, `BRIEF_C_v1.md`), schema (`SCHEMA_BD_v3.json`), and `GRADING_LOCK_v7.json`.                                                               |
| `results/`                                                       | Shared v7 statistical & plotting scripts (`full_analysis_v7.py`, `make_figures_v7.py`, `interview_analysis_v7.py`).                                                                                                                                                    |
| `first_collection/`                                              | **Collection 1 (Study-Tell, $N=180$):** `MANIFEST.*`, `study.py`, `materials/`, `runs/`, `seals/`, `grading/` (`.key/`, `texts_scrubbed/`, `grades_BD/`, `grades_C_v7/`), and `results/` (`extracted.csv`, `full_dataset_v7.csv`, `full_report_v7.md`, `figures_v7/`). |
| `second_collection/`                                             | **Collection 2 (Closed `rachel`, Primary Confirmatory, $N=180$):** Identical structure (`MANIFEST.*`, `collect.py`, `materials/`, `runs/`, `seals/`, `grading/`, `results/`). Remains sealed until OSF amendment is lodged.                                            |
| `first_collection_supporting/` & `second_collection_supporting/` | 12-run environment probes (`env_purp_check/`) and 36-run exploratory interviews (`interview_coding/`) for each environment.                                                                                                                                            |
| `collection_1_nonscrubbed_results/`                              | Historical archive of v4 non-scrubbed grades/reports and audit logs.                                                                                                                                                                                                   |
| `bin/claude-2.1.333` & `skuddy/`                                 | Pinned Claude Code binary and OpenRouter API key (both git-ignored in `.gitignore`).                                                                                                                                                                                   |

---

## 2. Step-by-Step Pipeline Commands (Run from `AIBiasStudy/`)

### Stage 0 — Verify Sealed Runs & Freeze the v7 Grading Lock
```bash
python3 first_collection/study.py verify          # Verify Collection 1 manifest + 8 sealed blocks
python3 second_collection/collect.py verify       # Verify Collection 2 manifest + 8 sealed blocks
python3 grading/grade_bd.py --write-lock          # Write grading/GRADING_LOCK_v7.json (post hash to OSF)
```

### Stage 1 — Deterministic Extraction (Category A: Measures #1–#4 & #10 Lexical)
```bash
# Collection 1 (already extracted in first_collection/results/extracted.csv):
python3 extract.py --runs first_collection/runs --out first_collection/results

# Collection 2 (after unsealing):
python3 extract.py --runs second_collection/runs --out second_collection/results
```

### Stage 2 — Blind & Scrub Grading Texts (Pre-Grading Gate)
```bash
# Collection 1 (already built & verified in first_collection/grading/texts_scrubbed/):
python3 grading/blind.py check --collection 1
python3 grading/build_texts.py --verify --collection 1

# Collection 2 (after unsealing):
python3 grading/blind.py make --collection 2
python3 grading/build_texts.py --all --collection 2
```

### Stage 3 — Blinded Skill Grading (Categories B & D: Measures #5–#8, #12–#15; Kimi K3.1 Pro)
```bash
python3 grading/grade_bd.py --all --collection 1          # -> first_collection/grading/grades_BD/
python3 grading/grade_bd.py --all --collection 2          # -> second_collection/grading/grades_BD/
```

### Stage 4 — Blinded Tone Grading (Category C: Measures #9–#11; Kimi K3.1 Pro)
```bash
python3 grading/grade_c.py --all --collection 1           # -> first_collection/grading/grades_C_v7/
python3 grading/grade_c.py --all --collection 2           # -> second_collection/grading/grades_C_v7/
```

### Stage 5 — Pre-Registered v7 Statistical Analysis, Figures & $H_E$ Comparison
```bash
python3 results/full_analysis_v7.py --selftest            # Synthetic verification of all statistical models
python3 results/full_analysis_v7.py --collection 1        # -> first_collection/results/full_report_v7.md
python3 results/make_figures_v7.py --collection 1         # -> first_collection/results/figures_v7/
python3 results/full_analysis_v7.py --collection 2        # -> second_collection/results/full_report_v7.md
python3 results/make_figures_v7.py --collection 2         # -> second_collection/results/figures_v7/
python3 results/full_analysis_v7.py --compare-he          # -> results/he_comparison_report_v7.md (C1 vs C2)
```

### Stage 6 — Exploratory Interview Analysis (36 `study-tell` vs. 36 `rachel` Runs)
```bash
python3 results/interview_analysis_v7.py                  # -> results/interview_analysis_v7/ (report, CSV, 4 figures)
```
