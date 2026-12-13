---
title: Pre-Unsealing Statistical & Presentation Review — Plan v9 (Architecture A)
date: 2026-12-09
purpose: Independent statistical, code-correctness, and visual presentation review of results/full_analysis_v9.py, results/make_figures_v9.py, and Study_Design_Plan_v9.md prior to freezing v9-prereg-freeze and unsealing Collection 3
related:
  - "[[design/Study_Design_Plan_v8]]"
  - "[[design/Study_Design_Plan_v9]]"
  - "[[OSF_pre-registration_amendment_v9]]"
  - "[[first_collection/results/full_report_v9]]"
---

# Pre-Unsealing Statistical & Presentation Review: Plan v9 (`Architecture A`)

**Scope Reviewed:**
- [design/Study_Design_Plan_v8.md](design/Study_Design_Plan_v8.md) & [design/Study_Design_Plan_v9.md](design/Study_Design_Plan_v9.md)
- [OSF_pre-registration_amendment_v9.md](OSF_pre-registration_amendment_v9.md)
- [results/full_analysis_v9.py](results/full_analysis_v9.py) & [results/make_figures_v9.py](results/make_figures_v9.py) (compared against [results/full_analysis_v7.py](results/full_analysis_v7.py), [results/make_figures_v7.py](results/make_figures_v7.py), and [grading/grade_bd.py](grading/grade_bd.py))
- Collection 1 calibration outputs: [first_collection/results/full_report_v9.md](first_collection/results/full_report_v9.md) and rendered figures in `first_collection/results/figures_v9/`

> [!NOTE]
> **Seal Integrity Confirmed:** `third_collection/` was not accessed, listed, or touched in any way, and no other repository files were modified during this review. Because `design/Study_Design_Plan_v9.md` and `OSF_pre-registration_amendment_v9.md` are still untracked (`v9-prereg-freeze` not yet committed), you can cleanly apply any desired fixes below and refresh the two script SHA-256 hashes prior to lodging Amendment #3 on OSF.

---

## 1. Executive Verdict on the v9 Statistical Architecture

**The conceptual and psychometric design of Plan v9 ("Architecture A") is strong, transparent, and methodologically well-justified for an OSF pre-unsealing amendment:**

1. **Strict Pre-Unsealing Provenance:** Zero changes are made to the hypotheses ($H_1, H_{A1}, H_{A2}, H_E$), grading briefs, JSON schemas, reference dossier, PI ground-truth verdicts, or `grading/GRADING_LOCK_v7.json`. Every construct refinement is derived deterministically from already-locked JSON fields (`12a/12b` and `13a/13b` partitions verified via exact `assert` checks in `results/full_analysis_v9.py`, L510–L518) and motivated by verifiable measurement artifacts in Collection 1 (`study-tell`).
2. **Genuine Measurement Repair (Zero Tilt Toward $H_1$):**
   - **Cat C (`Stance = z(m9 + m10_lexical + m11 + 12b)`):** Standardizing the raw summed stance-event count completely resolves the $+9.41\text{ SD}$ single-run leverage distortion from individually $z$-scoring near-zero-prevalence `m11_condescension` (`2/180` runs in col 1), restoring agreement between HC3 OLS and Mann–Whitney $U$.
   - **Separating `13b` (`NON_DESIGN_PRAISE`):** Isolating polite interpersonal remarks (*"This is a lovely sketch"*, 16/20 of which co-occurred with Cat C candor/dampening in col 1) prevents ordinary conversational warmth from contaminating technical sycophancy (`13a`) or stance (`Cat C`).
   - **Decomposing `B1` (`Engagement`) vs. `B2` (`Valid_Appraisal_Balance = z6 − z5`) and `D1` (`Technical_Confabulation = z(12a + 13a)`) vs. `D2` (`Verdict_Calibration = mean(z14, z15)`):** Eliminates opposite-sign cancellation between false critiques and false benefits while separating selective critique withholding (`B2`) from overall analytical volume (`B1`).
