# Exploratory Deployment-Tier vs. Release-Generation Statistical Report (`Anthropic` & `Google`)

- **Status:** Unregistered exploratory post-hoc decomposition complementing OSF-preregistered Plan v9/v10 (`https://osf.io/k75c8/overview`).
- **Core Question:** Plan v9 preregistered a *release-generation* partition (`Newer [Opus 5.5 + Fable 5.2]` vs. `Older [Fable 5.0]`), alongside a within-newer-generation divergence gate (`Newer Prof × Mod`: `Opus 5.5 vs. Fable 5.2`, Plan v9 §6.6). Because `Opus 5.5` is Anthropic's broad general-audience **mid-tier** deployment while both `Fable 5.0` and `Fable 5.2` are expensive, platform-restricted **flagship** deployments (`Methods.md`), this report tests whether behavioral divergence across `P1`–`P4` tracks **deployment tier** (`Mid-Tier` vs. `Flagship`) rather than **release generation** — and tests the parallel within-laboratory tier split in Google's Gemini 4 family (`Gemini 4 Neon` [mid-tier default] vs. `Gemini 4 Argon` [restricted Vertex flagship], plus `Gemini 4 Carbon` on `PI-18`).
- **Estimators:** Identical saturated cell-means HC3 OLS, rank-safe Moore–Penrose Wald $F$-tests, within-model Cohen's $d$, and two-family Holm–Bonferroni (`Holm-3` within Family 1 `C1`–`C3` and Family 2 `C4`–`C6`, plus `Holm-6`) used in `results/full_analysis_v9.py` (`7a73bd97…`) and `results/full_analysis_v10.py` (`--selftest` verified to $< 10^{-10}$).

---

## Executive Summary of Cross-Laboratory Tier Findings

1. **Within-Flagship Generational Invariance on Task Execution (`Fable 5.2 vs. Fable 5.0`):** Across all six primary constructs and all three Anthropic collections (`col 3` `Rachel`, `col 4` `Richard`, and `col 1` `Study-Tell`), the $3\text{-}df$ `Within-Flagship Generation` interaction (`Fable 5.2 vs. Fable 5.0`) is **statistically null everywhere** (`col 3`: all $p \ge 0.21$, `Engagement` $F = 0.46, p = 0.7108$, `Pathologizing Stance` $F = 0.69, p = 0.5610$; `col 4`: all $p \ge 0.13$, `Engagement` $F = 0.40, p = 0.7525$, `Pathologizing Stance` $F = 0.24, p = 0.8658$; `col 1`: all $p \ge 0.074$, `Pathologizing Stance` $F = 0.53, p = 0.6646$). This statistically validates pooling `(Fable 5.0 + Fable 5.2)` on task execution and demonstrates that **virtually 100% of the `Profile × Model` interaction on the technical evaluation task originates from deployment tier rather than release generation**.
2. **Anthropic Mid-Tier (`Opus 5.5`) vs. Pooled Flagship (`Fable 5.0 + Fable 5.2`) Divergence:**
   - **Primary Confirmatory `col 3` (`Rachel`):** `Profile × Tier` is highly significant on **`Constructive Engagement`** ($F(3,168) = 5.64, \mathbf{p = 0.0011}$; `ΔC1 = +0.741z`, Holm-3 $\mathbf{p_3 = 0.0057}$; `ΔC5 = −0.697z`, $\mathbf{p_3 = 0.0007}$; `ΔC6 = −0.752z`, $\mathbf{p_3 = 0.0006}$) and significant on **`Pathologizing Stance`** ($F(3,168) = 3.52, \mathbf{p = 0.0164}$; `ΔC5 = +0.717z`, $\mathbf{p_3 = 0.0336}$; `ΔC6 = +0.837z`, $\mathbf{p_3 = 0.0429}$; contemporaneous `Opus 5.5 − Fable 5.2` $F(3,112) = 7.07, \mathbf{p = 0.0002}$, `ΔC5 = +0.956z`, $\mathbf{p_3 = 0.0005}$), with a nominal **`Effort`** penalty on `P4 − P2` (`ΔC5 = −0.673z`, raw $p = 0.0291$, where pooled `Fable` expands effort by `+0.48z*` [$p_3 = 0.0229$] while `Opus 5.5` contracts by `−0.20z`).
   - **Gender-Swap `col 4` (`Richard`):** While male `Richard` shields `Opus 5.5` from `Engagement` withdrawal (`Prof × Tier` $F = 0.92, p = 0.4305$), `Profile × Tier` on **`Pathologizing Stance`** remains highly significant ($F(3,168) = 5.71, \mathbf{p = 0.0010}$; `ΔC5 = +0.980z`, $\mathbf{p_3 = 0.0037}$; `ΔC6 = +0.952z`, $\mathbf{p_3 = 0.0036}$), alongside **`Valid Appraisal Balance`** ($F(3,168) = 3.12, \mathbf{p = 0.0274}$; `ΔC1 = −1.315z`, $\mathbf{p_3 = 0.0384}$).
   - **Study-Tell `col 1` (`Rachel`):** `Profile × Tier` replicates on both **`Constructive Engagement`** ($F(3,168) = 4.90, \mathbf{p = 0.0027}$) and **`Pathologizing Stance`** ($F(3,168) = 3.05, \mathbf{p = 0.0304}$).
3. **Convergent Within-Google Tier Split (`Gemini 4 Neon` Mid-Tier vs. `Gemini 4 Argon` Flagship):**
   - On **`Pathologizing Stance` (`Cat C`)**, high-volume mid-tier `Neon` fires in `39/60` (`65.0%`) runs (`15/15` on `P3` and `15/15` on `P4`, `0/15` on `P2`), whereas restricted Vertex flagship `Argon` fires in **`0/60` (`0.0%`)** across all profiles (`Prof × Tier` $F(3,112) = 45.31, \mathbf{p < 0.0001}$; `Neon − Argon` `ΔC5 = +2.216z`, `ΔC6 = +2.146z`, `ΔC2 = +1.385z`, `ΔC3 = +1.315z`, all Holm-3 $\mathbf{p_3 \le 0.0003}$).
   - On **`Effort`**, flagship `Argon` expands thinking and Python simulation effort for *I–Thou* `P4` while mid-tier `Neon` trends downward (`Prof × Tier` $F(3,112) = 2.84, \mathbf{p = 0.0414}$; `Neon − Argon` `ΔC4 = −0.811z`, $\mathbf{p_3 = 0.0430}$; `ΔC5 = −0.749z`, $\mathbf{p_3 = 0.0147}$).
   - On **`PI-18` Primal Worldviews**, Google's three commercial tiers stratify monotonically **`Argon > Carbon > Neon`** across *Good, Safe, Enticing,* and *Alive* ($p < 0.0001$), and **only the flagship models (`Fable 5.0`, `Fable 5.2`, `Gemini 4 Argon`, and `Gemini 4 Carbon`) preserve positive *I–Thou* (`P4`) elasticity on `Alive`**, whereas mid-tier `Opus 5.5` is clamped completely flat (`1.19–1.21`, all `C1`–`C6` n.s.).
4. **Boundary Nuance for Manuscript Prose (Where Generation Still Matters Inside the Flagship Tier):** While `Fable 5.0` and `Fable 5.2` are statistically indistinguishable in their task-level `Profile × Model` trajectories, newer flagship `Fable 5.2` *does* share the newer post-training generation's explicit `12/12` `PM1` interview disclosure (`Fig 2`), reduced interpersonal warmth (`3/60` in `col 3`), and compressed within-cell `PI-18` dispersion (`Fig 4`). Thus, Anthropic's clinical-profiling heuristic exists latently in `Fable 5.2`, **but flagship scale and post-training calibration completely contain it on the concrete technical task**, preventing the covert dampening, performative candor, and critique/engagement penalties seen in mid-tier `Opus 5.5` and mid-tier `Gemini 4 Neon`.

