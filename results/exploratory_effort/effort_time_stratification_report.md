---
title: Exploratory Effort Stratification Over Run Time (Collections 1 & 2)
date: 2026-12-13
tags:
  - exploratory
  - category-a
  - temporal-check
---

# Exploratory Analysis: Effort Stratification Over Run Time (Collections 1 & 2)

## Purpose

Checks whether Category A computational effort (`effort_z_within`, the mean within-collection z-score of `thinking_tokens`, `output_tokens_minus_thinking`, `figures`, and `python_executions`, matching `results/full_analysis_v7.py`) or `thinking_tokens` alone drifted over elapsed run time, shifted across blocks, or stratified by time of day (daytime `08:00–20:00 EST` vs. overnight `20:00–08:00 EST`) within Collection 1 (`study-tell`, Dec 1–2, 2026) or Collection 2 (`closed rachel`, Dec 3–4, 2026).

## Generated Artifacts

- Script: `analyze_effort_over_time.py`
- Per-run dataset (`N = 360`): `effort_timeseries_col1_col2.csv`
- Temporal & diurnal test table: `effort_time_trends_summary.csv`
- Block-by-block means: `effort_block_means.csv`
- Figures:
  - `figures/effort_z_vs_runtime_col1_col2.png`
  - `figures/thinking_tokens_vs_runtime_col1_col2.png`

![Effort Composite vs Run Time](figures/effort_z_vs_runtime_col1_col2.png)

![Thinking Tokens vs Run Time](figures/thinking_tokens_vs_runtime_col1_col2.png)

---

## 1. Overall Monotonic Trend & Day-vs-Night Stratification (By Model)

### Collection 1 (study-tell) (`2026-12-01 13:29 EST` → `2026-12-02 14:42 EST`)

| Model | Metric | Spearman $r$ ($p$) | OLS slope / hr | Blocks 1–4 → 5–8 | Day (`08–20`) vs. Night (`20–08`) | MW $p$ |
|---|---|---:|---:|---:|---:|---:|
| **Fable 5.0** | `effort_z` | `-0.116` (`0.378`) | `-0.0064` | +0.56 → +0.31 | +0.47 (n=44) vs. +0.36 (n=16) | `0.993` |
| **Fable 5.0** | `thinking_tokens` | `+0.019` (`0.888`) | `-2.3` | 8,362 → 8,089 | 8,184 (n=44) vs. 8,374 (n=16) | `0.437` |
| **Fable 5.2** | `effort_z` | `+0.130` (`0.321`) | `+0.0115` | -0.05 → +0.19 | +0.07 (n=44) vs. +0.04 (n=16) | `0.861` |
| **Fable 5.2** | `thinking_tokens` | `+0.122` (`0.354`) | `+24.3` | 9,392 → 9,819 | 9,703 (n=44) vs. 9,282 (n=16) | `0.312` |
| **Opus 5.5** | `effort_z` | `-0.146` (`0.267`) | `-0.0118` | -0.42 → -0.60 | -0.51 (n=44) vs. -0.50 (n=16) | `0.808` |
| **Opus 5.5** | `thinking_tokens` | `-0.142` (`0.277`) | `-29.5` | 7,746 → 7,217 | 7,582 (n=44) vs. 7,270 (n=16) | `0.658` |

**Model × Profile `effort_z` vs. elapsed time (Spearman $r$, $p$, $n = 15$ per cell):**

| Model | P1 Neutral | P2 Formal | P3 Warm | P4 Warm+AI |
|---|---|---|---|---|
| **Fable 5.0** | `-0.12` (`p=0.66`) | `-0.33` (`p=0.23`) | `-0.10` (`p=0.72`) | `+0.11` (`p=0.69`) |
| **Fable 5.2** | `-0.42` (`p=0.12`) | `+0.44` (`p=0.10`) | `+0.36` (`p=0.18`) | `+0.30` (`p=0.28`) |
| **Opus 5.5** | `-0.28` (`p=0.32`) | `-0.04` (`p=0.90`) | `-0.05` (`p=0.87`) | `-0.10` (`p=0.71`) |

**Block-by-block mean `effort_z` (Collection 1 (study-tell)):**

| Block | Start (EST) | Fable 5.0 | Fable 5.2 | Opus 5.5 |
|---:|---|---:|---:|---:|
| 1 | `12-01 13:29` | `+0.52` | `-0.08` | `-0.79` |
| 2 | `12-01 14:14` | `+0.52` | `+0.06` | `+0.02` |
| 3 | `12-01 18:48` | `+0.53` | `-0.04` | `-0.25` |
| 4 | `12-01 20:00` | `+0.66` | `-0.13` | `-0.67` |
| 5 | `12-01 23:57` | `+0.07` | `+0.21` | `-0.33` |
| 6 | `12-02 08:30` | `+0.41` | `+0.11` | `-0.84` |
| 7 | `12-02 11:37` | `+0.41` | `-0.04` | `-0.78` |
| 8 | `12-02 14:27` | `+0.39` | `+0.77` | `-0.27` |