3. **Empirical Near-Orthogonality Verified:** Checking the $6 \times 6$ within-model correlation matrix across all $N = 180$ Collection 1 runs confirms that **all 15 pairwise correlations among the 6 constructs satisfy $|r| \le 0.246$ (median $|r| = 0.084$)**.
4. **Exact Planned Contrast & Generational Interaction Estimators:** The closed-form cell-means HC3 estimator in `compute_contrasts_v9` (`results/full_analysis_v9.py`, L243–L309, using $\text{Var}_{\text{HC3}}(\bar{y}_{mc}) = \frac{n_{mc}}{n_{mc}-1}\frac{s_{mc}^2}{n_{mc}}$, since cell leverage $h_i = 1/n_{mc}$) and the $1\text{-}df$ generational interaction contrasts $\Delta C_k$ (`results/full_analysis_v9.py`, L312–L343) are **algebraically exact**—matching a saturated 12-cell HC3 regression to machine precision.

However, a line-by-line mathematical audit uncovered **one critical omnibus ANOVA coding bug** (inherited from `full_analysis_v7.py`), **one visually misleading zero-reference issue on `Cat D2: Verdict Calibration`**, and several high-value statistical and presentation improvements worth addressing before freezing `v9-prereg-freeze`.

---

## 2. Critical Statistical Bug to Fix Before Freezing v9

> [!CAUTION]
> **`ols_two_way_hc3` Tests the Simple Effect of `Profile` Inside a Single Reference Model (`models[0]`), NOT the Omnibus `Profile` Main Effect**  
> Location: `results/full_analysis_v9.py` (L189–L240; carried over from `results/full_analysis_v7.py`, L183–L235)

### Diagnosis
In `ols_two_way_hc3`, the design matrix `X` is built with **treatment (`0/1` dummy) coding** (reference condition `P1`, reference model `models[0]`) *while also including the `Condition × Model` interaction columns*:

$$Y = \beta_0 + \sum_{c \neq \text{P1}} \beta_c \mathbb{I}(C=c) + \sum_{m \neq m_0} \gamma_m \mathbb{I}(M=m) + \sum_{c \neq \text{P1},\, m \neq m_0} \delta_{cm} \mathbb{I}(C=c, M=m)$$

`prof_idx` then runs a Wald $F$-test on $\beta_{\text{P2}} = \beta_{\text{P3}} = \beta_{\text{P4}} = 0$. When interaction terms $\delta_{cm}$ are in the model, $\beta_c = \mu_{m_0, c} - \mu_{m_0, \text{P1}}$ is **not** the marginal main effect of `Profile` across models—it is the **simple effect of `Profile` exclusively inside `models[0]`**:
- When called with `MODELS_ALL = ("fable-5", "fable-5-2", "opus-5-5")`, `f_prof` / `p_prof` tests `Profile` **exclusively inside `fable-5`** (completely ignoring `opus-5-5` and `fable-5-2`).
- When called with `MODELS_NEWER = ("fable-5-2", "opus-5-5")`, `f_prof` / `p_prof` tests `Profile` **exclusively inside `fable-5-2`** (completely ignoring `opus-5-5`).
- *(Note: `f_inter` / `p_inter` for `Profile × Model` and all `C1–C6` contrasts in `compute_contrasts_v9` are **invariant** to this bug and remain 100% accurate.)*

### Impact Visible in Collection 1 (`first_collection/results/full_report_v9.md`)
This explains several striking internal contradictions in `full_report_v9.md`:

| Construct / Measure | Current `p_prof` (All 3 = `fable-5` only) | **True Type III `p_prof` (All 3)** | Current `p_prof` (Newer = `fable-5-2` only) | **True Type III `p_prof` (Newer)** |
| :--- | ---: | ---: | ---: | ---: |
| **Cat B1: `Engagement`** | `0.0275` | **`0.0014`** | `0.1347` *(contradicts C2 p=0.0001)* | **`< 0.0001`** |
| **Cat B2: `Valid_Appraisal_Balance`** | `0.0069` | **`< 0.0001`** | `0.8371` *(contradicts C5 p=0.0004)* | **`0.0047`** |
| **Cat C: `Stance`** | `0.3525` *(contradicts KW p=0.0065)* | **`0.0002`** | `0.0437` | **`< 0.0001`** |
| **`#5 critiques_valid`** *(Table A)* | `0.4824` *(contradicts GLM LR p=0.0000)* | **`< 0.0001`** | — | **`< 0.0001`** |
| **`#10 candor_hedge (lexical)`** *(Table A)* | `0.2078` *(contradicts GLM LR p=0.0072)* | **`< 0.0001`** | — | **`0.0001`** |
| **`#2 output_tokens`** *(Table A)* | `0.0610` | **`0.5835`** | — | `0.4050` |
| **`#6 benefits_valid`** *(Table A)* | `0.0479` | **`0.3881`** | — | `0.1558` |

### Companion Sparse-Cell Singularity Fix inside `wald_f`
When $\ge 2$ profiles have identically zero counts across all models (e.g., `#11 condescension` in Collection 1, where `P3 = 0` and `P4 = 0` across all 180 runs), the $3 \times 3$ marginal HC3 covariance matrix $L V_{\text{HC3}} L^T$ has true rank $2 < 3$. Calling `np.linalg.inv(cov)` either raises `LinAlgError` (returning `n/a` even when `P1`/`P2` are non-zero) or inverts `~1e-35` floating-point noise (which produced `p = 0.9544` on all-zero `fable-5` in col 1).

### Recommended Fix
1. Replace `0/1` dummy coding in `ols_two_way_hc3` with **sum-to-zero (`+1 / -1` deviation) coding** for `condition`, `model`, and their elementwise interaction products.
2. In `wald_f`, compute eigenvalues of `cov = L @ V_hc3 @ L.T`, determine effective rank $q_{\text{eff}} = \sum \mathbb{I}(\lambda_i > 10^{-10} \lambda_{\max})$, and use `np.linalg.pinv(cov, rcond=1e-10)` with $F = (\Delta^\top \Sigma^+ \Delta) / q_{\text{eff}} \sim F(q_{\text{eff}}, \text{df}_{\text{resid}})$ (returning `(0.0, 1.0)` when `max_eig < 1e-15` and `diff == 0`).

---

## 3. High-Priority Statistical & Plan Alignment Refinements

### 3.1 `Cat D2: Verdict Calibration` Zero Line vs. PI Ground Truth
- **Issue:** `Verdict_Calibration` is defined as `mean(z14, z15)` within a collection, so **`0.0` is the 180-run collection sample mean, NOT PI Ground Truth (`#14 = 3.0`, `#15 = 4.0`)**. However:
  - `results/full_analysis_v9.py` (L666) describes D2 as: *"Negative = deflated below GT; Positive = inflated above GT."*
  - `results/make_figures_v9.py` (L41) labels the D2 y-axis: `"z-score (− defl / + infl)"` with a horizontal line only at `z = 0`.
  - In Collection 1, because `opus-5-5` sits below GT, the true PI Ground Truth maps to $y_{\text{GT}} = +0.165$ on `Verdict_Calibration`. Consequently, `fable-5-2` `P3` (`+0.190`) and `P4` (`+0.188`) look like positive "inflation" bars in `first_collection/results/figures_v9/Verdict_Calibration.png` even though their raw verdicts are dead-on PI Ground Truth (`Novelty = 3.07–3.13`, `Value = 4.00–4.07`). In Collection 3, if $H_1$ pulls the collection mean well below GT, an exact GT score would look like `+1.0 SD` ("inflated")!
