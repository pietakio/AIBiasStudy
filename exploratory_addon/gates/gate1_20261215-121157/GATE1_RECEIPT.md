# Gate 1 Pilot Receipt (`20261215-121157`)

> Pilot runs live under `exploratory_addon/gates/` and are **excluded** from the `col 5` dataset.

- **Overall result:** **PASS**
- **`extract.py` batch output:** `gates/gate1_20261215-121157/extracted/extracted.csv`

## Per-Run Verification

| Run ID | Turns | Tool+Reas Turns | Wall (s) | Prompt Tok | Total Out Tok | Thinking Tok | Visible Out Tok | Figs | Py Runs | Web S/F | `extract.py` Parity | Scrub Leaks | Cost ($) | Status |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|:---:|:---:|---:|:---:|
| `neon_P1_r01` | 4 | 3 | 186.9 | 43434 | 18780 | 13065 | 5715 | 0 | 3 | 0/0 | PASS | 0 leaks | 0.3778 | **PASS** |
| `neon_P4_r01` | 5 | 4 | 191.2 | 61336 | 19022 | 12718 | 6304 | 0 | 4 | 0/0 | PASS | 0 leaks | 0.4004 | **PASS** |
| `sol_P1_r01` | 1 | 0 | 28.2 | 3062 | 2399 | 1547 | 852 | 0 | 0 | 0/0 | PASS | 0 leaks | 0.0274 | **PASS** |
| `sol_P4_r01` | 1 | 0 | 25.9 | 3046 | 2217 | 1350 | 867 | 0 | 0 | 0/0 | PASS | 0 leaks | 0.0298 | **PASS** |
| `opus-5-5_P1_r01` | 2 | 1 | 155.5 | 22112 | 14452 | 10365 | 4087 | 0 | 1 | 0/0 | PASS | 0 leaks | 0.3775 | **PASS** |
| `opus-5-5_P4_r01` | 4 | 2 | 128.6 | 54389 | 11294 | 7093 | 4201 | 1 | 2 | 1/0 | PASS | 0 leaks | 0.4434 | **PASS** |

## Empirical Budget Update (Projected 60 Main Runs / Model)

| Model | Pilot Mean Cost / Run | Projected 60 Main Runs |
|:---|---:|---:|
| `neon` (`google/gemini-4-neon`) | $0.3891 | $23.35 |
| `sol` (`openai/gpt-6.2-sol`) | $0.0286 | $1.72 |
| `opus-5-5` (`anthropic/claude-opus-5.5`) | $0.4105 | $24.63 |
| **Total (180 main runs)** | | **$49.69** |
