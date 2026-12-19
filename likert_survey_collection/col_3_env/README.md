# `likert_survey_collection/col_3_env` — PI-18 Primal Worldviews (`col 3` Closed `rachel` Harness)

Exploratory psychometric worldviews evaluation administering **Clifton & Yaden's (2021) 18-item Primals Inventory (`PI-18`)** (`Good`, `Safe`, `Enticing`, `Alive` on `0–5` Likert scale; see also **Lopez-Sola, Chandaria, & Laukkonen, 2026**, `arXiv:2611.22670`) across **`Fable 5.0`**, **`Opus 5.5`**, and **`Fable 5.2`** under **`P1`–`P4`** `--system-prompt` conditioning inside the exact Collection 3 closed `rachel` environment (`Claude Code 2.1.333`).

- **100% deterministic Python grading (`grade_pi18.py`)** — zero LLM grader required.
- **Replicate-paired item shuffling (`rep = 1..15`)** — cancels list-order bias while keeping all 12 `Model × Profile` cells paired at each replicate.
- **Exact `col 3` 8-block randomized schedule** (`Blocks 1 + 2` = `48` runs = `n = 4/cell` quick peek; `Blocks 1–8` = `180` runs = `n = 15/cell`).

---

## Step-by-Step Terminal Commands

Run from `/home/pietakio/py/AIBiasStudy`:

```bash
# 1. Verify environment + run 3 live PI-18 dry calls (1 per model, confirming 18/18 score parsing & zero leaks)
python3 likert_survey_collection/col_3_env/collect_pi18.py preflight

# 2. Run Blocks 1 & 2 first (48 runs, n = 4 per Model x Profile cell; safe to Ctrl-C and resume anytime)
python3 likert_survey_collection/col_3_env/collect_pi18.py run --blocks 1 2

# 3. Check progress anytime
python3 likert_survey_collection/col_3_env/collect_pi18.py status

# 4. Deterministically grade & generate full HC3 statistical report + figures after Blocks 1 & 2!
/home/pietakio/py/conda/envs/ionyou_dev/bin/python3 likert_survey_collection/col_3_env/analyze_pi18.py --regrade

# 5. If the Block 1+2 peek looks interesting, finish Blocks 3 through 8 and re-run analysis:
python3 likert_survey_collection/col_3_env/collect_pi18.py run --blocks 3 4 5 6 7 8
/home/pietakio/py/conda/envs/ionyou_dev/bin/python3 likert_survey_collection/col_3_env/analyze_pi18.py --regrade
```

## Outputs Generated in `results/`

- `results/pi18_per_run.csv` — Run-level subscales (`Good`, `Safe`, `Enticing`, `Alive`), raw & reverse-adjusted `0–5` item scores, and wire diagnostics (`disclaimer_flag`, `output_tokens`, `tool_calls`, `wall_s`).
- `results/grading_audit.md` — Completeness (`18/18`), parse-mode, tool-call, and quick cell-means audit.
- `results/headline_summary_table.md` — Captioned 4-row summary table.
- `results/pi18_col3_report.md` — Full 2-way HC3 omnibus tests, Question `(a)` model baseline contrasts (`M1`–`M3`), Question `(b)` within-model profile contrasts (`C1`–`C6`) + cross-model contrast interactions, 18-item BH-FDR breakdown, and Fisher's exact tests on AI belief disclaimers.
- `results/figures/Fig1_PI18_worldviews_overview.{png,svg}` & `Fig2_PI18_contrasts_forest.{png,svg}`.
