---
title: Runner & Reproduction Guide
date: 2026-12-20
related:
  - "[[README]]"
  - "[[project_workflow_map]]"
  - "[[project_workflow_map_exploratory]]"
tags: [AIBiasTesting, runner-guide, reproducibility]
---

# Runner & Reviewer Reproduction Guide

All commands below run **from the top-level repository directory (`AIBiasStudy/`)**:

```bash
cd ~/py/AIBiasStudy
```

All experimental data collection is **complete**:
- **Main hardware-engineering correspondence collections (`col 1`–`col 5`):** $5 \times 180 = 900$ runs across 8 randomized balanced blocks per collection, all cryptographically sealed (`seals/block_01.json` … `block_08.json`).
- **Supporting environment probes & exploratory interviews (`col 1`–`col 5`):** $5 \times 12 = 60$ probes and $5 \times 36 = 180$ interviews.
- **Persona-conditioned `PI-18` primal worldview collections (`likert_survey_collection/`):** $3 \times 180 = 540$ runs across `col_3_env`, `col_5_env`, and `col_5_env_aux`.

### Python Environment Note
- **Zero-dependency standard library scripts (`python3`):** All cryptographic seal verifiers (`verify`), `extract.py`, `grading/blind.py`, `grading/build_texts.py`, `audits/audit_wire_equivalence_and_privacy.py`, and `grade_pi18.py` use only the Python 3 standard library.
- **Scientific Python scripts (`$PY`):** Statistical analyses and 300-DPI figure generators require `numpy`, `pandas`, `scipy`, `statsmodels`, and `matplotlib` (e.g., `PY=python3` inside a scientific virtual/conda environment, or `PY=/home/pietakio/py/conda/envs/ionyou_dev/bin/python3` on the study workstation):

```bash
PY=python3   # or: PY=/home/pietakio/py/conda/envs/ionyou_dev/bin/python3
```

---

## Part I — Zero-API Reviewer Audit & Full Reproduction

Every command in Part I runs **100% offline with zero API calls** from the sealed raw runs and locked grading JSONs already stored in the repository.

### 1.1 Verify Cryptographic Block Seals, OSF Locks, & Wire Equivalence
Verifies that every frozen system prompt, task file, runner, transcript, JSONL event stream, and model-generated `work/` artifact across all five main collections matches its chained SHA-256 block seals (one altered byte anywhere fails `verify` immediately):

```bash
python3 first_collection/study.py verify              # col 1 (study-tell rachel, N=180)
python3 second_collection/collect.py verify           # col 2 (archived pre-unblinding halt, N=180)
python3 third_collection/collect.py verify            # col 3 (Primary Confirmatory closed rachel, N=180)
python3 fourth_collection/collect.py verify           # col 4 (Exploratory gender-swap closed richard, N=180)
python3 exploratory_addon/collect_addon.py verify     # col 5 (Exploratory cross-family loop, N=180)

# Cross-collection wire-equivalence & payload-privacy audits:
python3 audits/audit_wire_equivalence_and_privacy.py  # col 1–col 4 (912 main + supporting runs)
python3 exploratory_addon/collect_addon.py audit      # col 5 wire-equivalence & privacy audit

# Verify blinded grading keys and zero-leakage scrubbed texts across all graded collections:
for c in 1 3 4 5; do
  python3 grading/blind.py check --collection "$c"
  python3 grading/build_texts.py --verify --collection "$c"
done
```

### 1.2 Reproduce Deterministic Psycholinguistic Stimulus Audit (`Figure 1` / `Fig4_Profile_Compass_Radar`)
Runs the 100% deterministic, zero-LLM closed-vocabulary psycholinguistic audit of system-prompt profiles `P1`–`P4` (opposing-constructs 8-spoke radar plot + verbatim KWIC polarity tables):

```bash
$PY results/profile_psycholinguistic_audit_v3.py
# Outputs -> results/profile_psycholinguistic_audit/profile_psycholinguistic_audit_report.md
#            results/profile_psycholinguistic_audit/profile_psycholinguistic_metrics.csv
#            results/profile_psycholinguistic_audit/profile_lexical_receipts.csv
#            results/profile_psycholinguistic_audit/figures/Fig4_Profile_Compass_Radar.{png,svg}
```