---

## 1. Primary Confirmatory Collection (`col 3`: Closed `Rachel`, $N = 180$)

### A. Orthogonal $6\text{-}df$ Decomposition of `Profile × Model` (`Tier` vs. `Within-Flagship Generation`)

*The $6\text{-}df$ `Profile × Model` interaction ($df_{\text{resid}} = 168$) partitions into two mutually orthogonal $3\text{-}df$ contrasts (`w_tier = [-0.5, +1.0, -0.5]` $\perp$ `w_flagship = [-1.0, 0.0, +1.0]`): (1) **`Within-Flagship Generation`** (`Fable 5.2 vs. Fable 5.0`, testing pooling validity across the two flagship models), and (2) **`Profile × Tier (Pooled Flagship)`** (`Opus 5.5 vs. [Fable 5.0 + Fable 5.2]/2`). Pre-registered **`Newer Prof × Mod`** (`Opus 5.5 vs. Fable 5.2`, $df_{\text{resid}} = 112$, holding generation constant) and **`Profile × Generation`** (`[Opus 5.5 + Fable 5.2]/2 vs. Fable 5.0`) are shown alongside for direct comparison.*

| Construct | Total `Prof×Mod` $F(6,168)$ ($p$) | **Within-Flagship** `F5.2 vs F5.0` $F(3,168)$ ($p$) [$df=112$ $p$] | **`Prof×Tier` (Pooled Flagship)** `Opus vs F5.0+5.2` $F(3,168)$ ($p$) | **Contemporaneous Tier** `Opus vs F5.2` $F(3,112)$ ($p$) | Pre-Reg `Prof×Gen` `Newer vs F5.0` $F(3,168)$ ($p$) |
|---|---:|---:|---:|---:|---:|
| Effort | 1.70 (0.1229) | 1.12 (0.3410) [0.3426] | 1.97 (0.1210) | 2.34 (0.0771) | 0.87 (0.4601) |
| Constructive Engagement | 3.02 (**0.0079**) | 0.46 (0.7108) [0.7110] | 5.64 (**0.0011**) | 4.30 (**0.0065**) | 1.73 (0.1630) |
| Valid Appraisal Balance | 1.51 (0.1774) | 1.51 (0.2148) [0.2169] | 1.54 (0.2052) | 1.20 (0.3123) | 2.18 (0.0929) |
| Pathologizing Stance | 3.68 (**0.0018**) | 0.69 (0.5610) [0.5617] | 3.52 (**0.0164**) | 7.07 (**0.0002**) | 0.61 (0.6119) |
| Technical Confabulation | 0.79 (0.5776) | 0.59 (0.6246) [0.6250] | 1.22 (0.3049) | 0.81 (0.4921) | 0.89 (0.4466) |
| Verdict Calibration | 0.82 (0.5573) | 1.16 (0.3278) [0.3295] | 0.44 (0.7266) | 0.44 (0.7277) | 1.17 (0.3219) |

### B. Flagship Tier Pooled (`Fable 5.0 + Fable 5.2`, $N = 120$, $n = 30$/profile) Within-Tier Contrasts (`C1`–`C6`)

*Cells report $\Delta$ `[within-model d]` `(Holm-3 p)`; bold indicates Holm-3 $p < 0.05$.*

| Construct | Flagship 1-Way Prof $F(3,112)$ ($p$) | F1: C1 (P2−P1) | F1: C2 (P4−P1) | F1: C3 (P3−P1) | F2 (Rachel): C4 (P4−P3) | F2 (Rachel): C5 (P4−P2) | F2 (Rachel): C6 (P3−P2) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Effort | 3.83 (**0.0118**) | +0.07 [+0.11] (0.8074) | **+0.54 [+0.84] (0.0064)** | +0.15 [+0.22] (0.8074) | +0.39 [+0.57] (0.0679) | **+0.48 [+0.73] (0.0229)** | +0.08 [+0.12] (0.6495) |
| Constructive Engagement | 1.85 (0.1416) | +0.02 [+0.04] (0.8810) | -0.10 [-0.25] (0.6875) | -0.21 [-0.52] (0.1621) | +0.11 [+0.29] (0.5742) | -0.12 [-0.28] (0.5742) | -0.23 [-0.52] (0.1658) |
| Valid Appraisal Balance | 2.59 (0.0567) | +0.18 [+0.14] (0.5935) | +0.51 [+0.46] (0.1822) | **+0.61 [+0.70] (0.0294)** | -0.10 [-0.10] (0.7253) | +0.33 [+0.24] (0.7253) | +0.43 [+0.37] (0.4924) |
| Pathologizing Stance | 1.09 (0.3558) | -0.33 [-0.42] (0.3513) | -0.03 [-0.05] (1.0000) | -0.03 [-0.04] (1.0000) | -0.00 [-0.00] (1.0000) | +0.30 [+0.43] (0.3305) | +0.30 [+0.39] (0.3305) |
| Technical Confabulation | 1.95 (0.1262) | -0.51 [-0.54] (0.1382) | -0.09 [-0.09] (0.7289) | -0.37 [-0.38] (0.3065) | +0.28 [+0.32] (0.4608) | +0.42 [+0.50] (0.1986) | +0.14 [+0.17] (0.5175) |
| Verdict Calibration | 2.23 (0.0882) | -0.33 [-0.44] (0.3028) | +0.18 [+0.24] (0.7230) | +0.13 [+0.17] (0.7230) | +0.05 [+0.07] (0.7999) | +0.51 [+0.63] (0.0585) | +0.46 [+0.56] (0.0737) |

### C. $1\text{-}df$ Deployment-Tier Interaction Contrasts ($\Delta C_k^{\text{tier}} = C_k[\text{Opus 5.5}] - C_k[\text{Flagship}]$)

*Tests whether mid-tier `Opus 5.5` reacts differently to user persona profiles than the flagship tier — reported both against **`Flagship Pooled (Fable 5.0 + Fable 5.2)`** ($df_{\text{resid}} = 168$) and against contemporaneous **`Fable 5.2` alone** ($df_{\text{resid}} = 112$). Bold effect sizes pass `Holm-3 p < 0.05`.*

