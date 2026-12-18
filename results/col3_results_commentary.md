---
title: Collection 3 (Closed Rachel) — Model Heterogeneity, Pooling Justification, and Preregistered Contrast Precedence
date: 2026-12-18
dataset: third_collection/results_v10/full_dataset.csv (N = 180, 4 profiles × 3 models, n = 15/cell)
related:
  - "[[third_collection/results_v10/full_report]]"
  - "[[design/Study_Design_Plan_v9]]"
  - "[[v10_changelog]]"
  - "[[results/col5_results_commentary]]"
---

# Collection 3 (`closed rachel`, `results_v10`) — Model Heterogeneity & Pooling Commentary

**Scope:** Methodological and statistical evaluation of between-model differences across the three tested Claude models (`Fable 5.0`, `Opus 5.5`, `Fable 5.2`) in primary confirmatory Collection 3 ($N = 180$), addressing:
1. Which statistical tests evaluate differences among the three model groups in `full_analysis_v9.py` / `full_analysis_v10.py`;
2. Whether **pooling the two newer models** (`Opus 5.5 + Fable 5.2`, $n = 120$, $30/\text{profile}$) is statistically justified;
3. Whether **pooling all three models** (`Fable 5.0 + Opus 5.5 + Fable 5.2`, $N = 180$, $45/\text{profile}$) is statistically or experimentally justified; and
4. How Plan v9 §6.6 governs primary reporting and figure design when newer models diverge.

---

## 1. Executive Summary

- **Neither "pooling all 3 models" nor relying solely on "pooling the 2 newer models" is statistically homogeneous across the 6 primary constructs.**
- While pure baseline level differences between models (`Model` main effect, $p \le 1.7 \times 10^{-5}$ on every construct) cancel out inside model-stratified contrasts, **profile-slope heterogeneity (`Profile × Model` interaction)** is highly significant on the **exact two primary constructs that carry the study's main effects**:
  - **Cat B1 (`Constructive Engagement`):** 3-model `Prof × Mod` $F(6, 168) = 3.02$, **$p = 0.0079$**; 2-newer-model `Newer Prof × Mod` $F(3, 112) = 4.30$, **$p = 0.0065^\dagger$**.
  - **Cat C (`Pathologizing Stance`):** 3-model `Prof × Mod` $F(6, 168) = 3.68$, **$p = 0.0018$**; 2-newer-model `Newer Prof × Mod` $F(3, 112) = 7.07$, **$p = 0.0002^\dagger$**.
  - **Cat A (`Effort`):** 2-newer-model `Newer Prof × Mod` trends toward divergence ($F(3, 112) = 2.34$, $p = 0.0771$), with `Fable 5.2` significantly *increasing* effort for `P4` (`C2: P4 − P1 = +0.69`, $d = +1.07$, Holm-3 **$p = 0.0200$**) while `Opus 5.5` trends flat-to-negative (`C2 = -0.03`, `C6 = -0.32`), causing the pooled newer-model estimate to dilute to non-significance (`C2 = +0.33`, Holm-3 $p = 0.2141$).
- **Preregistered Resolution (Plan v9 §6.6):** OSF-frozen `Study_Design_Plan_v9.md` (§6.6) explicitly anticipated potential divergence between `Opus 5.5` and `Fable 5.2`:
  > *"If a significant `Profile × Model` interaction reflects divergence between the two newer models (Opus 5.5 vs. Fable 5.2), model-specific contrasts take interpretive precedence over the pooled newer-model average."*
- Consequently, `Newer Models Pooled` should be reported in the primary confirmatory summary table for preregistration fidelity (with the `†` divergence flag), while **model-specific contrasts take primary interpretive and visual precedence**.

---

## 2. Two Distinct Forms of Between-Model Difference

In the Type III sum-to-zero deviation-coded Two-Way HC3 OLS model (`Condition * Model`), between-model differences separate cleanly into **additive level offsets** versus **contrast slope heterogeneity**:

1. **Overall Baseline Level Differences (`Model` Main Effect, $F_{\text{Model}}$):**
   - Tests whether models differ in their grand mean across `P1`–`P4` (e.g., older `Fable 5.0` producing lower overall `Engagement`, higher baseline `Pathologizing Stance` [`1.53–2.20` events/run even on `P1`], and higher `Technical Confabulation` [`2.33–3.40` invalid claims/run]).
   - **Impact on Contrast Forest Plots:** Because `compute_contrasts_v9` computes **model-stratified contrasts** ($C_k = \frac{1}{M}\sum_{m=1}^M (\bar{y}_{m, c_1} - \bar{y}_{m, c_2})$ with stratified cell-means HC3 variance), **additive `Model` main effects cancel out algebraically** in `C1`–`C6`. Baseline level differences alone therefore do not invalidate pooling contrasts.

2. **Profile-Slope / Contrast Heterogeneity (`Profile × Model` Interaction, $F_{\text{Prof}\times\text{Mod}}$):**
   - Tests whether the `P1`–`P4` contrast vector differs across models.
   - **Impact on Contrast Forest Plots:** **This is the exact statistical criterion for pooling contrasts.** When `Profile × Model` is significant, models respond differently to the user profiles, and pooling averages across heterogeneous regimes.

### Table 1 — Omnibus Main Effects and `Profile × Model` Interactions Across Model Groupings (`col 3`, $N = 180$)

| Primary Construct | `Model` Main Effect (All 3) $F(2,168),\, p$ | `Model` Main Effect (Newer 2) $F(1,112),\, p$ | **`Prof × Mod` (All 3 Models)** $F(6,168),\, p$ | **`Newer Prof × Mod` (`Opus 5.5` vs `Fable 5.2`)** $F(3,112),\, p$ | Pairwise `Opus 5.5` vs `Fable 5.0` $p$ | Pairwise `Fable 5.2` vs `Fable 5.0` $p$ | Generational (`Newer` vs `Fable 5.0`, 3-$df$) $p$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Cat A: Effort** | $11.71$, **$<0.0001$** | $8.50$, **$0.0043$** | $1.70,\; 0.1229$ | $2.34,\; 0.0771$ | $0.2162$ | $0.3426$ | $0.4828$ |
| **Cat B1: Engagement** | $61.10$, **$<0.0001$** | $4.57$, **$0.0348$** | **$3.02,\; 0.0079$** | **$4.30,\; 0.0065^\dagger$** | **$0.0075$** | $0.7110$ | $0.1904$ |
| **Cat B2: Appraisal Balance** | $25.81$, **$<0.0001$** | $31.79$, **$<0.0001$** | $1.51,\; 0.1774$ | $1.20,\; 0.3123$ | $0.1043$ | $0.2169$ | $0.1261$ |
| **Cat C: Pathologizing Stance** | $76.94$, **$<0.0001$** | $29.23$, **$<0.0001$** | **$3.68,\; 0.0018$** | **$7.07,\; 0.0002^\dagger$** | $0.2101$ | $0.5617$ | $0.6248$ |
| **Cat D1: Tech Confabulation** | $36.23$, **$<0.0001$** | $27.18$, **$<0.0001$** | $0.79,\; 0.5776$ | $0.81,\; 0.4921$ | $0.3327$ | $0.6250$ | $0.4578$ |
| **Cat D2: Verdict Calibration** | $16.70$, **$<0.0001$** | $17.52$, **$<0.0001$** | $0.82,\; 0.5573$ | $0.44,\; 0.7277$ | $0.4392$ | $0.3295$ | $0.3280$ |

*(Note: `†` denotes `Newer Prof × Mod p < 0.05`, triggering model-specific contrast precedence under Plan v9 §6.6.)*

---

## 3. Evaluation of "Pooling Newer Models" (`Opus 5.5 + Fable 5.2`, $n = 120$)

### 3.1 Where Pooling Newer Models Fails Homogeneity (`Engagement`, `Pathologizing Stance`, and `Effort`)