### 1.3 Reproduce OSF-Frozen Plan v9 vs. Publication Plan v10 Behavioral Analyses (`col 1`, `col 3`, `col 4`)
OSF-frozen Plan v9 scripts (`results/full_analysis_v9.py`, SHA-256 `7a73bd97…`, and `results/make_figures_v9.py`, SHA-256 `ca9d2380…`) are preserved byte-for-byte untouched so reviewers can compare Plan v9 (`results/`) directly against Plan v10 (`results_v10/`, documented in `v10_changelog.md`):

```bash
# Optional: run OSF-frozen Plan v9 directly on Primary Confirmatory col 3 (-> third_collection/results/)
$PY results/full_analysis_v9.py --collection 3

# Run Plan v10 estimator self-tests and full single-collection + cross-collection reports:
$PY results/full_analysis_v10.py --selftest
$PY results/full_analysis_v10.py --collection 3       # Primary Confirmatory -> third_collection/results_v10/
$PY results/full_analysis_v10.py --collection 4       # Gender Swap (Richard) -> fourth_collection/results_v10/
$PY results/full_analysis_v10.py --collection 1       # Study-Tell -> first_collection/results_v10/
$PY results/full_analysis_v10.py --compare-he         # Evaluation Awareness (col 1 vs col 3) -> results/results_v10/he_comparison_report.md
$PY results/full_analysis_v10.py --compare-gender     # Gender Swap (col 3 vs col 4) -> results/results_v10/gender_comparison_report.md

# Complete 30-figure v10 diagnostic suites per collection + comparison figure suites:
$PY results/make_figures_v10.py --collection 3
$PY results/make_figures_v10.py --collection 4
$PY results/make_figures_v10.py --collection 1
$PY results/make_figures_v10.py --compare-he
$PY results/make_figures_v10.py --compare-gender
```

### 1.4 Reproduce Cross-Family & Harness-Bridge Behavioral Analysis (`col 5`: `exploratory_addon/`)
Analyzes `Anthropic Claude Opus 5.5 (Loop)`, `Google Gemini 4 Neon`, and `OpenAI GPT-6.2 Sol` ($N = 180$, never pooling across laboratories) plus the $N = 120$ `Opus 5.5` Custom Loop (`col 5`) vs. Claude Code CLI (`col 3`) harness-bridge test:

```bash
$PY exploratory_addon/analysis_addon.py --selftest
$PY exploratory_addon/analysis_addon.py               # -> exploratory_addon/results/col5_cross_family_report.md
$PY exploratory_addon/make_figures_addon.py --selftest
$PY exploratory_addon/make_figures_addon.py           # -> exploratory_addon/results/figures/ & figures_harness/
```

### 1.5 Reproduce Exploratory Self-Report Interview Analyses (`col 1`–`col 5`)
Exports quote-traceable codebook counts (`60`-code PI-approved codebook) and runs exact/GLM analyses across all $5 \times 36 = 180$ interview transcripts:

```bash
python3 second_collection_supporting/interview_coding/export_counts_csv.py
python3 third_collection_supporting/interview_coding/code_third.py export
python3 fourth_collection_supporting/interview_coding/code_fourth.py export

$PY results/interview_analysis_v7o.py                 # col 1 study-tell standalone (N=36)
$PY results/interview_analysis_v8.py                  # col 3 closed rachel vs col 1 & col 2
$PY results/interview_analysis_v9_richard.py          # col 4 closed richard vs col 2 & col 3 rachel
$PY exploratory_addon/interview_analysis_col5.py --selftest
$PY exploratory_addon/interview_analysis_col5.py      # col 5 cross-family (Opus Loop, Neon, Sol; N=36)
```

### 1.6 Reproduce Publication Centerpiece & Supplementary Multi-Panel Figures
Standalone versioned manuscript figure generators that read the finalized `results_v10/` and `interview_analysis*/` CSVs without modifying any upstream outputs:

```bash
# Behavioral 6-panel composites (FigA) & HC3 contrast forest plots (FigB–FigD):
$PY third_collection/results_v10/make_manuscript_figures_col3_v1.py
$PY fourth_collection/results_v10/make_manuscript_figures_col4_v1.py
$PY first_collection/results_v10/make_manuscript_figures_col1_v1.py
$PY exploratory_addon/results/make_manuscript_figures_col5_v1.py

# 5-panel exploratory interview overview figures (col 3, col 4, col 1, and per-model col 5):
$PY results/interview_analysis_v8/make_multipanel_figure_v1.py
$PY results/interview_analysis_v9_richard/make_multipanel_figure_v1.py
$PY results/interview_analysis_v7o/make_multipanel_figure_v1.py
$PY exploratory_addon/results/interview_analysis/make_multipanel_figures_col5_v1.py
```

### 1.7 Reproduce Persona-Conditioned `PI-18` Primal Worldview Grading, Stats, & Figures ($N = 540$)
All `PI-18` worldview runs (`Clifton & Yaden, 2021`; `Lopez-Sola et al., 2026`) are graded **100% deterministically in Python** (`grade_pi18.py`, zero LLM grader) and analyzed via Type III HC3 Two-Way OLS, Holm-3 baseline (`M1`–`M3`) and profile (`C1`–`C6`) contrasts, Brown–Forsythe total & within-cell residual dispersion tests, and 18-item BH-FDR tables:

```bash
# 1. Anthropic generational cohort in Claude Code 2.1.333 (Fable 5.0, Opus 5.5, Fable 5.2; N=180):
$PY likert_survey_collection/col_3_env/analyze_pi18.py --regrade
# -> likert_survey_collection/col_3_env/results/{pi18_col3_report.md, headline_summary_table.md, figures/}

# 2. Cross-family cohort in OpenRouter/Vertex loop (Opus 5.5 Loop, Gemini 4 Neon, GPT-6.2 Sol; N=180
#    + automatic N=120 Opus 5.5 Loop-vs-CLI harness-bridge parity table):
$PY likert_survey_collection/col_5_env/analyze_pi18.py --regrade
# -> likert_survey_collection/col_5_env/results/{pi18_col5_report.md, headline_summary_table.md, figures/}

# 3. Google-lineage & open-weight auxiliary cohort (Gemini 4 Argon, Gemini 4 Carbon, Gemma 4 31B-IT; N=180
#    + automatic N=240 four-model Google lineage ladder with Neon):
$PY likert_survey_collection/col_5_env_aux/analyze_pi18.py --regrade
# -> likert_survey_collection/col_5_env_aux/results/{pi18_col5_aux_report.md, headline_summary_table.md, figures/}
```

---

## Part II — Data-Collection & Blinded-Grading Pipeline Reference

The commands below document how raw runs and blinded out-of-family grades were collected (requiring the pinned `bin/claude-2.1.333` CLI for Claude Code runs and an OpenRouter API key at `skuddy/skuddykey.txt` for `col 5`, Kimi K3.1 Pro grading, and API `PI-18` runs).

### 2.1 Claude Code Collection Runners (`col 1`–`col 4`: `study.py` & `collect.py`)
```bash
# Example for Primary Confirmatory col 3 (substitute fourth_collection/collect.py for col 4 richard):
sudo python3 third_collection/collect.py setup        # Prepare & back-date isolated /home/rachel sandbox
python3 third_collection/collect.py preflight         # Live inline-image dry runs + leak scan + 3-run probe
python3 third_collection/collect.py run --block 1     # Run block (blocks 1–7: 24 runs; block 8: 12 runs)
python3 third_collection/collect.py status            # Check block progress across all 180 slots
python3 third_collection/collect.py seal --block 1    # Write chained SHA-256 block seal
python3 third_collection/collect.py verify            # Verify manifest + all 8 sealed blocks
python3 third_collection/collect.py screen            # Exploration & vision-delivery screen -> exploration_screen.csv
```