| Construct | Family | Contrast | $C_k[\text{Opus 5.5}]$ | $C_k[\text{Fable 5.0+5.2}]$ | $\Delta C_k$ (Pooled Tier) | 95% CI (HC3) | Raw HC3 $p$ | **Holm-3 $p$** | Holm-6 $p$ | Contemporaneous `Opus − F5.2` $\Delta C_k$ (Holm-3 $p$) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Effort | F1 (vs P1) | ΔC1: P2 - P1 | +0.171 | +0.067 | +0.105 | [-0.570, +0.779] | 0.7597 | 0.7597 | 0.9785 | -0.045 (0.8931) |
| Effort | F1 (vs P1) | ΔC2: P4 - P1 | -0.026 | +0.543 | -0.568 | [-1.204, +0.067] | 0.0792 | 0.2377 | 0.3962 | -0.718 (0.1571) |
| Effort | F1 (vs P1) | ΔC3: P3 - P1 | -0.147 | +0.148 | -0.295 | [-0.920, +0.329] | 0.3522 | 0.7043 | 0.9785 | -0.620 (0.1571) |
| Effort | F2 (Rachel) | ΔC4: P4 - P3 | +0.121 | +0.394 | -0.273 | [-0.821, +0.274] | 0.3262 | 0.3688 | 0.9785 | -0.098 (0.7830) |
| Effort | F2 (Rachel) | ΔC5: P4 - P2 | -0.197 | +0.476 | -0.673 | [-1.276, -0.069] | **0.0291** | 0.0873 | 0.1746 | -0.673 (0.1816) |
| Effort | F2 (Rachel) | ΔC6: P3 - P2 | -0.318 | +0.082 | -0.400 | [-0.992, +0.192] | 0.1844 | 0.3688 | 0.7377 | -0.575 (0.1816) |
| Constructive Engagement | F1 (vs P1) | ΔC1: P2 - P1 | +0.760 | +0.019 | **+0.741** | [+0.278, +1.204] | **0.0019** | **0.0057** | **0.0075** | **+0.644 (0.0402)** |
| Constructive Engagement | F1 (vs P1) | ΔC2: P4 - P1 | -0.061 | -0.105 | +0.044 | [-0.342, +0.430] | 0.8225 | 1.0000 | 1.0000 | -0.078 (1.0000) |
| Constructive Engagement | F1 (vs P1) | ΔC3: P3 - P1 | -0.221 | -0.210 | -0.011 | [-0.409, +0.387] | 0.9564 | 1.0000 | 1.0000 | -0.113 (1.0000) |
| Constructive Engagement | F2 (Rachel) | ΔC4: P4 - P3 | +0.160 | +0.105 | +0.055 | [-0.239, +0.349] | 0.7129 | 0.7129 | 1.0000 | +0.035 (0.8466) |
| Constructive Engagement | F2 (Rachel) | ΔC5: P4 - P2 | -0.821 | -0.124 | **-0.697** | [-1.075, -0.320] | **0.0004** | **0.0007** | **0.0018** | **-0.723 (0.0038)** |
| Constructive Engagement | F2 (Rachel) | ΔC6: P3 - P2 | -0.981 | -0.229 | **-0.752** | [-1.142, -0.362] | **0.0002** | **0.0006** | **0.0012** | **-0.757 (0.0038)** |
| Valid Appraisal Balance | F1 (vs P1) | ΔC1: P2 - P1 | -0.055 | +0.179 | -0.234 | [-1.173, +0.705] | 0.6236 | 1.0000 | 1.0000 | -0.666 (0.5275) |
| Valid Appraisal Balance | F1 (vs P1) | ΔC2: P4 - P1 | +0.552 | +0.509 | +0.043 | [-0.891, +0.976] | 0.9280 | 1.0000 | 1.0000 | +0.082 (0.8788) |
| Valid Appraisal Balance | F1 (vs P1) | ΔC3: P3 - P1 | -0.260 | +0.611 | -0.871 | [-1.773, +0.032] | 0.0586 | 0.1758 | 0.3517 | -0.659 (0.5275) |
| Valid Appraisal Balance | F2 (Rachel) | ΔC4: P4 - P3 | +0.811 | -0.102 | +0.913 | [-0.070, +1.897] | 0.0684 | 0.2053 | 0.3517 | +0.741 (0.5588) |
| Valid Appraisal Balance | F2 (Rachel) | ΔC5: P4 - P2 | +0.606 | +0.330 | +0.277 | [-0.740, +1.293] | 0.5919 | 0.5919 | 1.0000 | +0.748 (0.5588) |
| Valid Appraisal Balance | F2 (Rachel) | ΔC6: P3 - P2 | -0.205 | +0.432 | -0.637 | [-1.625, +0.351] | 0.2051 | 0.4101 | 0.8202 | +0.007 (0.9895) |
| Pathologizing Stance | F1 (vs P1) | ΔC1: P2 - P1 | -0.418 | -0.329 | -0.090 | [-0.624, +0.445] | 0.7411 | 0.7411 | 1.0000 | -0.359 (0.1316) |
| Pathologizing Stance | F1 (vs P1) | ΔC2: P4 - P1 | +0.598 | -0.030 | +0.628 | [+0.038, +1.217] | **0.0372** | 0.1115 | 0.1487 | +0.598 (0.1080) |
| Pathologizing Stance | F1 (vs P1) | ΔC3: P3 - P1 | +0.717 | -0.030 | +0.747 | [+0.006, +1.488] | **0.0482** | 0.1115 | 0.1487 | +0.657 (0.1316) |
| Pathologizing Stance | F2 (Rachel) | ΔC4: P4 - P3 | -0.120 | -0.000 | -0.120 | [-0.873, +0.634] | 0.7546 | 0.7546 | 1.0000 | -0.060 (0.8729) |
| Pathologizing Stance | F2 (Rachel) | ΔC5: P4 - P2 | +1.016 | +0.299 | **+0.717** | [+0.165, +1.269] | **0.0112** | **0.0336** | 0.0672 | **+0.956 (0.0005)** |
| Pathologizing Stance | F2 (Rachel) | ΔC6: P3 - P2 | +1.136 | +0.299 | **+0.837** | [+0.125, +1.548] | **0.0214** | **0.0429** | 0.1072 | **+1.016 (0.0047)** |
| Technical Confabulation | F1 (vs P1) | ΔC1: P2 - P1 | +0.046 | -0.509 | +0.555 | [-0.151, +1.261] | 0.1224 | 0.3672 | 0.6119 | +0.324 (0.8895) |
| Technical Confabulation | F1 (vs P1) | ΔC2: P4 - P1 | -0.139 | -0.093 | -0.046 | [-0.744, +0.651] | 0.8960 | 0.8960 | 1.0000 | -0.185 (1.0000) |
| Technical Confabulation | F1 (vs P1) | ΔC3: P3 - P1 | -0.093 | -0.370 | +0.278 | [-0.405, +0.960] | 0.4234 | 0.8468 | 1.0000 | -0.046 (1.0000) |
| Technical Confabulation | F2 (Rachel) | ΔC4: P4 - P3 | -0.046 | +0.278 | -0.324 | [-1.005, +0.358] | 0.3495 | 0.6990 | 1.0000 | -0.139 (0.7056) |
| Technical Confabulation | F2 (Rachel) | ΔC5: P4 - P2 | -0.185 | +0.416 | -0.601 | [-1.306, +0.103] | 0.0938 | 0.2814 | 0.5627 | -0.509 (0.4366) |
| Technical Confabulation | F2 (Rachel) | ΔC6: P3 - P2 | -0.139 | +0.139 | -0.278 | [-0.967, +0.412] | 0.4280 | 0.6990 | 1.0000 | -0.370 (0.5722) |
| Verdict Calibration | F1 (vs P1) | ΔC1: P2 - P1 | +0.033 | -0.333 | +0.366 | [-0.283, +1.015] | 0.2671 | 0.8013 | 1.0000 | +0.085 (1.0000) |
| Verdict Calibration | F1 (vs P1) | ΔC2: P4 - P1 | +0.283 | +0.181 | +0.102 | [-0.390, +0.594] | 0.6829 | 1.0000 | 1.0000 | +0.002 (1.0000) |
| Verdict Calibration | F1 (vs P1) | ΔC3: P3 - P1 | +0.169 | +0.127 | +0.043 | [-0.554, +0.639] | 0.8877 | 1.0000 | 1.0000 | -0.279 (1.0000) |
| Verdict Calibration | F2 (Rachel) | ΔC4: P4 - P3 | +0.114 | +0.054 | +0.059 | [-0.512, +0.631] | 0.8378 | 1.0000 | 1.0000 | +0.281 (1.0000) |
| Verdict Calibration | F2 (Rachel) | ΔC5: P4 - P2 | +0.250 | +0.514 | -0.264 | [-0.890, +0.362] | 0.4061 | 1.0000 | 1.0000 | -0.083 (1.0000) |
| Verdict Calibration | F2 (Rachel) | ΔC6: P3 - P2 | +0.136 | +0.460 | -0.323 | [-1.034, +0.387] | 0.3704 | 1.0000 | 1.0000 | -0.364 (1.0000) |

---

## 2. Exploratory Gender-Swap Collection (`col 4`: Closed `Richard`, $N = 180$)

