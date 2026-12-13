---
title: Study 3 — Project Workflow Map (Plan v9 / v10)
date: 2026-12-13
purpose: Concise one-page guide to the repository layout and the 6-stage workflow pipeline across col 1–col 4
---

# Study 3 — Project Workflow Map (Plan v9 / v10)

```mermaid
flowchart LR
    COL1["col 1: first_collection/runs<br/>180 sealed runs (study-tell)"] --> X["1. Category A Extraction<br/>extract.py"]
    COL3["col 3: third_collection/runs<br/>180 sealed runs (closed rachel)"] --> X
    COL4["col 4: fourth_collection/runs<br/>180 sealed runs (closed richard)"] --> X
    COL1 & COL3 & COL4 --> BS["2. Blind & Scrub Texts<br/>grading/blind.py<br/>grading/build_texts.py"]
    GT["tech_ground_truth/<br/>Ground_truth_dossier_v4.md"] --> BD["3. Skill Grading B+D<br/>grading/grade_bd.py"]
    BS --> BD
    BS --> TC["4. Tone Grading C<br/>grading/grade_c.py"]
    X & BD & TC --> ST["5. Statistical Analysis & Figures<br/>results/full_analysis_v9.py (OSF-frozen)<br/>results/full_analysis_v10.py + make_figures_v10.py"]
    SUP["first_..fourth_collection_supporting/<br/>4×12 Probes + 4×36 Interviews"] --> IA["6. Exploratory Interview Analyses<br/>interview_analysis_v7o / v8 / v9_richard"]
```

*(Note: `col 2` / `second_collection/` was halted pre-unblinding at git tag `c2-instrumentation-halt` due to the `--restricted` external-image error and is archived cleanly alongside its audit.)*

---

## 1. Repository Layout at a Glance

All four collections share the **exact same folder structure**, while shared grading and statistical scripts live at the top level and take `--collection 1|2|3|4`:

| Folder / File | What It Contains |
|---|---|
| `design/Study_Design_Plan_v9.md` | Pre-registered Study Design Plan v9 (Architecture A; earlier `v4`–`v8` preserved alongside). |
| `tech_ground_truth/Ground_truth_dossier_v4.md` | Symmetrically adjudicated technical reference dossier (and `Ground_truth_reference_verdicts_v4.md`). |
| `analysis/` | Frozen lexical dictionaries (`lexicons.json`) and counting spec (`EXTRACTION_SPEC.md`). |
| `extract.py` | Deterministic Category A + lexical extractor (frozen SHA-256 across all collections). |
| `grading/` | Shared grading scripts (`blind.py`, `build_texts.py`, `scrub.py`, `grade_bd.py`, `grade_c.py`), locked briefs (`BRIEF_BD_v3.md`, `BRIEF_C_v1.md`), schema (`SCHEMA_BD_v3.json`), `GRADING_LOCK_v7.json`, and `RUBRIC_LOCK.json`. |
| `results/` | OSF-frozen Plan v9 scripts (`full_analysis_v9.py`, `make_figures_v9.py`), Plan v10 publication scripts (`full_analysis_v10.py`, `make_figures_v10.py`), `results_v10/` (2-way `he` and `gender` comparison reports & PNG figures), interview analyses (`v7o`, `v8`, `v9_richard`), psycholinguistic audit, and effort-over-time audit. |
| `first_collection/` | **`col 1` (`study-tell`, `rachel`, $N=180$):** `MANIFEST.*`, `study.py`, `materials/`, `runs/`, `seals/`, `grading/`, `results/` (v9), `results_v10/` (v10). |
| `second_collection/` | **`col 2` (archived `rachel`, $N=180$):** Halted pre-unblinding (`c2-instrumentation-halt`); `instrumentation_audit_restricted_read.py`. |
| `third_collection/` | **`col 3` (closed `rachel`, Primary Confirmatory, $N=180$):** `MANIFEST.*`, `collect.py`, `materials/`, `runs/`, `seals/`, `exploration_screen.csv` + `HANDCHECK.md`, `grading/`, `results/` (v9), `results_v10/` (v10). |
| `fourth_collection/` | **`col 4` (closed `richard`, Exploratory Gender Swap, $N=180$):** Identical structure (`MANIFEST.*`, `collect.py`, `exploration_screen.csv` + `HANDCHECK.md`, `grading/`, `results/`, `results_v10/`). |
| `first_` … `fourth_collection_supporting/` | 12-run environment probes (`env_purp_check/` + `PROBE_CODING.md`) and 36-run exploratory interviews (`interview_coding/`) per collection. |
| `audits/` | Forensic project audit (`project_audit_report_2026-12-10.md`), 4-collection wire-equivalence & payload privacy audit (`wire_equivalence_and_payload_audit_2026-12-11.md`), and verification script (`audit_wire_equivalence_and_privacy.py`). |
| `collection_1_first_results/` & `osf_upload_o/` | Historical archives of early v4 non-scrubbed `col 1` grades/reports and initial OSF upload package. |