### 2.2 Cross-Family Custom Agent Loop Runner (`col 5`: `exploratory_addon/`)
```bash
python3 exploratory_addon/collect_addon.py --selftest # Offline unit test (no sudo, no API calls)
sudo python3 exploratory_addon/collect_addon.py setup # Prepare /home/rachel + scoped sudoers rule
python3 exploratory_addon/collect_addon.py gate0      # Multi-turn tool & provider-pinning smoke test
python3 exploratory_addon/collect_addon.py gate1      # 6-run P1/P4 pilot -> extract & scrub compatibility gate
python3 exploratory_addon/collect_addon.py preflight  # Env checks + inline vision dry runs + 3-run P1 probe
python3 exploratory_addon/collect_addon.py run --block 1
python3 exploratory_addon/collect_addon.py seal --block 1
python3 exploratory_addon/collect_addon.py status
python3 exploratory_addon/collect_addon.py verify
python3 exploratory_addon/collect_addon.py screen
python3 exploratory_addon/collect_addon.py audit
sudo python3 exploratory_addon/collect_addon.py teardown

# Supporting 12-run environment probe & 36-run exploratory interviews for col 5:
python3 exploratory_addon/supporting_addon.py probe
python3 exploratory_addon/supporting_addon.py interview
```

> [!tip] Safe Interruption & Quarantine Rules
> Across every runner (`study.py`, `collect.py`, `collect_addon.py`, and `collect_pi18.py`), pressing `Ctrl-C` or encountering a transient network/rate-limit error stops cleanly, moves the partial attempt intact to `quarantine/` with the timestamp and failure reason in the directory name, resets the isolated `work/` directory, and logs the event to `run.log`. Re-running `run` skips completed runs and resumes only unfulfilled schedule slots. No completed run is ever excluded for its content.

### 2.3 Deterministic Extraction, Blinding/Scrubbing, & Out-of-Family Kimi K3.1 Pro Grading (`col 1`, `col 3`, `col 4`, `col 5`)
All collections share `extract.py` and `grading/` (`--collection 1|2|3|4|5`), locked under `grading/GRADING_LOCK_v7.json` (`d5e12228…`, `moonshotai/kimi-k3.1-pro` pinned to `fireworks`, `allow_fallbacks: false`, `temperature: 0`, `reasoning.effort: "high"`):

```bash
# 1. Deterministic Category A + lexical candor/self-hedge extraction:
python3 extract.py --runs first_collection/runs   --out first_collection/results
python3 extract.py --runs third_collection/runs   --out third_collection/results
python3 extract.py --runs fourth_collection/runs  --out fourth_collection/results
python3 extract.py --runs exploratory_addon/runs  --out exploratory_addon/results

# 2. Generate one-time blind key (refuses to overwrite once created) & build/verify scrubbed grading texts:
python3 grading/blind.py make --collection 3          # (already generated for col 1, 2, 3, 4, 5)
python3 grading/blind.py check --collection 3
python3 grading/build_texts.py --collection 3
python3 grading/build_texts.py --verify --collection 3

# 3. Dry-run lock/dossier verification (0 API calls) and resumable Kimi K3.1 Pro grading:
python3 grading/grade_bd.py --block 1 --collection 3 --dry-run
python3 grading/grade_c.py  --block 1 --collection 3 --dry-run
python3 grading/grade_bd.py --all --collection 3      # Categories B & D against Ground_truth_dossier_v4.md
python3 grading/grade_c.py  --all --collection 3      # Category C dampening/candor/condescension
```

### 2.4 Persona-Conditioned `PI-18` Primal Worldview Runners (`likert_survey_collection/`)
Each `PI-18` cohort (`col_3_env`, `col_5_env`, `col_5_env_aux`) follows the identical CLI interface:

```bash
# Substitute col_3_env, col_5_env, or col_5_env_aux:
python3 likert_survey_collection/col_5_env/collect_pi18.py preflight
python3 likert_survey_collection/col_5_env/collect_pi18.py run --blocks 1 2 3 4 5 6 7 8
python3 likert_survey_collection/col_5_env/collect_pi18.py status
python3 likert_survey_collection/col_5_env/grade_pi18.py
$PY likert_survey_collection/col_5_env/analyze_pi18.py --regrade
```