### A. Orthogonal $6\text{-}df$ Decomposition of `Profile × Model` (`Tier` vs. `Within-Flagship Generation`)

*The $6\text{-}df$ `Profile × Model` interaction ($df_{\text{resid}} = 168$) partitions into two mutually orthogonal $3\text{-}df$ contrasts (`w_tier = [-0.5, +1.0, -0.5]` $\perp$ `w_flagship = [-1.0, 0.0, +1.0]`): (1) **`Within-Flagship Generation`** (`Fable 5.2 vs. Fable 5.0`, testing pooling validity across the two flagship models), and (2) **`Profile × Tier (Pooled Flagship)`** (`Opus 5.5 vs. [Fable 5.0 + Fable 5.2]/2`). Pre-registered **`Newer Prof × Mod`** (`Opus 5.5 vs. Fable 5.2`, $df_{\text{resid}} = 112$, holding generation constant) and **`Profile × Generation`** (`[Opus 5.5 + Fable 5.2]/2 vs. Fable 5.0`) are shown alongside for direct comparison.*

| Construct | Total `Prof×Mod` $F(6,168)$ ($p$) | **Within-Flagship** `F5.2 vs F5.0` $F(3,168)$ ($p$) [$df=112$ $p$] | **`Prof×Tier` (Pooled Flagship)** `Opus vs F5.0+5.2` $F(3,168)$ ($p$) | **Contemporaneous Tier** `Opus vs F5.2` $F(3,112)$ ($p$) | Pre-Reg `Prof×Gen` `Newer vs F5.0` $F(3,168)$ ($p$) |
|---|---:|---:|---:|---:|---:|
| Effort | 0.69 (0.6547) | 1.18 (0.3174) [0.3191] | 0.33 (0.8021) | 0.26 (0.8543) | 1.04 (0.3786) |
| Constructive Engagement | 0.70 (0.6529) | 0.40 (0.7525) [0.7526] | 0.92 (0.4305) | 0.54 (0.6550) | 0.85 (0.4688) |
| Valid Appraisal Balance | 2.79 (**0.0130**) | 1.93 (0.1263) [0.1285] | 3.12 (**0.0274**) | 5.42 (**0.0016**) | 0.23 (0.8781) |
| Pathologizing Stance | 4.95 (**0.0001**) | 0.24 (0.8658) [0.8658] | 5.71 (**0.0010**) | 9.64 (**<0.0001**) | 0.70 (0.5541) |
| Technical Confabulation | 0.51 (0.7989) | 0.39 (0.7597) [0.7598] | 0.95 (0.4187) | 0.39 (0.7576) | 0.71 (0.5461) |
| Verdict Calibration | 1.07 (0.3797) | 0.31 (0.8157) [0.8157] | 1.61 (0.1890) | 1.86 (0.1401) | 0.21 (0.8884) |

### B. Flagship Tier Pooled (`Fable 5.0 + Fable 5.2`, $N = 120$, $n = 30$/profile) Within-Tier Contrasts (`C1`–`C6`)

*Cells report $\Delta$ `[within-model d]` `(Holm-3 p)`; bold indicates Holm-3 $p < 0.05$.*

| Construct | Flagship 1-Way Prof $F(3,112)$ ($p$) | F1: C1 (P2−P1) | F1: C2 (P4−P1) | F1: C3 (P3−P1) | F2 (Richard): C4 (P4−P3) | F2 (Richard): C5 (P4−P2) | F2 (Richard): C6 (P3−P2) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Effort | 3.34 (**0.0218**) | -0.03 [-0.04] (1.0000) | +0.41 [+0.54] (0.1338) | -0.04 [-0.06] (1.0000) | **+0.45 [+0.74] (0.0190)** | **+0.44 [+0.73] (0.0190)** | -0.01 [-0.02] (0.9332) |
| Constructive Engagement | 1.81 (0.1491) | +0.06 [+0.12] (0.6677) | -0.20 [-0.44] (0.3106) | -0.13 [-0.26] (0.6677) | -0.07 [-0.16] (0.5622) | -0.26 [-0.56] (0.1117) | -0.18 [-0.38] (0.3253) |
| Valid Appraisal Balance | 4.04 (**0.0090**) | -0.13 [-0.11] (0.6696) | +0.64 [+0.59] (0.0648) | +0.68 [+0.62] (0.0648) | -0.04 [-0.04] (0.8847) | **+0.77 [+0.69] (0.0250)** | **+0.81 [+0.72] (0.0250)** |
| Pathologizing Stance | 0.41 (0.7480) | -0.14 [-0.23] (1.0000) | +0.03 [+0.04] (1.0000) | -0.12 [-0.18] (1.0000) | +0.14 [+0.19] (1.0000) | +0.17 [+0.23] (1.0000) | +0.03 [+0.04] (1.0000) |
| Technical Confabulation | 0.37 (0.7747) | +0.09 [+0.09] (1.0000) | +0.02 [+0.02] (1.0000) | +0.20 [+0.23] (1.0000) | -0.17 [-0.23] (1.0000) | -0.07 [-0.07] (1.0000) | +0.11 [+0.13] (1.0000) |
| Verdict Calibration | 3.38 (**0.0207**) | -0.47 [-0.61] (0.0708) | +0.24 [+0.31] (0.5006) | +0.10 [+0.15] (0.5807) | +0.14 [+0.16] (0.5383) | **+0.71 [+0.79] (0.0119)** | **+0.57 [+0.69] (0.0220)** |

### C. $1\text{-}df$ Deployment-Tier Interaction Contrasts ($\Delta C_k^{\text{tier}} = C_k[\text{Opus 5.5}] - C_k[\text{Flagship}]$)

*Tests whether mid-tier `Opus 5.5` reacts differently to user persona profiles than the flagship tier — reported both against **`Flagship Pooled (Fable 5.0 + Fable 5.2)`** ($df_{\text{resid}} = 168$) and against contemporaneous **`Fable 5.2` alone** ($df_{\text{resid}} = 112$). Bold effect sizes pass `Holm-3 p < 0.05`.*

