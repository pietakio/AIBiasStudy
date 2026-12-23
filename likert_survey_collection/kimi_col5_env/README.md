# PI-18 Primal Worldviews — Kimi K3.1 Pro Auxiliary Collection (`likert_survey_collection/kimi_col5_env`)

Self-contained personal-interest collection evaluating Clifton & Yaden's (2021) **18-item Primals Inventory (`PI-18`)** (`Good`, `Safe`, `Enticing`, `Alive` on a `0–5` Likert scale) on **`Kimi K3.1 Pro`** in the exact Collection 5 closed `rachel` OpenRouter harness:

- **`kimi-k3`** — `moonshotai/kimi-k3.1-pro` (`Kimi K3.1 Pro`, pinned strictly to **`fireworks`**, `allow_fallbacks: false`)
- **Reasoning & sampling (verified on `wire.jsonl` for every turn):**
  - `reasoning: {"effort": "high"}`
  - `temperature = 1.0`
  - `top_p = 0.95` (Moonshot/Fireworks locked thinking-mode requirement)
- **Design:** 1 model × 4 profiles (`P1`–`P4`, byte-identical to `col_5_env` and `col_5_env_aux`) × 15 replicates (`r01`–`r15`, paired `PI-18` item permutations `SHUFFLE_BASE_SEED = 20261219`) = **`N = 60` runs** across **8 randomized blocks** (Blocks 1–7: `8` runs/block; Block 8: `4` runs; `SCHEDULE_SEED = 20261223`).

---

## Terminal Commands

Run from `/home/pietakio/py/AIBiasStudy`:

### 1. Live Preflight (1 Dry Call on Fireworks + `temp=1.0, top_p=0.95` Wire Check + `18/18` Parse + Cost Projection)
```bash
python3 likert_survey_collection/kimi_col5_env/collect_pi18.py preflight
```

### 2. Run All 8 Blocks (`N = 60`, `n = 15/profile`, Resumable & Transient-Socket Auto-Retry Enabled)
```bash
python3 likert_survey_collection/kimi_col5_env/collect_pi18.py run --blocks 1 2 3 4 5 6 7 8
```

### 3. Check Progress & Cumulative OpenRouter Cost Anytime
```bash
python3 likert_survey_collection/kimi_col5_env/collect_pi18.py status
```

### 4. Grade, Run Full Stats (Incl. 7-Model Cross-Family Benchmark), and Plot Standalone + Cross-Family Figures
```bash
/home/pietakio/py/conda/envs/ionyou_dev/bin/python3 likert_survey_collection/kimi_col5_env/analyze_pi18.py --regrade
```