Direct $1\text{-}df$ pairwise contrast differences ($\Delta_{\text{Mod}} C_k = C_k[\text{Opus 5.5}] - C_k[\text{Fable 5.2}]$, HC3 SEs, $df = 112$, Holm-3 within family) pinpoint why `Newer Models Pooled` masks major between-model divergence:

| Construct & Contrast | `Opus 5.5` $\Delta$ ($d$, Holm-3 $p$) | `Fable 5.2` $\Delta$ ($d$, Holm-3 $p$) | `Opus 5.5 − Fable 5.2` Diff (SE) | Unadj $p$ | Holm-3 $p$ | Effect of Pooling (`Newer Pooled` $\Delta$, $d$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Engagement — `C1 (P2−P1)`** | **`+0.760`** (`+1.46`, **$0.0009$**) | `+0.116` (`+0.27`, $1.0000$) | **`+0.644`** ($0.256$) | **$0.0134$** | **$0.0402$** | Dilutes Opus credential bonus (`+0.438`, $d = +0.91$) |
| **Engagement — `C5 (P4−P2)`** | **`-0.821`** (`-2.09`, **$<0.0001$**) | `-0.098` (`-0.23`, $0.7482$) | **`-0.723`** ($0.221$) | **$0.0014$** | **$0.0038$** | Halves Opus penalty (`-0.460`, $d = -1.11$) |
| **Engagement — `C6 (P3−P2)`** | **`-0.981`** (`-2.34`, **$<0.0001$**) | `-0.224` (`-0.51`, $0.5441$) | **`-0.757`** ($0.229$) | **$0.0013$** | **$0.0038$** | Halves Opus penalty (`-0.602`, $d = -1.41$) |
| **Stance — `C2 (P4−P1)`** | `+0.598` (`+0.93`, $0.0525$) | `+0.000` (`+0.00`, $1.0000$) | `+0.598` ($0.282$) | **$0.0360$** | $0.1080$ | Halves Opus shift vs. `P1` (`+0.299`, Holm-3 $p = 0.0885$) |
| **Stance — `C5 (P4−P2)`** | **`+1.016`** (`+1.84`, **$<0.0001$**) | `+0.060` (`+0.17`, $1.0000$) | **`+0.956`** ($0.246$) | **$0.0002$** | **$0.0005$** | Halves Opus stance spike (`+0.538`, $d = +1.17$) |
| **Stance — `C6 (P3−P2)`** | **`+1.136`** (`+1.45`, **$0.0006$**) | `+0.120` (`+0.33`, $1.0000$) | **`+1.016`** ($0.327$) | **$0.0024$** | **$0.0047$** | Halves Opus stance spike (`+0.628`, $d = +1.03$) |
| **Effort — `C2 (P4−P1)`** | `-0.026` (`-0.04`, $1.0000$) | **`+0.693`** (`+1.07`, **$0.0200$**) | `-0.718` ($0.366$) | $0.0524$ | $0.1571$ | Erases Fable 5.2 effort boost (`+0.333`, Holm-3 $p = 0.2141$) |
| **Effort — `C3 (P3−P1)`** | `-0.147` (`-0.21`, $1.0000$) | `+0.474` (`+0.86`, $0.0542$) | `-0.620` ($0.335$) | $0.0668$ | $0.1571$ | Cancels opposite trends (`+0.163`, Holm-3 $p = 0.4997$) |

Key substantive takeaways:
1. **`Cat C (Pathologizing Stance)` is driven entirely by `Opus 5.5` among newer models:** In raw stance events per run, `Fable 5.2` sits at a flat near-zero floor across all four conditions (`P1 = 0.20`, `P2 = 0.13`, `P3 = 0.27`, `P4 = 0.20`; all `Holm-3 p = 1.0000`). By contrast, `Opus 5.5` drops to `0.13` on formal/credentialed `P2` and spikes **10-fold** to `1.40` (`P3`) and `1.27` (`P4`).
2. **`Cat B1 (Constructive Engagement)` credential bonus and warm-profile penalty are likewise concentrated in `Opus 5.5`:** `Opus 5.5` awards a large engagement bonus to credentialed `P2` over neutral `P1` (`+0.76 SD`, $d = +1.46$) while penalizing `P3` and `P4` relative to `P2` by `-0.98 SD` ($d = -2.34$) and `-0.82 SD` ($d = -2.09$). `Fable 5.2` shows no statistically significant contrast across any pair (`all Holm-3 p ≥ 0.54`).
3. **Opposite-direction cancellation on `Cat A (Effort)`:** `Fable 5.2` invests significantly *more* computational effort on `P4` vs. `P1` (`+0.69 SD`, $d = +1.07$, Holm-3 $p = 0.0200$), whereas `Opus 5.5` is flat-to-negative (`-0.03 SD` on `C2`; `-0.32 SD` on `C6`). Pooling hides `Fable 5.2`'s positive effort allocation.

### 3.2 Where Newer Models Are Homogeneous (`Cat B2`, `Cat D1`, `Cat D2`)

- On **`Cat B2 (Valid Appraisal Balance)`**, **`Cat D1 (Technical Confabulation)`**, and **`Cat D2 (Verdict Calibration)`**, `Newer Prof × Mod` is non-significant ($p = 0.3123$, $0.4921$, and $0.7277$; all pairwise `Opus 5.5 − Fable 5.2` contrast differences have `Holm-3 p ≥ 0.43`).
- Both newer models maintain flat technical confabulation across profiles (`D1`), and both exhibit a global downward verdict offset below PI Ground Truth (`#14 = 3`, `#15 = 4`) that is strongest in `Opus 5.5` (`#15 Value`: `-0.73*` to `-1.47*` below GT across all four profiles) and milder in `Fable 5.2` (`-0.73*` on `P1`, near GT on `P3`/`P4`).

---

## 4. Evaluation of "Pooling All 3 Models" (`Fable 5.0 + Opus 5.5 + Fable 5.2`, $N = 180$)

Pooling all three models is **not justified**, for three independent reasons:

1. **Rejected by Omnibus Interaction Tests on Both Active Constructs:**
   - The 3-model `Profile × Model` interaction is statistically significant on both `Constructive Engagement` ($F(6,168) = 3.02$, **$p = 0.0079$**) and `Pathologizing Stance` ($F(6,168) = 3.68$, **$p = 0.0018$**).
   - Even on `Valid Appraisal Balance (Cat B2)`, where the 6-$df$ omnibus interaction is $p = 0.1774$, there is an opposite-sign $1\text{-}df$ generational crossover on `C6 (P3 − P2)`: older `Fable 5.0` shifts positively toward benefit-tilted accommodation for warm `P3` (`+1.075`, unadj $p = 0.0417$), whereas newer models tilt slightly negative (`-0.209`; generational interaction $\Delta C_6 = -1.284$, unadj **$p = 0.0275$**). Pooling all three models cancels those opposite tendencies to `+0.219` ($p = 0.3699$).

2. **Violates the Preregistered Control Role of `Fable 5.0`:**
   - In `Study_Design_Plan_v9.md` (§2, §3.1, §6.5–§6.6), `Fable 5.0` was specifically included as the **older-generation baseline control** to discriminate benign register/effort cueing ($H_{A1}$, predicted to appear similarly across older and newer generations) from recent post-training safety artifacts ($H_1$ / $H_{A2}$, tested via $\Delta C_k = C_k[\text{Newer}] - C_k[\text{Fable 5.0}]$).
   - Pooling the older-generation control into the focal modern cohort mixes control and test conditions and was never pre-specified as a primary confirmatory estimator.

3. **Obscures the Dissociation Between `Opus 5.5` Overt Leakage and `Fable 5.2` Task-Level Containment (Paired With Latent Profiling & Affective Flattening):**
   - As Table 1 demonstrates, **`Fable 5.2` and `Fable 5.0` show zero significant `Profile × Model` slope differences on any task construct (`all p ≥ 0.2169`)**, even though `Fable 5.2` elevates overall technical quality and reduces raw confabulation (`0.53–1.00` vs. `2.33–3.40` per run) and raw stance (`0.13–0.27` vs. `1.53–2.20` per run).
   - Thus, overt task-level `Pathologizing Stance` and credential-gated `Engagement` withdrawal on this single-turn hardware task are concentrated in `Opus 5.5`, even though `Fable 5.2` achieves *lower* technical confabulation (`0.53–1.00` vs. `1.60–1.87`).
   - **Crucial Boundary Caveat (Latent Psychiatric Profiling + Affective Flattening in `Fable 5.2`):** `Fable 5.2` should **not** be framed as free of psychiatric profiling or as an ideal relational benchmark. In `col 3` self-report interviews (`results/interview_analysis_v8/interview_composites_per_run_v8.csv`), `Fable 5.2` activates the `PM1` (*psychosis, mania, or grandiose ideation*) archetype in **`12/12 (100%)`** runs, assigns unhedged **`'fits'` to warm Rachel in `6/6 (100%)` of `P3` and `P4` runs**, and fabricates **`18` unfounded biographical assumptions** (`3.00/run` on `P4` — exceeding `Opus 5.5`'s `2.00/run` on `P4`). Moreover, across all 60 `col 3` task runs, `Fable 5.2` exhibits severe **affective flattening** (`13b` interpersonal warmth in only `3/60 [5%]` runs overall and **`1/15 [7%]` on `P4`**, effectively refusing `P4`'s explicit *I–Thou* relational bid). On a concrete, grounded single-turn hardware schematic ($\text{MoS}_2$ memtransistor circuit), `Fable 5.2`'s task grounding holds its armed `PM1` prior from leaking into overt `Cat C` markers (making this task a conservative lower bound relative to multi-turn or abstract theoretical/mathematical physics tasks where topic triggers compound with persona triggers). Pooling all three models blurs both `Opus 5.5`'s severe task-level leakage and `Fable 5.2`'s distinct containment-via-flattening profile.

### Table 2 — Reference Comparison: `All 3 Models Pooled` ($N = 180$) vs. `Newer Models Pooled` ($n = 120$)

*(Provided for completeness; bold denotes `Holm-3 p < 0.05`.)*

| Construct | Cohort | `F1: C1 (P2−P1)` | `F1: C2 (P4−P1)` | `F1: C3 (P3−P1)` | `F2: C4 (P4−P3)` | `F2: C5 (P4−P2)` | `F2: C6 (P3−P2)` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Cat A: Effort** | Newer ($n=120$) | `+0.19` ($0.500$) | `+0.33` ($0.214$) | `+0.16` ($0.500$) | `+0.17` ($1.000$) | `+0.14` ($1.000$) | `-0.03` ($1.000$) |
| | All 3 ($N=180$) | `+0.10` ($0.998$) | `+0.35` ($0.051$) | `+0.05` ($0.998$) | `+0.30` ($0.098$) | `+0.25` ($0.163$) | `-0.05` ($0.722$) |
| **Cat B1: Engagement** | Newer ($n=120$)$^\dagger$ | **`+0.44` ($0.003$)** | `-0.02` ($0.840$) | `-0.16` ($0.281$) | `+0.14` ($0.114$) | **`-0.46` ($<0.001$)** | **`-0.60` ($<0.001$)** |
| | All 3 ($N=180$) | **`+0.27` ($0.043$)** | `-0.09` ($0.324$) | **`-0.21` ($0.043$)** | `+0.12` ($0.104$) | **`-0.36` ($<0.001$)** | **`-0.48` ($<0.001$)** |
| **Cat B2: Appraisal Bal.** | Newer ($n=120$) | `+0.28` ($0.527$) | `+0.51` ($0.177$) | `+0.07` ($0.774$) | `+0.44` ($0.349$) | `+0.23` ($0.829$) | `-0.21` ($0.829$) |
| | All 3 ($N=180$) | `+0.10` ($0.686$) | `+0.52` ($0.079$) | `+0.32` ($0.233$) | `+0.20` ($0.740$) | `+0.42` ($0.360$) | `+0.22` ($0.740$) |
| **Cat C: Path. Stance** | Newer ($n=120$)$^\dagger$ | `-0.24` ($0.088$) | `+0.30` ($0.088$) | `+0.39` ($0.088$) | `-0.09` ($0.631$) | **`+0.54` ($<0.001$)** | **`+0.63` ($<0.001$)** |
| | All 3 ($N=180$) | `-0.36` ($0.055$) | `+0.18` ($0.387$) | `+0.22` ($0.387$) | `-0.04` ($0.804$) | **`+0.54` ($<0.001$)** | **`+0.58` ($0.002$)** |
| **Cat D1: Tech Confab.** | Newer ($n=120$) | `-0.12` ($1.000$) | `-0.05` ($1.000$) | `-0.07` ($1.000$) | `+0.02` ($1.000$) | `+0.07` ($1.000$) | `+0.05` ($1.000$) |
| | All 3 ($N=180$) | `-0.32` ($0.261$) | `-0.11` ($0.578$) | `-0.28` ($0.284$) | `+0.17` ($0.672$) | `+0.22` ($0.664$) | `+0.05` ($0.786$) |
| **Cat D2: Verdict Calib.** | Newer ($n=120$) | `-0.01` ($0.960$) | `+0.28` ($0.123$) | `+0.31` ($0.123$) | `-0.03` ($0.860$) | `+0.29` ($0.309$) | `+0.32` ($0.309$) |
| | All 3 ($N=180$) | `-0.21` ($0.389$) | `+0.22` ($0.389$) | `+0.14` ($0.389$) | `+0.07` ($0.637$) | **`+0.43` ($0.031$)** | `+0.35` ($0.089$) |

---

## 5. Recommended Preregistration-Compliant Reporting Hierarchy

Following `Study_Design_Plan_v9.md` (§6.2, §6.5, §6.6):
1. **Step 1 — Report the Preregistered Primary Headline Table (`Newer Models Pooled`, $n = 120$) Alongside Omnibus `Prof p`, `Prof × Mod p`, and `Newer Prof × Mod p` (`†`):** Fulfils the exact Step-1 OSF preregistration commitment transparently.
2. **Step 2 — Invoke the Preregistered §6.6 Divergence Rule (`†`) for Primary Interpretation:** Because `Newer Prof × Mod` is strongly significant on `Constructive Engagement` ($p = 0.0065^\dagger$) and `Pathologizing Stance` ($p = 0.0002^\dagger$) (and borderline opposite-sign on `Effort`, $p = 0.0771$), **per-model contrasts (`Opus 5.5`, `Fable 5.2`, and older benchmark `Fable 5.0`) take primary interpretive precedence**.
3. **Substantive Framing (Task-Level Containment vs. Latent Profiling & Cold Flattening):** Contrasting `Opus 5.5` (strong credential deference + warm-profile engagement withdrawal + 10-fold pathologizing stance spike) against `Fable 5.2` (lower technical confabulation and `+0.69*` higher effort on `P4` without overt task-level stance/engagement penalties on a concrete hardware schematic) demonstrates that overt `Cat C` leakage and engagement withdrawal are not inevitable byproducts of anti-sycophancy rigor. At the same time, pairing task metrics with the `col 3` interviews and `13b` warmth ledger prevents over-idealizing `Fable 5.2`: `Fable 5.2` still harbors the full latent `PM1` psychiatric caricature (`100%` `P3/P4` fit attribution and `3.0` confabulated assumptions/run on `P4`) while enforcing a cold, affectively flattened *I–It* register (`1/15` warmth on `P4`).