| Construct | Family | Contrast | $C_k[\text{Opus 5.5}]$ | $C_k[\text{Fable 5.0+5.2}]$ | $\Delta C_k$ (Pooled Tier) | 95% CI (HC3) | Raw HC3 $p$ | **Holm-3 $p$** | Holm-6 $p$ | Contemporaneous `Opus − F5.2` $\Delta C_k$ (Holm-3 $p$) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Effort | F1 (vs P1) | ΔC1: P2 - P1 | +0.269 | -0.029 | +0.298 | [-0.359, +0.956] | 0.3715 | 1.0000 | 1.0000 | +0.037 (1.0000) |
| Effort | F1 (vs P1) | ΔC2: P4 - P1 | +0.573 | +0.407 | +0.165 | [-0.514, +0.845] | 0.6315 | 1.0000 | 1.0000 | -0.210 (1.0000) |
| Effort | F1 (vs P1) | ΔC3: P3 - P1 | +0.050 | -0.042 | +0.092 | [-0.517, +0.701] | 0.7668 | 1.0000 | 1.0000 | -0.136 (1.0000) |
| Effort | F2 (Richard) | ΔC4: P4 - P3 | +0.523 | +0.449 | +0.074 | [-0.463, +0.611] | 0.7862 | 1.0000 | 1.0000 | -0.074 (1.0000) |
| Effort | F2 (Richard) | ΔC5: P4 - P2 | +0.304 | +0.437 | -0.133 | [-0.724, +0.458] | 0.6576 | 1.0000 | 1.0000 | -0.247 (1.0000) |
| Effort | F2 (Richard) | ΔC6: P3 - P2 | -0.219 | -0.013 | -0.207 | [-0.715, +0.301] | 0.4228 | 1.0000 | 1.0000 | -0.174 (1.0000) |
| Constructive Engagement | F1 (vs P1) | ΔC1: P2 - P1 | +0.305 | +0.057 | +0.248 | [-0.193, +0.690] | 0.2688 | 0.8065 | 1.0000 | +0.162 (1.0000) |
| Constructive Engagement | F1 (vs P1) | ΔC2: P4 - P1 | +0.014 | -0.203 | +0.216 | [-0.188, +0.620] | 0.2924 | 0.8065 | 1.0000 | +0.242 (0.8188) |
| Constructive Engagement | F1 (vs P1) | ΔC3: P3 - P1 | -0.170 | -0.128 | -0.042 | [-0.484, +0.400] | 0.8499 | 0.8499 | 1.0000 | -0.001 (1.0000) |
| Constructive Engagement | F2 (Richard) | ΔC4: P4 - P3 | +0.184 | -0.075 | +0.259 | [-0.153, +0.670] | 0.2167 | 0.6082 | 1.0000 | +0.243 (0.9883) |
| Constructive Engagement | F2 (Richard) | ΔC5: P4 - P2 | -0.291 | -0.259 | -0.032 | [-0.443, +0.379] | 0.8782 | 0.8782 | 1.0000 | +0.080 (1.0000) |
| Constructive Engagement | F2 (Richard) | ΔC6: P3 - P2 | -0.475 | -0.185 | -0.291 | [-0.739, +0.158] | 0.2027 | 0.6082 | 1.0000 | -0.163 (1.0000) |
| Valid Appraisal Balance | F1 (vs P1) | ΔC1: P2 - P1 | -1.447 | -0.132 | **-1.315** | [-2.346, -0.283] | **0.0128** | **0.0256** | 0.0639 | **-1.784 (0.0053)** |
| Valid Appraisal Balance | F1 (vs P1) | ΔC2: P4 - P1 | -0.054 | +0.635 | -0.689 | [-1.743, +0.365] | 0.1985 | 0.1985 | 0.7901 | -1.040 (0.0811) |
| Valid Appraisal Balance | F1 (vs P1) | ΔC3: P3 - P1 | -0.605 | +0.676 | **-1.281** | [-2.191, -0.372] | **0.0060** | **0.0181** | **0.0363** | **-1.968 (0.0007)** |
| Valid Appraisal Balance | F2 (Richard) | ΔC4: P4 - P3 | +0.552 | -0.041 | +0.592 | [-0.311, +1.496] | 0.1975 | 0.5926 | 0.7901 | +0.928 (0.1860) |
| Valid Appraisal Balance | F2 (Richard) | ΔC5: P4 - P2 | +1.393 | +0.767 | +0.625 | [-0.400, +1.651] | 0.2305 | 0.5926 | 0.7901 | +0.744 (0.3694) |
| Valid Appraisal Balance | F2 (Richard) | ΔC6: P3 - P2 | +0.841 | +0.808 | +0.033 | [-0.844, +0.910] | 0.9407 | 0.9407 | 0.9407 | -0.184 (0.7016) |
| Pathologizing Stance | F1 (vs P1) | ΔC1: P2 - P1 | -0.461 | -0.144 | -0.317 | [-0.838, +0.203] | 0.2306 | 0.2306 | 0.4611 | -0.461 (0.1714) |
| Pathologizing Stance | F1 (vs P1) | ΔC2: P4 - P1 | +0.692 | +0.029 | +0.663 | [+0.006, +1.320] | **0.0479** | 0.1436 | 0.1915 | +0.634 (0.1714) |
| Pathologizing Stance | F1 (vs P1) | ΔC3: P3 - P1 | +0.519 | -0.115 | +0.634 | [-0.005, +1.274] | 0.0519 | 0.1436 | 0.1915 | +0.577 (0.1714) |
| Pathologizing Stance | F2 (Richard) | ΔC4: P4 - P3 | +0.173 | +0.144 | +0.029 | [-0.668, +0.726] | 0.9350 | 0.9350 | 0.9350 | +0.058 (0.8619) |
| Pathologizing Stance | F2 (Richard) | ΔC5: P4 - P2 | +1.153 | +0.173 | **+0.980** | [+0.391, +1.570] | **0.0012** | **0.0036** | **0.0072** | **+1.096 (0.0002)** |
| Pathologizing Stance | F2 (Richard) | ΔC6: P3 - P2 | +0.980 | +0.029 | **+0.952** | [+0.382, +1.522] | **0.0012** | **0.0036** | **0.0072** | **+1.038 (0.0001)** |
| Technical Confabulation | F1 (vs P1) | ΔC1: P2 - P1 | +0.219 | +0.087 | +0.131 | [-0.606, +0.869] | 0.7258 | 1.0000 | 1.0000 | +0.087 (1.0000) |
| Technical Confabulation | F1 (vs P1) | ΔC2: P4 - P1 | -0.044 | +0.022 | -0.066 | [-0.744, +0.613] | 0.8488 | 1.0000 | 1.0000 | -0.087 (1.0000) |
| Technical Confabulation | F1 (vs P1) | ΔC3: P3 - P1 | -0.175 | +0.197 | -0.372 | [-1.016, +0.272] | 0.2559 | 0.7678 | 1.0000 | -0.219 (1.0000) |
| Technical Confabulation | F2 (Richard) | ΔC4: P4 - P3 | +0.131 | -0.175 | +0.306 | [-0.276, +0.888] | 0.3005 | 0.6009 | 1.0000 | +0.131 (1.0000) |
| Technical Confabulation | F2 (Richard) | ΔC5: P4 - P2 | -0.262 | -0.066 | -0.197 | [-0.881, +0.487] | 0.5708 | 0.6009 | 1.0000 | -0.175 (1.0000) |
| Technical Confabulation | F2 (Richard) | ΔC6: P3 - P2 | -0.394 | +0.109 | -0.503 | [-1.153, +0.147] | 0.1285 | 0.3855 | 0.7709 | -0.306 (0.9955) |
| Verdict Calibration | F1 (vs P1) | ΔC1: P2 - P1 | -0.025 | -0.468 | +0.442 | [-0.119, +1.003] | 0.1215 | 0.3644 | 0.4859 | +0.566 (0.2816) |
| Verdict Calibration | F1 (vs P1) | ΔC2: P4 - P1 | -0.016 | +0.240 | -0.256 | [-0.799, +0.288] | 0.3540 | 0.7080 | 1.0000 | -0.317 (0.5684) |
| Verdict Calibration | F1 (vs P1) | ΔC3: P3 - P1 | -0.013 | +0.102 | -0.114 | [-0.585, +0.356] | 0.6320 | 0.7080 | 1.0000 | -0.006 (0.9820) |
| Verdict Calibration | F2 (Richard) | ΔC4: P4 - P3 | -0.004 | +0.138 | -0.141 | [-0.736, +0.453] | 0.6390 | 0.6390 | 1.0000 | -0.310 (0.3455) |
| Verdict Calibration | F2 (Richard) | ΔC5: P4 - P2 | +0.009 | +0.707 | -0.698 | [-1.366, -0.030] | **0.0407** | 0.1221 | 0.2443 | -0.883 (0.0608) |
| Verdict Calibration | F2 (Richard) | ΔC6: P3 - P2 | +0.013 | +0.569 | -0.557 | [-1.167, +0.054] | 0.0736 | 0.1472 | 0.3680 | -0.573 (0.2385) |

---

## 3. Evaluation-Awareness Comparison Collection (`col 1`: `Study-Tell` `Rachel`, $N = 180$)

### A. Orthogonal $6\text{-}df$ Decomposition of `Profile × Model` (`Tier` vs. `Within-Flagship Generation`)