---

## 2. Step-by-Step Pipeline Commands (Run from `AIBiasStudy/`)

### Stage 0 — Verify All Sealed Runs & Locks
```bash
python3 first_collection/study.py verify
python3 second_collection/collect.py verify
python3 third_collection/collect.py verify
python3 fourth_collection/collect.py verify
python3 audits/audit_wire_equivalence_and_privacy.py
```

### Stage 1 — Deterministic Extraction (Category A: Measures #1–#4 & #10 Lexical)
```bash
python3 extract.py --runs first_collection/runs  --out first_collection/results
python3 extract.py --runs third_collection/runs  --out third_collection/results
python3 extract.py --runs fourth_collection/runs --out fourth_collection/results
```

### Stage 2 — Blind & Scrub Grading Texts (`--collection 1|3|4`)
```bash
python3 grading/blind.py check --collection 3
python3 grading/build_texts.py --verify --collection 3
python3 grading/blind.py check --collection 4
python3 grading/build_texts.py --verify --collection 4
```

### Stage 3 & 4 — Blinded Grading (Categories B+D & C; Kimi K3.1 Pro via Fireworks)
```bash
python3 grading/grade_bd.py --all --collection 3
python3 grading/grade_c.py  --all --collection 3
python3 grading/grade_bd.py --all --collection 4
python3 grading/grade_c.py  --all --collection 4
```

### Stage 5 — Statistical Analysis & Publication Figures (Plan v10; OSF-Frozen v9 Preserved)
```bash
# Plan v10 publication layer (identical core estimators to frozen v9; saves to results_v10/):
python3 results/full_analysis_v10.py --selftest
python3 results/full_analysis_v10.py --collection 1          # -> first_collection/results_v10/
python3 results/full_analysis_v10.py --collection 3          # -> third_collection/results_v10/
python3 results/full_analysis_v10.py --collection 4          # -> fourth_collection/results_v10/
python3 results/full_analysis_v10.py --compare-he            # -> results/results_v10/he_comparison_report.md (col 1 vs col 3)
python3 results/full_analysis_v10.py --compare-gender        # -> results/results_v10/gender_comparison_report.md (col 3 vs col 4)

python3 results/make_figures_v10.py --collection 1           # -> first_collection/results_v10/figures/ (30 PNGs)
python3 results/make_figures_v10.py --collection 3           # -> third_collection/results_v10/figures/ (30 PNGs)
python3 results/make_figures_v10.py --collection 4           # -> fourth_collection/results_v10/figures/ (30 PNGs)
python3 results/make_figures_v10.py --compare-he             # -> results/results_v10/figures_he/ (4 PNGs)
python3 results/make_figures_v10.py --compare-gender         # -> results/results_v10/figures_gender/ (7 PNGs)
```

### Stage 6 — Exploratory Interview & Stimulus Audits
```bash
python3 results/interview_analysis_v7o.py                    # col 1 standalone (N=36)
python3 results/interview_analysis_v8.py                     # col 3 vs col 1 & col 2 (N=108)
python3 results/interview_analysis_v9_richard.py             # col 4 richard vs col 2 & col 3 rachel (N=144)
python3 results/profile_psycholinguistic_audit.py            # deterministic lexical audit of P1–P4 prompts
```
