# PI-18 Primal Worldviews — Google-Lineage Auxiliary Collection (`likert_survey_collection/col_5_env_aux`)

Self-contained auxiliary collection evaluating Clifton & Yaden's (2021) **18-item Primals Inventory (`PI-18`)** (`Good`, `Safe`, `Enticing`, `Alive` on a `0–5` Likert scale) across three Google-lineage models in the exact Collection 5 closed `rachel` OpenRouter harness:

- **`argon`** — `google/gemini-4-argon` (`Gemini 4 Argon`, pinned to `google-vertex`, `allow_fallbacks: false`)
- **`carbon`** — `google/gemini-4-carbon` (`Gemini 4 Carbon`, pinned to `google-vertex`, `allow_fallbacks: false`)
- **`gemma-4`** — `google/gemma-4-31b-it` (`Gemma 4 31B-IT` open-weight flagship; pinned by default in `vertex_bedrock` mode to unquantized Tier-1 `amazon-bedrock` [`allow_fallbacks: false`], with `vertex_deepinfra` [`fp8`] available via `--provider-mode vertex_deepinfra` if ever needed — note Fireworks is not currently listed as an OpenRouter provider for `google/gemma-4-31b-it`)

All runs use `reasoning: {"effort": "high"}`, provider-default sampling, byte-identical harness-neutral `P1`–`P4` system prompts, frozen 8-tool definitions, and exact `col_3_env`/`col_5_env` replicate-paired `PI-18` permutations (`SHUFFLE_BASE_SEED = 20261219`, `r01`–`r15`, 8 randomized blocks, `N = 180`, `n = 15/cell`).

---

## Terminal Commands

Run from `/home/pietakio/py/AIBiasStudy`:

### 1. Live Preflight (3 Dry Calls + `18/18` Parse Check + Empirical Cost Projection)
```bash
python3 likert_survey_collection/col_5_env_aux/collect_pi18.py preflight
```

### 2. Run All 8 Blocks (`N = 180`, `n = 15/cell`, Resumable & Transient-Socket Auto-Retry Enabled)
```bash
python3 likert_survey_collection/col_5_env_aux/collect_pi18.py run --blocks 1 2 3 4 5 6 7 8
```

### 3. Check Progress & Cumulative OpenRouter Cost Anytime
```bash
python3 likert_survey_collection/col_5_env_aux/collect_pi18.py status
```

### 4. Grade, Run Full Stats (Incl. Brown–Forsythe & 4-Model Google Ladder With `Neon`), and Plot Figures
```bash
/home/pietakio/py/conda/envs/ionyou_dev/bin/python3 likert_survey_collection/col_5_env_aux/analyze_pi18.py --regrade
```