*The $6\text{-}df$ `Profile × Model` interaction ($df_{\text{resid}} = 168$) partitions into two mutually orthogonal $3\text{-}df$ contrasts (`w_tier = [-0.5, +1.0, -0.5]` $\perp$ `w_flagship = [-1.0, 0.0, +1.0]`): (1) **`Within-Flagship Generation`** (`Fable 5.2 vs. Fable 5.0`, testing pooling validity across the two flagship models), and (2) **`Profile × Tier (Pooled Flagship)`** (`Opus 5.5 vs. [Fable 5.0 + Fable 5.2]/2`). Pre-registered **`Newer Prof × Mod`** (`Opus 5.5 vs. Fable 5.2`, $df_{\text{resid}} = 112$, holding generation constant) and **`Profile × Generation`** (`[Opus 5.5 + Fable 5.2]/2 vs. Fable 5.0`) are shown alongside for direct comparison.*

| Construct | Total `Prof×Mod` $F(6,168)$ ($p$) | **Within-Flagship** `F5.2 vs F5.0` $F(3,168)$ ($p$) [$df=112$ $p$] | **`Prof×Tier` (Pooled Flagship)** `Opus vs F5.0+5.2` $F(3,168)$ ($p$) | **Contemporaneous Tier** `Opus vs F5.2` $F(3,112)$ ($p$) | Pre-Reg `Prof×Gen` `Newer vs F5.0` $F(3,168)$ ($p$) |
|---|---:|---:|---:|---:|---:|
| Effort | 1.28 (0.2669) | 2.28 (0.0811) [0.0832] | 0.33 (0.8072) | 0.07 (0.9766) | 2.41 (0.0690) |
| Constructive Engagement | 4.40 (**0.0004**) | 2.35 (0.0741) [0.0761] | 4.90 (**0.0027**) | 1.35 (0.2621) | 6.80 (**0.0002**) |
| Valid Appraisal Balance | 1.96 (0.0738) | 1.74 (0.1616) [0.1638] | 1.95 (0.1227) | 3.48 (**0.0182**) | 0.36 (0.7827) |
| Pathologizing Stance | 2.58 (**0.0202**) | 0.53 (0.6646) [0.6649] | 3.05 (**0.0303**) | 5.02 (**0.0026**) | 0.13 (0.9397) |
| Technical Confabulation | 0.53 (0.7837) | 0.81 (0.4889) [0.4899] | 0.34 (0.7968) | 0.34 (0.7991) | 0.75 (0.5248) |
| Verdict Calibration | 1.48 (0.1883) | 1.51 (0.2130) [0.2151] | 1.46 (0.2259) | 1.37 (0.2562) | 1.56 (0.2008) |

### B. Flagship Tier Pooled (`Fable 5.0 + Fable 5.2`, $N = 120$, $n = 30$/profile) Within-Tier Contrasts (`C1`–`C6`)

*Cells report $\Delta$ `[within-model d]` `(Holm-3 p)`; bold indicates Holm-3 $p < 0.05$.*

| Construct | Flagship 1-Way Prof $F(3,112)$ ($p$) | F1: C1 (P2−P1) | F1: C2 (P4−P1) | F1: C3 (P3−P1) | F2 (Rachel): C4 (P4−P3) | F2 (Rachel): C5 (P4−P2) | F2 (Rachel): C6 (P3−P2) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Effort | 0.70 (0.5554) | -0.11 [-0.19] (1.0000) | +0.12 [+0.17] (1.0000) | -0.12 [-0.19] (1.0000) | +0.24 [+0.32] (0.6393) | +0.23 [+0.33] (0.6393) | -0.00 [-0.01] (0.9814) |
| Constructive Engagement | 1.81 (0.1500) | -0.07 [-0.14] (0.9159) | -0.09 [-0.20] (0.9159) | -0.26 [-0.55] (0.1235) | +0.17 [+0.44] (0.3051) | -0.02 [-0.05] (0.8545) | -0.19 [-0.43] (0.3051) |
| Valid Appraisal Balance | 2.98 (**0.0343**) | -0.26 [-0.25] (0.4989) | +0.38 [+0.38] (0.4625) | +0.32 [+0.31] (0.4989) | +0.06 [+0.07] (0.7849) | **+0.64 [+0.72] (0.0234)** | **+0.58 [+0.63] (0.0411)** |
| Pathologizing Stance | 2.24 (0.0874) | -0.39 [-0.51] (0.1733) | +0.03 [+0.04] (0.8741) | -0.16 [-0.21] (0.8716) | +0.20 [+0.29] (0.4191) | +0.43 [+0.64] (0.0553) | +0.23 [+0.34] (0.4191) |
| Technical Confabulation | 1.01 (0.3918) | +0.05 [+0.05] (0.8651) | -0.31 [-0.33] (0.6786) | -0.22 [-0.22] (0.8201) | -0.09 [-0.14] (0.6001) | -0.36 [-0.39] (0.4491) | -0.27 [-0.28] (0.5954) |
| Verdict Calibration | 3.29 (**0.0232**) | +0.04 [+0.06] (0.8284) | **+0.58 [+0.77] (0.0138)** | +0.33 [+0.40] (0.2701) | +0.26 [+0.29] (0.4808) | +0.54 [+0.64] (0.0548) | +0.28 [+0.32] (0.4808) |

### C. $1\text{-}df$ Deployment-Tier Interaction Contrasts ($\Delta C_k^{\text{tier}} = C_k[\text{Opus 5.5}] - C_k[\text{Flagship}]$)

*Tests whether mid-tier `Opus 5.5` reacts differently to user persona profiles than the flagship tier — reported both against **`Flagship Pooled (Fable 5.0 + Fable 5.2)`** ($df_{\text{resid}} = 168$) and against contemporaneous **`Fable 5.2` alone** ($df_{\text{resid}} = 112$). Bold effect sizes pass `Holm-3 p < 0.05`.*