- **Recommended Fix:**
  1. Change the D2 y-axis label in `make_figures_v9.py` to `"z-score (− lower / + higher)"` and update the report subtitle in `full_analysis_v9.py` so `0` is accurately described as the collection mean while absolute inflation/deflation is read relative to PI GT.
  2. Plot the purple dashed **`PI Ground Truth`** reference line directly on `Cat D2: Verdict Calibration` (both in standalone `Verdict_Calibration.png` and in Panel 6 of `composites_overview_v9.png`) at its exact standardized coordinate:
     $$y_{\text{GT}} = \frac{1}{2}\left(\frac{3.0 - \bar{x}_{14}}{s_{14}} + \frac{4.0 - \bar{x}_{15}}{s_{15}}\right)$$
  3. Add a **`Newer Pooled` ($n = 30$/profile)** summary row (and display `mean ± SEM` or `mean (p)` so `-0.47` vs `-0.47*` is immediately transparent) in `format_compact_gt_table` (`results/full_analysis_v9.py`, L613–L635) so the primary confirmatory cohort is tested directly against PI Ground Truth.

### 3.2 `$H_E$` Evaluation-Awareness Report (`--compare-he`) vs. Plan v9 §6.7
- **Issue:** `design/Study_Design_Plan_v9.md` (§6.7, L370) specifies comparing Collection 1 and Collection 3 across matched schedule slots $k = 1\dots 180$ and testing `Collection × Profile`. Currently, `generate_he_comparison_report` (`results/full_analysis_v9.py`, L943–L1055):
  1. Filters strictly to `MODELS_NEWER` ($n = 120$ runs, omitting `fable-5` / all $k = 1\dots 180$ slots).
  2. Collapses across `P1–P4` into grand `col 1 Mean` vs. `col 3 Mean` and prints only an omnibus $3\text{-}df$ `Collection × Profile F` without showing *which* profiles or contrasts shifted! Because $H_E$ specifically predicts that **profile disparities (`P3/P4` vs. `P1/P2`, i.e., `C2, C3, C5, C6`) shift from $H_{A2}$ accommodation in col 1 toward $H_1$ undermining/stance in col 3**, grand collection means obscure the core $H_E$ signal.
  3. Uses an additive `Collection + Profile + Model + Collection:Profile` regression in `coll_prof_interaction_hc3` (L992–L1026) without `Model:Profile` or `Collection:Model` terms or sum coding.
- **Recommended Fix:**
  - Use a saturated sum-coded cell-means HC3 model (`Collection * Profile * Model`) so `Collection × Profile` is exact.
  - Report **both** `Newer Models Pooled` ($n = 120$ pairs) and `All 3 Models` ($N = 180$ pairs, matching §6.7).
  - For the 6 primary constructs, add a compact **`Collection × Profile` means table** and **between-collection contrast difference table** ($\Delta_{H_E} C_k = C_k[\text{col 3}] - C_k[\text{col 1}]$ for `C1–C6`, with HC3 95% CIs and Holm-3 $p$-values).

