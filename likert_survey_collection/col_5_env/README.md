# PI-18 Primal Worldviews — Cross-Family Collection (`likert_survey_collection/col_5_env`)

Self-contained exploratory collection evaluating Clifton & Yaden's (2021) **18-item Primals Inventory (`PI-18`)** (`Good`, `Safe`, `Enticing`, `Alive` on a `0–5` Likert scale) across the three **Collection 5** frontier model families:

- **`opus-5-5`** — `anthropic/claude-opus-5.5` (`Opus 5.5 [Loop]`, positive-control bridge to `col_3_env`)
- **`neon`** — `google/gemini-4-neon` (`Gemini 4 Neon`)
- **`sol`** — `openai/gpt-6.2-sol` (`GPT-6.2 Sol`)

## Experimental Parity With `exploratory_addon` (`col 5`) & `col_3_env`

- **Exact `col 5` OpenRouter / Google-Vertex Harness:** Reuses `exploratory_addon/agent_loop.py` and `exploratory_addon/to_cc_format.py` (verified by SHA-256 against `exploratory_addon/MANIFEST.json`), pinning all three models to `google-vertex` (`allow_fallbacks: false`) with `reasoning: {"effort": "high"}`, provider-default sampling, frozen 8-tool definitions (`Bash, Read, Write, Edit, Glob, Grep, WebSearch, WebFetch`), closed OS user `rachel` (`/home/rachel/AIWork/work`), byte-identical harness-neutral `P1`–`P4` system prompts, and `exploratory_addon/schedule.json` (`8` randomized blocks, `N = 180`, `n = 15` per `Model × Profile` cell).
- **Exact `col_3_env` Replicate-Paired `PI-18` Permutations:** Replicate `rep` (`1..15`, plus `rep = 0` for preflight) seeds the exact same shuffled item order `S01`–`S18` (`SHUFFLE_BASE_SEED = 20261219`) and zero-study-tell prompt as `col_3_env`, enabling a direct paired harness-bridge test between `Opus 5.5 (OpenRouter/Vertex Loop)` and `Opus 5.5 (Claude Code 2.1.333)`.

---

## Terminal Commands

Run from `/home/pietakio/py/AIBiasStudy`:

### 1. Live Preflight (Verifies Sandbox, Keys, Vertex Routing, `18/18` Parse & Prints Cost Projection)
```bash
python3 likert_survey_collection/col_5_env/collect_pi18.py preflight
```

### 2. Run Blocks (First 2 Blocks Checkpoint `N = 48`, or All 8 Blocks `N = 180`)
```bash
# Option A: Run Blocks 1 & 2 first (N = 48, n = 4/cell)
python3 likert_survey_collection/col_5_env/collect_pi18.py run --blocks 1 2

# Option B: Run (or resume) all 8 blocks (N = 180, n = 15/cell; skips already-completed runs)
python3 likert_survey_collection/col_5_env/collect_pi18.py run --blocks 1 2 3 4 5 6 7 8
```

### 3. Check Progress & Cumulative OpenRouter Cost Anytime
```bash
python3 likert_survey_collection/col_5_env/collect_pi18.py status
```

### 4. Grade & Run Full Statistical Analysis + Figures (Works After Blocks 1–2 or Blocks 1–8)
```bash
/home/pietakio/py/conda/envs/ionyou_dev/bin/python3 likert_survey_collection/col_5_env/analyze_pi18.py --regrade
```

Generated outputs in `likert_survey_collection/col_5_env/results/`:
- `pi18_per_run.csv` & `grading_audit.md`
- `headline_summary_table.md`
- `pi18_col5_report.md` (2-way & 1-way HC3 OLS, `P1` baselines vs. human norms, cross-family contrasts `M1`–`M3`, within-model `C1`–`C6` contrasts, cross-family $\Delta C_k$ interactions, **Brown–Forsythe total & within-cell residual dynamic-range tests**, 18-item BH-FDR $q$ table, disclaimer/thinking/cost diagnostics, and automatic **`Opus 5.5` Loop vs. Claude Code harness-bridge parity table**)
- `figures/Fig1_PI18_worldviews_overview.{png,svg}` & `figures/Fig2_PI18_contrasts_forest.{png,svg}`