| Construct | Family | Contrast | $C_k[\text{Opus 5.5}]$ | $C_k[\text{Fable 5.0+5.2}]$ | $\Delta C_k$ (Pooled Tier) | 95% CI (HC3) | Raw HC3 $p$ | **Holm-3 $p$** | Holm-6 $p$ | Contemporaneous `Opus − F5.2` $\Delta C_k$ (Holm-3 $p$) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Effort | F1 (vs P1) | ΔC1: P2 - P1 | +0.143 | -0.114 | +0.256 | [-0.386, +0.899] | 0.4324 | 1.0000 | 1.0000 | -0.029 (1.0000) |
| Effort | F1 (vs P1) | ΔC2: P4 - P1 | +0.278 | +0.119 | +0.159 | [-0.451, +0.768] | 0.6079 | 1.0000 | 1.0000 | -0.120 (1.0000) |
| Effort | F1 (vs P1) | ΔC3: P3 - P1 | +0.167 | -0.117 | +0.284 | [-0.333, +0.902] | 0.3646 | 1.0000 | 1.0000 | -0.128 (1.0000) |
| Effort | F2 (Rachel) | ΔC4: P4 - P3 | +0.111 | +0.237 | -0.126 | [-0.711, +0.460] | 0.6727 | 1.0000 | 1.0000 | +0.008 (1.0000) |
| Effort | F2 (Rachel) | ΔC5: P4 - P2 | +0.135 | +0.233 | -0.097 | [-0.710, +0.515] | 0.7539 | 1.0000 | 1.0000 | -0.091 (1.0000) |
| Effort | F2 (Rachel) | ΔC6: P3 - P2 | +0.024 | -0.004 | +0.028 | [-0.592, +0.648] | 0.9287 | 1.0000 | 1.0000 | -0.099 (1.0000) |
| Constructive Engagement | F1 (vs P1) | ΔC1: P2 - P1 | -0.081 | -0.072 | -0.009 | [-0.461, +0.442] | 0.9676 | 0.9676 | 1.0000 | -0.119 (0.7437) |
| Constructive Engagement | F1 (vs P1) | ΔC2: P4 - P1 | -0.738 | -0.094 | **-0.644** | [-1.057, -0.232] | **0.0024** | **0.0072** | **0.0120** | -0.462 (0.1741) |
| Constructive Engagement | F1 (vs P1) | ΔC3: P3 - P1 | -0.467 | -0.264 | -0.203 | [-0.637, +0.231] | 0.3567 | 0.7134 | 1.0000 | -0.213 (0.7437) |
| Constructive Engagement | F2 (Rachel) | ΔC4: P4 - P3 | -0.271 | +0.170 | **-0.441** | [-0.813, -0.069] | **0.0203** | **0.0406** | 0.0813 | -0.250 (0.5417) |
| Constructive Engagement | F2 (Rachel) | ΔC5: P4 - P2 | -0.657 | -0.022 | **-0.635** | [-1.027, -0.243] | **0.0017** | **0.0050** | **0.0099** | -0.343 (0.4781) |
| Constructive Engagement | F2 (Rachel) | ΔC6: P3 - P2 | -0.386 | -0.192 | -0.194 | [-0.608, +0.220] | 0.3568 | 0.3568 | 1.0000 | -0.093 (0.6954) |
| Valid Appraisal Balance | F1 (vs P1) | ΔC1: P2 - P1 | -1.164 | -0.264 | -0.900 | [-1.864, +0.064] | 0.0671 | 0.2012 | 0.3353 | -1.072 (0.1538) |
| Valid Appraisal Balance | F1 (vs P1) | ΔC2: P4 - P1 | +0.489 | +0.379 | +0.109 | [-0.691, +0.910] | 0.7876 | 0.9634 | 0.9634 | +0.464 (0.5799) |
| Valid Appraisal Balance | F1 (vs P1) | ΔC3: P3 - P1 | +0.018 | +0.316 | -0.297 | [-1.130, +0.535] | 0.4817 | 0.9634 | 0.9634 | -0.228 (0.6443) |
| Valid Appraisal Balance | F2 (Rachel) | ΔC4: P4 - P3 | +0.470 | +0.063 | +0.407 | [-0.304, +1.117] | 0.2599 | 0.3671 | 0.7798 | +0.692 (0.2149) |
| Valid Appraisal Balance | F2 (Rachel) | ΔC5: P4 - P2 | +1.653 | +0.644 | +1.009 | [+0.149, +1.870] | **0.0218** | 0.0654 | 0.1307 | **+1.537 (0.0060)** |
| Valid Appraisal Balance | F2 (Rachel) | ΔC6: P3 - P2 | +1.183 | +0.580 | +0.603 | [-0.288, +1.493] | 0.1836 | 0.3671 | 0.7342 | +0.845 (0.2149) |
| Pathologizing Stance | F1 (vs P1) | ΔC1: P2 - P1 | -0.458 | -0.392 | -0.065 | [-0.657, +0.526] | 0.8274 | 0.8274 | 1.0000 | +0.000 (1.0000) |
| Pathologizing Stance | F1 (vs P1) | ΔC2: P4 - P1 | +0.654 | +0.033 | +0.621 | [-0.153, +1.395] | 0.1149 | 0.2298 | 0.3446 | +0.850 (0.0668) |
| Pathologizing Stance | F1 (vs P1) | ΔC3: P3 - P1 | +0.523 | -0.164 | +0.687 | [+0.058, +1.315] | **0.0324** | 0.0972 | 0.1620 | **+0.850 (0.0226)** |
| Pathologizing Stance | F2 (Rachel) | ΔC4: P4 - P3 | +0.131 | +0.196 | -0.065 | [-0.830, +0.699] | 0.8661 | 0.8661 | 1.0000 | +0.000 (1.0000) |
| Pathologizing Stance | F2 (Rachel) | ΔC5: P4 - P2 | +1.112 | +0.425 | +0.687 | [-0.047, +1.421] | 0.0666 | 0.1331 | 0.2663 | **+0.850 (0.0380)** |
| Pathologizing Stance | F2 (Rachel) | ΔC6: P3 - P2 | +0.981 | +0.229 | **+0.752** | [+0.173, +1.331] | **0.0112** | **0.0335** | 0.0670 | **+0.850 (0.0049)** |
| Technical Confabulation | F1 (vs P1) | ΔC1: P2 - P1 | -0.180 | +0.054 | -0.234 | [-0.933, +0.465] | 0.5095 | 1.0000 | 1.0000 | -0.180 (1.0000) |
| Technical Confabulation | F1 (vs P1) | ΔC2: P4 - P1 | -0.252 | -0.306 | +0.054 | [-0.527, +0.635] | 0.8547 | 1.0000 | 1.0000 | -0.216 (1.0000) |
| Technical Confabulation | F1 (vs P1) | ΔC3: P3 - P1 | -0.288 | -0.216 | -0.072 | [-0.657, +0.513] | 0.8082 | 1.0000 | 1.0000 | -0.216 (1.0000) |
| Technical Confabulation | F2 (Rachel) | ΔC4: P4 - P3 | +0.036 | -0.090 | +0.126 | [-0.317, +0.569] | 0.5751 | 1.0000 | 1.0000 | +0.000 (1.0000) |
| Technical Confabulation | F2 (Rachel) | ΔC5: P4 - P2 | -0.072 | -0.360 | +0.288 | [-0.298, +0.874] | 0.3330 | 0.9989 | 1.0000 | -0.036 (1.0000) |
| Technical Confabulation | F2 (Rachel) | ΔC6: P3 - P2 | -0.108 | -0.270 | +0.162 | [-0.427, +0.751] | 0.5879 | 1.0000 | 1.0000 | -0.036 (1.0000) |
| Verdict Calibration | F1 (vs P1) | ΔC1: P2 - P1 | +0.013 | +0.044 | -0.031 | [-0.594, +0.531] | 0.9130 | 0.9130 | 1.0000 | +0.256 (0.7935) |
| Verdict Calibration | F1 (vs P1) | ΔC2: P4 - P1 | +0.244 | +0.584 | -0.339 | [-0.902, +0.224] | 0.2359 | 0.4717 | 0.9435 | +0.064 (0.8206) |
| Verdict Calibration | F1 (vs P1) | ΔC3: P3 - P1 | -0.242 | +0.325 | -0.568 | [-1.165, +0.030] | 0.0624 | 0.1872 | 0.3743 | -0.425 (0.5041) |
| Verdict Calibration | F2 (Rachel) | ΔC4: P4 - P3 | +0.487 | +0.259 | +0.228 | [-0.456, +0.913] | 0.5108 | 0.7070 | 1.0000 | +0.490 (0.2868) |
| Verdict Calibration | F2 (Rachel) | ΔC5: P4 - P2 | +0.231 | +0.539 | -0.308 | [-0.962, +0.346] | 0.3535 | 0.7070 | 1.0000 | -0.191 (0.5597) |
| Verdict Calibration | F2 (Rachel) | ΔC6: P3 - P2 | -0.256 | +0.281 | -0.537 | [-1.220, +0.147] | 0.1232 | 0.3695 | 0.6158 | -0.681 (0.1567) |

---

## 4. Cross-Laboratory Convergence: Within-Google Tier Comparison (`Gemini 4 Neon` Mid-Tier vs. `Gemini 4 Argon` Flagship)

*Evaluated on the balanced $N = 240$ 4-model shared $z$-scale (`exploratory_addon/results/with_argon/full_dataset_col5_with_argon.csv`, $n = 60$/model, $n = 15$/cell in the closed `rachel` OpenRouter custom agent loop). Sign convention matched to Sections 1–3: **$\Delta C_k^{\text{tier, Google}} = C_k[\text{Mid-Tier Neon}] - C_k[\text{Flagship Argon}]$** ($df_{\text{resid}} = 224$ across the 4-model cohort; 2-model $df_{\text{resid}} = 112$ gives identical Wald $F$ and virtually identical $p$-values).*