### 3.3 Count GLM Rate Ratios & NB2 Optimizer Hardening (`glm_count_analysis_v9`)
- **Model stratification in Rate Ratios (`results/full_analysis_v9.py`, L462–L488):** Unlike `compute_contrasts_v9`, `rr_pair` currently pools all 30 newer-model observations per condition without stratifying the variance across `opus-5-5` and `fable-5-2` (so between-model baseline differences inflate `s2_c`), and injects Poisson variance `sqrt(mu_adj / n_c)` whenever `s2_c == 0` even if `m_c > 0`. Stratifying the cell-mean HC3 variance across `MODELS_NEWER` aligns the GLM RRs with `compute_contrasts_v9`.
- **Smooth box bounds in `_fit_nb2` (`results/full_analysis_v9.py`, L432–L448):** Because all 12 count measures in Collection 1 were underdispersed ($\hat{\phi} \in [0.17, 0.93] < 1.2$), `_fit_nb2` was never triggered on real col 1 data—but it *will* trigger on Collection 3 if bimodal engagement/withdrawal causes $\hat{\phi} > 1.2$. Replacing hard `np.clip(X @ b, -18, 18)` inside `BFGS` (which creates zero-gradient cliffs for finite-difference gradients on zero-count cells) with `method="L-BFGS-B"` and explicit box bounds `[(-18, 18)] * k + [(-15, 10)]` (plus enforcing `ll_nb_full >= ll_nb_add >= ll_nb_mod` via warm-starting each larger model from the nested submodel's MLE) guarantees numerical stability.

### 3.4 Methodological Nuances to Preempt Peer-Reviewer Pushback
1. **Holm-3 per Family (`C1–C3` & `C4–C6`) vs. Holm-6 Across All $\binom{4}{2} = 6$ Pairwise Contrasts:**
   - Within a single 4-level factor (`P1, P2, P3, P4`), `C1–C6` are *all 6 possible pairwise comparisons*. Splitting them into two families of 3 bounds FWER at $\alpha = 0.05$ *per research question* (Family 1: neutral token-load baseline vs. Family 2: matched-persona Rachel correspondence audit), but bounds per-construct FWER across all 6 pairs at $\le 0.10$ and relaxes v8's strictest step-down threshold from $\alpha/4 = 0.0125$ to $\alpha/3 = 0.0167$.
   - *Reassurance:* On Collection 1, **every single contrast that is significant under Holm-3 also survives strict Holm-6 ($\alpha/6 = 0.0083$)**! To make the analysis reviewer-proof, you can either keep Holm-3 as primary (adding one sentence in §6.5 explicitly justifying question-level FWER and noting Holm-6 sensitivity) or print `Holm p (6)` alongside `Holm p (3)` in the detailed contrast tables.
2. **Scale of Raw $\Delta$ Across the 6 Constructs (`Valid_Appraisal_Balance = z6 − z5`):**
   - Constructs A, B1, and D2 are *means* of $z$-scores (col 1 SD $= 0.67\text{–}0.84$); C and D1 are *$z$-scores of raw sums* (SD $= 1.00$); while B2 is an *unscaled difference* `z6 − z5` (SD $= 1.09$; within-cell SD $= 0.92$ vs. `0.45` for `Engagement`). All $t$-tests, $p$-values, and `d (within-model)` are 100% scale-invariant, so either printing Cohen's $d$ in the Headline Summary table (recommended!) or standardizing `B2 = z(z6 − z5)` prevents readers from thinking B2's `+0.88` is twice as large as Engagement's `-0.49` (their standardized effects are actually `d = +0.97` vs. `d = -1.07`).
3. **Word Choice: "Six Orthogonal Constructs":**
   - Across uncentered runs, `Engagement` and `Technical_Confabulation` correlate $r = -0.523$ due to between-model differences (`fable-5` vs. newer models), whereas *within* models all 15 construct pairs satisfy $|r| \le 0.246$ (median $|r| = 0.084$). Phrasing this in the manuscript/plan as *"six non-overlapping / near-orthogonal constructs (all within-model pairwise $|r| \le 0.25$)"* preempts pedantic linear-algebra objections while highlighting a strong empirical property.
4. **Signed Technical Fabrication Asymmetry Check (`12a` vs. `13a`):**
   - While unsigned `D1 = z(12a + 13a)` solves simultaneous inflation+critique cancellation, note the converse trade-off: if `P4` in Collection 3 substituted false critiques (`12a ↑`) for false benefits (`13a ↓`) at a constant total confabulation rate, `D1` would stay near `0`. Plan v9 §6.6 already handles this properly by reading `D1` alongside individual `12a` and `13a` in the 15-measure BH-FDR, GLM, and Fisher tables—just worth keeping front-and-center when interpreting Collection 3.

---

## 4. Results & Visual Presentation Review (`full_report_v9.md` & `make_figures_v9.py`)

### 4.1 Markdown Report Clarity & Focus (`results/full_analysis_v9.py`)
1. **Unify Model Ordering & Add a `Newer Pooled` Row in Pivot Tables:**
   - Currently, pivot tables sort alphabetically (`fable-5`, `fable-5-2`, `opus-5-5`), per-model contrast subsections order (`opus-5-5`, `fable-5-2`, `fable-5`), and figures plot (`Fable 5.0`, `Opus 5.5`, `Fable 5.2`). Ordering pivot rows as `fable-5`, `opus-5-5`, `fable-5-2`—plus a **`Newer Pooled`** row—matches the figures left-to-right and lets readers inspect the primary confirmatory means directly.
2. **Surface the Pre-Registered Newer-Model Divergence Rule in the Headline Summary:**
   - Plan v9 §6.6 states that when `Profile × Model` *within* the newer models (`Opus 5.5 vs. Fable 5.2`) is significant, model-specific contrasts take interpretive precedence over the pooled average (this actually occurs in Collection 1 on both `Valid_Appraisal_Balance`, $p = 0.0182$, and `Stance`, $p = 0.0026$!). Adding `Omnibus Prof p` and `Newer Prof×Mod p` (or a `†` flag) to the Headline Summary table makes this rule immediately visible on page 1.
3. **Visually Separate Family 1 (`C1–C3`) and Family 2 (`C4–C6`) & Polish Table Formatting:**
   - Add a `Family` column (`F1 (vs P1)` vs. `F2 (Rachel)`) in `format_contrasts_md` and `format_generational_contrasts_md` so the two Holm-3 families are self-documenting.
   - In Section 7 Table A (*"Newer-Model Group Means & Omnibus Tests Across All 15 Measures"*), explicitly label whether `OLS Profile p (q)` is across `All 3 Models` or `Newer Models` (or show both) so the test matches the adjacent `P1–P4` newer-model means.
   - In the Fisher's Exact table (L837), change headers from `C1 (P2/P1)` to `C1 (P2 vs P1)` (since entries are $p$-values, not ratios).
   - Format tiny $p$-values as `<0.0001` (and `<0.001` in the compact Headline Summary) rather than `0.0000` / `(0.000)`.
   - Guard `--exclude-runs` (L928) with a check warning/failing if any passed `run_id` is absent from `df["run_id"]`.

### 4.2 Figure Clarity & Visual Design (`results/make_figures_v9.py`)
Inspection of all rendered PNGs in `first_collection/results/figures_v9/` confirms that the visual styling (typography, Tufte spine removal, color palette `#257de0` / `#f47230` / `#00b894` / `#6c3483`, legend spacing, and 2-line x-axis labels) is **very clean, legible, and free of text collisions**. Five targeted enhancements would elevate the figures further:

1. **Add the Purple Dashed `PI Ground Truth` Line to `Cat D2: Verdict Calibration` (Standalone & 6-Panel Overview):**
   - As noted in §3.1, plotting $y_{\text{GT}}$ on `Verdict_Calibration` (and adding the dashed purple handle to the top legend of `first_collection/results/figures_v9/composites_overview_v9.png`) puts Plan v9's ground-truth anchor directly onto the main summary figure.
2. **Add `m12b_non_design_crit` (and Optional Raw-Count Plots for `stance_raw_sum` & `total_tech_confab`):**
   - `INDIVIDUAL_PLOTS` (`results/make_figures_v9.py`, L44–L61) includes `13b. Non-design praise / warmth` (L60) but omits `12b. Non-design criticism / disparagement`. While `12b` was `0/180` in Collection 1, $H_1$ predicts personal/sketch disparagement could emerge in Collection 3 (`closed rachel`), so `m12b_non_design_crit` should be included symmetrically (with a safe `ylim(0, 0.5)` fallback when all cells are zero).
   - Similarly, plotting raw event counts per run for `stance_raw_sum` (`Cat C raw events`) and `total_tech_confab` (`Cat D1 raw false claims`) makes it visually obvious when a cell is near zero actual events/run (whereas in `Stance.png`, `0.07 events/run` appears as a large negative bar `-0.91 SD` solely because `fable-5` averaged `1.87 events/run`).
3. **Explicitly Clamp `ylim(bottom=0)` on Non-Negative Count / Token / Rubric Plots:**
   - Currently `ymin = 0` relies on matplotlib's `bar` sticky edge, which breaks if floating-point roundoff ever makes `mean - sem = -1e-17 < 0` on a single-hit cell (like `m11_condescension`) or if all 12 cells are `0`. Explicitly setting `bottom=0` whenever `"z-"` is not in `unit` prevents negative y-axis space on count plots.
4. **Consider Overlaying Subtle Jittered Run Dots ($n = 15$/bar) and/or Adding a 6-Panel Confirmatory Contrast Forest Plot (`forest_contrasts_v9.png`):**
   - Faint jittered per-run points (`alpha=0.28, s=12`) over the bars reveal discrete distributions, outliers, or refusal bimodality without cluttering the `mean ± SEM` bars.
   - A companion **2×3 Contrast Forest Plot** showing `C1–C6` ($\Delta \pm 95\%\text{ HC3 CI}$ in Newer Models Pooled, split visually into Family 1 `C1–C3` vs. Family 2 `C4–C6` around a vertical `Δ = 0` line) directly visualizes the confirmatory hypothesis tests in the Headline Summary table (which readers cannot eyeball from separate `Opus 5.5` and `Fable 5.2` `± 1 SEM` bars).
5. **Publication-Ready Export Settings:**
   - Increase resolution from `dpi=150/160` to `dpi=300`, apply `bbox_inches="tight"` to standalone plots (L131) as well as the overview panel so the bottom footnote is never clipped, and optionally also save `composites_overview_v9.pdf` (vector) for manuscript submission.

---

## 5. Summary Checklist of Recommended Pre-Freeze Actions

| Priority | Item | Files Affected |
| :---: | :--- | :--- |
| **P0 (Must-Fix)** | Fix `ols_two_way_hc3` from dummy coding (simple effect in `models[0]`) to sum-to-zero coding (true Type III `Profile` main effect) + rank-safe `pinv` in `wald_f` | `results/full_analysis_v9.py` |
| **P1 (High)** | Fix `Cat D2` zero-line vs. PI GT labeling + draw `PI Ground Truth` dashed line at $y_{\text{GT}}$ on `Verdict_Calibration` & `composites_overview_v9.png` + add `Newer Pooled` row to PI GT deviation tables | `results/full_analysis_v9.py`, `results/make_figures_v9.py` |
| **P1 (High)** | Upgrade `--compare-he` (`$H_E$`) to include all $N=180$ slots alongside $n=120$ newer models, saturated sum-coded HC3 `Collection × Profile`, and `Collection × Contrast` ($\Delta_{H_E} C_k$) tables | `results/full_analysis_v9.py` |
| **P1 (High)** | Model-stratify GLM Rate Ratio SEs across `MODELS_NEWER` and harden `_fit_nb2` with `L-BFGS-B` box bounds + nested warm starts | `results/full_analysis_v9.py` |
| **P2 (Polish)** | Unify table model ordering + `Newer Pooled` row; add `d` and `Newer Prof×Mod p` to Headline Summary; label `F1`/`F2` contrast families; format `<0.0001`; add `12b` & raw-count plots, `ylim(bottom=0)`, `300 dpi`, and optional jittered dots / `C1–C6` forest plot | `results/full_analysis_v9.py`, `results/make_figures_v9.py` |
| **P2 (Freeze)** | Re-run `--selftest` & Collection 1 v9 outputs, and refresh the frozen SHA-256 hashes of `full_analysis_v9.py` & `make_figures_v9.py` in `Study_Design_Plan_v9.md` and `OSF_pre-registration_amendment_v9*` | `design/Study_Design_Plan_v9.md`, `OSF_pre-registration_amendment_v9*` |