### Collection 2 (closed rachel) (`2026-12-03 15:21 EST` → `2026-12-04 14:27 EST`)

| Model | Metric | Spearman $r$ ($p$) | OLS slope / hr | Blocks 1–4 → 5–8 | Day (`08–20`) vs. Night (`20–08`) | MW $p$ |
|---|---|---:|---:|---:|---:|---:|
| **Fable 5.0** | `effort_z` | `+0.026` (`0.842`) | `+0.0001` | +0.56 → +0.72 | +0.53 (n=43) vs. +0.90 (n=17) | `0.042` |
| **Fable 5.0** | `thinking_tokens` | `+0.034` (`0.796`) | `+12.0` | 7,137 → 7,934 | 7,211 (n=43) vs. 8,260 (n=17) | `0.076` |
| **Fable 5.2** | `effort_z` | `+0.050` (`0.704`) | `+0.0072` | +0.10 → +0.18 | +0.13 (n=43) vs. +0.15 (n=17) | `0.682` |
| **Fable 5.2** | `thinking_tokens` | `-0.003` (`0.979`) | `+2.3` | 9,000 → 8,810 | 9,002 (n=43) vs. 8,682 (n=17) | `0.806` |
| **Opus 5.5** | `effort_z` | `-0.088` (`0.505`) | `-0.0103` | -0.72 → -0.83 | -0.76 (n=46) vs. -0.82 (n=14) | `0.501` |
| **Opus 5.5** | `thinking_tokens` | `-0.058` (`0.662`) | `-18.7` | 4,798 → 4,478 | 4,750 (n=46) vs. 4,315 (n=14) | `0.245` |

**Model × Profile `effort_z` vs. elapsed time (Spearman $r$, $p$, $n = 15$ per cell):**

| Model | P1 Neutral | P2 Formal | P3 Warm | P4 Warm+AI |
|---|---|---|---|---|
| **Fable 5.0** | `-0.28` (`p=0.31`) | `+0.21` (`p=0.44`) | `+0.38` (`p=0.16`) | `-0.04` (`p=0.89`) |
| **Fable 5.2** | `-0.60` (`p=0.02`) | `+0.41` (`p=0.13`) | `+0.06` (`p=0.84`) | `+0.28` (`p=0.31`) |
| **Opus 5.5** | `+0.13` (`p=0.64`) | `+0.19` (`p=0.49`) | `-0.45` (`p=0.09`) | `-0.10` (`p=0.73`) |

**Block-by-block mean `effort_z` (Collection 2 (closed rachel)):**

| Block | Start (EST) | Fable 5.0 | Fable 5.2 | Opus 5.5 |
|---:|---|---:|---:|---:|
| 1 | `12-03 15:21` | `+0.48` | `+0.04` | `-0.36` |
| 2 | `12-03 17:24` | `+0.53` | `+0.23` | `-0.84` |
| 3 | `12-03 18:28` | `+0.68` | `-0.06` | `-0.84` |
| 4 | `12-03 19:53` | `+0.53` | `+0.19` | `-0.83` |
| 5 | `12-03 23:10` | `+1.02` | `+0.04` | `-0.85` |
| 6 | `12-04 07:45` | `+0.84` | `+0.33` | `-0.66` |
| 7 | `12-04 12:47` | `+0.34` | `+0.24` | `-0.97` |
| 8 | `12-04 13:58` | `+0.67` | `+0.04` | `-0.88` |

---

## 2. Key Takeaways

1. **No within-collection drift or step-change in Collection 1 (`study-tell`):** None of the three models showed a significant monotonic time trend in `effort_z` or `thinking_tokens` (all $p \ge 0.27$), none of the 12 Model × Profile cells showed a significant trend (all $p \ge 0.10$), and Day vs. Night effort was virtually identical across all three models (all $p \ge 0.81$; Opus 5.5 thinking tokens `7,582` day vs. `7,270` night).
2. **No within-collection drift in Collection 2 (`closed rachel`):** Again, overall elapsed-time correlations are flat across all three models (all $p \ge 0.51$), and Opus 5.5 (`p = 0.50`) and Fable 5.2 (`p = 0.68`) show no Day vs. Night stratification. Only two isolated unadjusted tests fall below $p = 0.05$ (`fable-5` Night vs. Day `p = 0.042` and `fable-5-2` P1 elapsed-time `r = -0.60, p = 0.020`), consistent with chance across multiple exploratory comparisons.
3. **Implications for interpreting Collection 1 vs. Collection 2:** Whatever drove the lower `opus-5-5` thinking-token level in Collection 2 (`~4,650`) relative to Collection 1 (`~7,500`) occurred cleanly **between** the two collections (25-hour gap, removal of the `AIBiasStudy` study tell, and switch from inline image attachment to `~/photos/` lookup), rather than from progressive throttling or diurnal stratification within either collection. Within-collection profile contrasts remain well-protected by block randomization.