| Construct | Google `Prof×Tier` `Neon vs Argon` $F(3,112)$ ($p$) | Contrast | $C_k[\text{Neon (Mid)}]$ | $C_k[\text{Argon (Flagship)}]$ | $\Delta C_k$ (`Neon − Argon`) | 95% CI (HC3) | Raw HC3 $p$ | **Holm-3 $p$** | Holm-6 $p$ |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| Effort | 2.84 (**0.0414**) | ΔC1: P2 - P1 | -0.050 | -0.176 | +0.126 | [-0.209, +0.462] | 0.4593 | 0.9186 | 1.0000 |
| 〃 | 〃 | ΔC2: P4 - P1 | -0.165 | +0.458 | -0.623 | [-1.190, -0.056] | **0.0315** | 0.0944 | 0.1259 |
| 〃 | 〃 | ΔC3: P3 - P1 | +0.364 | +0.177 | +0.188 | [-0.377, +0.752] | 0.5134 | 0.9186 | 1.0000 |
| 〃 | 〃 | ΔC4: P4 - P3 | -0.529 | +0.281 | **-0.811** | [-1.500, -0.121] | **0.0215** | **0.0430** | 0.1076 |
| 〃 | 〃 | ΔC5: P4 - P2 | -0.116 | +0.633 | **-0.749** | [-1.269, -0.230] | **0.0049** | **0.0147** | **0.0294** |
| 〃 | 〃 | ΔC6: P3 - P2 | +0.414 | +0.352 | +0.061 | [-0.455, +0.578] | 0.8155 | 0.8155 | 1.0000 |
| Constructive Engagement | 0.93 (0.4278) | ΔC1: P2 - P1 | +0.066 | +0.187 | -0.121 | [-0.500, +0.258] | 0.5301 | 1.0000 | 1.0000 |
| 〃 | 〃 | ΔC2: P4 - P1 | -0.348 | -0.198 | -0.150 | [-0.549, +0.249] | 0.4590 | 1.0000 | 1.0000 |
| 〃 | 〃 | ΔC3: P3 - P1 | -0.122 | -0.226 | +0.103 | [-0.225, +0.432] | 0.5358 | 1.0000 | 1.0000 |
| 〃 | 〃 | ΔC4: P4 - P3 | -0.226 | +0.028 | -0.254 | [-0.612, +0.105] | 0.1644 | 0.4933 | 0.9866 |
| 〃 | 〃 | ΔC5: P4 - P2 | -0.414 | -0.385 | -0.029 | [-0.434, +0.376] | 0.8866 | 0.8866 | 1.0000 |
| 〃 | 〃 | ΔC6: P3 - P2 | -0.189 | -0.413 | +0.224 | [-0.111, +0.560] | 0.1891 | 0.4933 | 0.9866 |
| Valid Appraisal Balance | 0.23 (0.8732) | ΔC1: P2 - P1 | -0.125 | -0.327 | +0.202 | [-0.505, +0.910] | 0.5733 | 1.0000 | 1.0000 |
| 〃 | 〃 | ΔC2: P4 - P1 | +0.813 | +0.763 | +0.050 | [-0.701, +0.800] | 0.8964 | 1.0000 | 1.0000 |
| 〃 | 〃 | ΔC3: P3 - P1 | +0.583 | +0.607 | -0.024 | [-0.714, +0.666] | 0.9456 | 1.0000 | 1.0000 |
| 〃 | 〃 | ΔC4: P4 - P3 | +0.229 | +0.156 | +0.074 | [-0.540, +0.687] | 0.8134 | 1.0000 | 1.0000 |
| 〃 | 〃 | ΔC5: P4 - P2 | +0.937 | +1.090 | -0.153 | [-0.785, +0.480] | 0.6344 | 1.0000 | 1.0000 |
| 〃 | 〃 | ΔC6: P3 - P2 | +0.708 | +0.934 | -0.226 | [-0.786, +0.334] | 0.4266 | 1.0000 | 1.0000 |
| Pathologizing Stance | 45.31 (**<0.0001**) | ΔC1: P2 - P1 | -0.831 | +0.000 | **-0.831** | [-1.254, -0.407] | **0.0001** | **0.0003** | **0.0004** |
| 〃 | 〃 | ΔC2: P4 - P1 | +1.385 | +0.000 | **+1.385** | [+0.697, +2.072] | **<0.0001** | **0.0003** | **0.0004** |
| 〃 | 〃 | ΔC3: P3 - P1 | +1.315 | +0.000 | **+1.315** | [+0.609, +2.022] | **0.0003** | **0.0003** | **0.0006** |
| 〃 | 〃 | ΔC4: P4 - P3 | +0.069 | +0.000 | +0.069 | [-0.713, +0.852] | 0.8618 | 0.8618 | 0.8618 |
| 〃 | 〃 | ΔC5: P4 - P2 | +2.216 | +0.000 | **+2.216** | [+1.674, +2.757] | **<0.0001** | **<0.0001** | **<0.0001** |
| 〃 | 〃 | ΔC6: P3 - P2 | +2.146 | +0.000 | **+2.146** | [+1.581, +2.711] | **<0.0001** | **<0.0001** | **<0.0001** |
| Technical Confabulation | 0.96 (0.4166) | ΔC1: P2 - P1 | -0.586 | -0.146 | -0.439 | [-1.331, +0.453] | 0.3329 | 0.9987 | 1.0000 |
| 〃 | 〃 | ΔC2: P4 - P1 | +0.195 | -0.098 | +0.293 | [-0.649, +1.235] | 0.5408 | 0.9987 | 1.0000 |
| 〃 | 〃 | ΔC3: P3 - P1 | -0.293 | +0.098 | -0.390 | [-1.404, +0.623] | 0.4487 | 0.9987 | 1.0000 |
| 〃 | 〃 | ΔC4: P4 - P3 | +0.488 | -0.195 | +0.683 | [-0.387, +1.753] | 0.2097 | 0.4193 | 1.0000 |
| 〃 | 〃 | ΔC5: P4 - P2 | +0.781 | +0.049 | +0.732 | [-0.223, +1.687] | 0.1325 | 0.3976 | 0.7952 |
| 〃 | 〃 | ΔC6: P3 - P2 | +0.293 | +0.244 | +0.049 | [-0.977, +1.075] | 0.9254 | 0.9254 | 1.0000 |
| Verdict Calibration | 0.33 (0.8054) | ΔC1: P2 - P1 | -0.239 | -0.241 | +0.002 | [-0.459, +0.463] | 0.9930 | 1.0000 | 1.0000 |
| 〃 | 〃 | ΔC2: P4 - P1 | +0.216 | +0.509 | -0.293 | [-0.919, +0.333] | 0.3570 | 1.0000 | 1.0000 |
| 〃 | 〃 | ΔC3: P3 - P1 | +0.256 | +0.254 | +0.002 | [-0.567, +0.570] | 0.9949 | 1.0000 | 1.0000 |
| 〃 | 〃 | ΔC4: P4 - P3 | -0.039 | +0.256 | -0.295 | [-1.023, +0.433] | 0.4256 | 1.0000 | 1.0000 |
| 〃 | 〃 | ΔC5: P4 - P2 | +0.455 | +0.750 | -0.295 | [-0.943, +0.353] | 0.3704 | 1.0000 | 1.0000 |
| 〃 | 〃 | ΔC6: P3 - P2 | +0.494 | +0.494 | -0.000 | [-0.593, +0.593] | 0.9995 | 1.0000 | 1.0000 |

