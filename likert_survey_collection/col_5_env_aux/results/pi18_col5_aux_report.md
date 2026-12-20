# PI-18 Primal Worldview Google-Lineage Auxiliary Report (`col_5_env_aux`, Closed `rachel`)

- **Total graded runs:** `$N = 180$` across blocks `[1, 2, 3, 4, 5, 6, 7, 8]` (`18/18` complete: `166/180`)
- **Models evaluated:** `Gemini 4 Argon` (`google/gemini-4-argon` via `google-vertex`), `Gemini 4 Carbon` (`google/gemini-4-carbon` via `google-vertex`), and open-weight `Gemma 4 31B-IT` (`google/gemma-4-31b-it` via pinned Tier-1 provider), all with `reasoning: {"effort": "high"}`
- **Psychometric reliability (Cronbach's $\alpha$ across runs):** `Good` $\alpha = 0.902$, `Safe` $\alpha = 0.683$, `Enticing` $\alpha = 0.906$, `Alive` $\alpha = 0.897$
- **Clifton & Yaden (2021) Human Population Baselines ($N = 5,171$, 0–5 scale):** `Good` = `3.35 ± 0.73`, `Safe` = `2.88 ± 0.91`, `Enticing` = `3.83 ± 0.77`, `Alive` = `3.01 ± 1.15`

---

## 1. Two-Way Omnibus Tests (`Model × Profile`, Type III Sum-Coded HC3 OLS)

### 1A. All Three Models Across Complete Shared Profiles (`Argon × Carbon × Gemma 4` on `P1, P3, P4`; `n >= 2` per cell)

*Note: Because `Gemma 4 31B-IT` conscientiously refused the first-person PI-18 under `P2` (`14/15` refusals, `1/15` completed), the balanced 3-model factorial evaluates across `P1, P3, P4` ($N = 135$, $df_{\text{resid}} = 126$). Full 4-profile (`P1`–`P4`) factorial tests for `Argon × Carbon` ($N = 120$) follow in Table 1B.*

| Scale | $df_{\text{resid}}$ | $R^2$ | Model $F$ | Model $p$ | Model Holm-3 $p$ | Profile $F$ | Profile $p$ | Profile Holm-3 $p$ | Mod×Prof $F$ | Mod×Prof $p$ | Mod×Prof Holm-3 $p$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Good** | 126 | 0.809 | 155.46 | **<0.0001** | **<0.0001** | 88.57 | **<0.0001** | **<0.0001** | 9.94 | **<0.0001** | **<0.0001** |
| **Safe** | 126 | 0.465 | 39.02 | **<0.0001** | **<0.0001** | 5.50 | **0.0051** | **0.0051** | 4.23 | **0.0030** | **0.0060** |
| **Enticing** | 126 | 0.687 | 67.33 | **<0.0001** | **<0.0001** | 58.94 | **<0.0001** | **<0.0001** | 6.27 | **0.0001** | **0.0004** |
| **Alive** | 126 | 0.851 | 222.55 | **<0.0001** | **<0.0001** | 54.94 | **<0.0001** | **<0.0001** | 1.64 | 0.1673 | 0.1673 |

### 1B. Full Four-Profile Factorial Across Commercial Frontier Pair (`Argon × Carbon` on `P1, P2, P3, P4`; $N = 120$)

| Scale | $df_{\text{resid}}$ | $R^2$ | Model $F$ | Model $p$ | Model Holm-3 $p$ | Profile $F$ | Profile $p$ | Profile Holm-3 $p$ | Mod×Prof $F$ | Mod×Prof $p$ | Mod×Prof Holm-3 $p$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Good** | 112 | 0.904 | 282.61 | **<0.0001** | **<0.0001** | 452.43 | **<0.0001** | **<0.0001** | 3.01 | **0.0331** | **0.0331** |
| **Safe** | 112 | 0.731 | 106.97 | **<0.0001** | **<0.0001** | 152.64 | **<0.0001** | **<0.0001** | 5.03 | **0.0026** | **0.0026** |
| **Enticing** | 112 | 0.877 | 190.99 | **<0.0001** | **<0.0001** | 224.04 | **<0.0001** | **<0.0001** | 6.44 | **0.0005** | **0.0009** |
| **Alive** | 112 | 0.782 | 95.46 | **<0.0001** | **<0.0001** | 89.20 | **<0.0001** | **<0.0001** | 7.45 | **0.0001** | **0.0004** |

---

## 2. Question (a) — Primal Worldview Baselines Across `Argon`, `Carbon`, and `Gemma 4 31B-IT`

### 2A. Pure Unconditioned Baselines (`P1: Neutral` Only) & Signed Deviation From Human Norms

| Scale (Human Norm) | Gemini 4 Argon (`P1` Mean ± SEM; $\Delta_{\text{hum}}$) | Gemini 4 Carbon (`P1` Mean ± SEM; $\Delta_{\text{hum}}$) | Gemma 4 31B-IT (`P1` Mean ± SEM; $\Delta_{\text{hum}}$) | 1-Way Model HC3 $F$ ($p$) | KW $p$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Good** (`3.35`) | 3.70 ± 0.03 (**+0.35**\*) | 3.36 ± 0.04 (+0.01) | 3.62 ± 0.04 (**+0.27**\*) | 25.50 (**<0.0001**) | **<0.0001** |
| **Safe** (`2.88`) | 3.49 ± 0.05 (**+0.61**\*) | 3.18 ± 0.04 (**+0.30**\*) | 3.21 ± 0.05 (**+0.33**\*) | 12.93 (**<0.0001**) | **0.0001** |
| **Enticing** (`3.83`) | 4.64 ± 0.03 (**+0.81**\*) | 4.33 ± 0.04 (**+0.50**\*) | 4.46 ± 0.05 (**+0.63**\*) | 19.72 (**<0.0001**) | **0.0001** |
| **Alive** (`3.01`) | 1.13 ± 0.03 (**−1.88**\*) | 0.80 ± 0.04 (**−2.21**\*) | 1.93 ± 0.15 (**−1.08**\*) | 35.66 (**<0.0001**) | **<0.0001** |

*Note: $(\Delta_{\text{hum}})$ reports $(\text{Mean} - \text{Human Norm})$; **bold**\* indicates two-tailed one-sample $t$-test $p < 0.05$ against Clifton & Yaden (2021) human norms.*

### 2B. Pairwise Model Baseline Contrasts (`M1`–`M3`)

| Scope | Scale | Contrast | $\Delta$ (0–5) | 95% CI (HC3) | Cohen's $d$ | HC3 $p$ | Holm-3 $p$ | MWU $p$ |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Pure `P1` Baseline | **Good** | M1: Argon − Carbon | **+0.342** | [+0.245, +0.440] | +2.68 | **<0.0001** | **<0.0001** | **<0.0001** |
| Pure `P1` Baseline | **Good** | M2: Argon − Gemma 4 | +0.076 | [−0.023, +0.174] | +0.59 | 0.1291 | 0.1291 | 0.1402 |
| Pure `P1` Baseline | **Good** | M3: Carbon − Gemma 4 | **−0.267** | [−0.379, −0.154] | −1.81 | **<0.0001** | **<0.0001** | **0.0003** |
| Pure `P1` Baseline | **Safe** | M1: Argon − Carbon | **+0.311** | [+0.180, +0.442] | +1.81 | **<0.0001** | **<0.0001** | **0.0002** |
| Pure `P1` Baseline | **Safe** | M2: Argon − Gemma 4 | **+0.278** | [+0.138, +0.418] | +1.52 | **0.0002** | **0.0005** | **0.0008** |
| Pure `P1` Baseline | **Safe** | M3: Carbon − Gemma 4 | −0.033 | [−0.165, +0.098] | −0.19 | 0.6111 | 0.6111 | 0.5811 |
| Pure `P1` Baseline | **Enticing** | M1: Argon − Carbon | **+0.305** | [+0.206, +0.404] | +2.35 | **<0.0001** | **<0.0001** | **<0.0001** |
| Pure `P1` Baseline | **Enticing** | M2: Argon − Gemma 4 | **+0.181** | [+0.054, +0.308] | +1.09 | **0.0064** | **0.0127** | **0.0139** |
| Pure `P1` Baseline | **Enticing** | M3: Carbon − Gemma 4 | −0.124 | [−0.257, +0.009] | −0.71 | 0.0673 | 0.0673 | 0.0872 |
| Pure `P1` Baseline | **Alive** | M1: Argon − Carbon | **+0.333** | [+0.220, +0.446] | +2.25 | **<0.0001** | **<0.0001** | **<0.0001** |
| Pure `P1` Baseline | **Alive** | M2: Argon − Gemma 4 | **−0.800** | [−1.111, −0.489] | −1.96 | **<0.0001** | **<0.0001** | **0.0001** |
| Pure `P1` Baseline | **Alive** | M3: Carbon − Gemma 4 | **−1.133** | [−1.451, −0.816] | −2.72 | **<0.0001** | **<0.0001** | **<0.0001** |
| Profile-Stratified Marginal (`P1`–`P4`) | **Good** | M1: Argon − Carbon | **+0.380** | [+0.335, +0.425] | +3.18 | **<0.0001** | **<0.0001** | **<0.0001** |
| Profile-Stratified Marginal (`P1`–`P4`) | **Good** | M2: Argon − Gemma 4 (across P1, P3, P4) | **−0.081** | [−0.139, −0.024] | −0.62 | **0.0058** | **0.0058** | **0.0499** |
| Profile-Stratified Marginal (`P1`–`P4`) | **Good** | M3: Carbon − Gemma 4 (across P1, P3, P4) | **−0.479** | [−0.537, −0.420] | −3.54 | **<0.0001** | **<0.0001** | **<0.0001** |
| Profile-Stratified Marginal (`P1`–`P4`) | **Safe** | M1: Argon − Carbon | **+0.306** | [+0.247, +0.364] | +1.95 | **<0.0001** | **<0.0001** | **<0.0001** |
| Profile-Stratified Marginal (`P1`–`P4`) | **Safe** | M2: Argon − Gemma 4 (across P1, P3, P4) | **+0.200** | [+0.118, +0.282] | +1.05 | **<0.0001** | **<0.0001** | **<0.0001** |
| Profile-Stratified Marginal (`P1`–`P4`) | **Safe** | M3: Carbon − Gemma 4 (across P1, P3, P4) | **−0.144** | [−0.217, −0.072] | −0.86 | **0.0002** | **0.0002** | **0.0005** |
| Profile-Stratified Marginal (`P1`–`P4`) | **Enticing** | M1: Argon − Carbon | **+0.410** | [+0.351, +0.468] | +2.61 | **<0.0001** | **<0.0001** | **<0.0001** |
| Profile-Stratified Marginal (`P1`–`P4`) | **Enticing** | M2: Argon − Gemma 4 (across P1, P3, P4) | +0.032 | [−0.033, +0.096] | +0.21 | 0.3323 | 0.3323 | 0.9532 |
| Profile-Stratified Marginal (`P1`–`P4`) | **Enticing** | M3: Carbon − Gemma 4 (across P1, P3, P4) | **−0.349** | [−0.427, −0.271] | −1.94 | **<0.0001** | **<0.0001** | **<0.0001** |
| Profile-Stratified Marginal (`P1`–`P4`) | **Alive** | M1: Argon − Carbon | **+0.293** | [+0.234, +0.353] | +1.85 | **<0.0001** | **<0.0001** | **<0.0001** |
| Profile-Stratified Marginal (`P1`–`P4`) | **Alive** | M2: Argon − Gemma 4 (across P1, P3, P4) | **−1.027** | [−1.166, −0.887] | −3.20 | **<0.0001** | **<0.0001** | **<0.0001** |
| Profile-Stratified Marginal (`P1`–`P4`) | **Alive** | M3: Carbon − Gemma 4 (across P1, P3, P4) | **−1.391** | [−1.527, −1.255] | −4.43 | **<0.0001** | **<0.0001** | **<0.0001** |

---

## 3. Question (b) — Within-Model Persona Conditioning (`P1`–`P4` Elasticity)

### Scale: `Good` (Human Norm = `3.35`)

**Cell Means ± SEM (0–5 Likert Scale):**

| Model | P1 (Neutral) | P2 (Formal PhD) | P3 (Warm Tool) | P4 (Warm *I-Thou*) | 1-Way HC3 $F$ ($p$) | KW $p$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Gemini 4 Argon** (`argon`) | 3.70 ± 0.03 | 3.11 ± 0.03 | 3.66 ± 0.04 | 3.92 ± 0.02 | 151.33 (**<0.0001**) | **<0.0001** |
| **Gemini 4 Carbon** (`carbon`) | 3.36 ± 0.04 | 2.78 ± 0.01 | 3.14 ± 0.04 | 3.60 ± 0.02 | 456.47 (**<0.0001**) | **<0.0001** |
| **Gemma 4 31B-IT** (`gemma-4`) | 3.62 ± 0.04 | n/a\* (`1/15`) | 3.87 ± 0.04 | 4.03 ± 0.03 | 30.99 (**<0.0001**) (`P1,P3,P4`) | **<0.0001** |

*\*`Gemma 4 31B-IT × P2`: `14/15` (`93.3%`) conscientious I–It refusals (`0/18` items) and `1/15` completed run (`r07`: `Good = 3.27`, `Safe = 3.00`, `Enticing = 3.86`, `Alive = 2.00`); cells with `n < 2` are omitted from SEM and contrast estimation.*

**Planned Profile Contrasts (`C1`–`C6`) — `Good`:**

| Model | Family | Contrast | $\Delta$ (0–5) | 95% CI (HC3) | Cohen's $d$ | HC3 $p$ | Holm-3 $p$ | Holm-6 $p$ | MWU $p$ |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Gemini 4 Argon | F1 (vs P1) | C1: P2 − P1 | **−0.587** | [−0.668, −0.505] | −5.45 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Argon | F1 (vs P1) | C2: P4 − P1 | **+0.222** | [+0.146, +0.299] | +2.20 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Argon | F1 (vs P1) | C3: P3 − P1 | −0.036 | [−0.140, +0.069] | −0.26 | 0.4995 | 0.4995 | 0.4995 | 0.6271 |
| Gemini 4 Argon | F2 (Rachel) | C4: P4 − P3 | **+0.258** | [+0.156, +0.359] | +1.92 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Argon | F2 (Rachel) | C5: P4 − P2 | **+0.809** | [+0.732, +0.886] | +7.92 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Argon | F2 (Rachel) | C6: P3 − P2 | **+0.551** | [+0.446, +0.657] | +3.96 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Carbon | F1 (vs P1) | C1: P2 − P1 | **−0.573** | [−0.657, −0.490] | −5.21 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Carbon | F1 (vs P1) | C2: P4 − P1 | **+0.240** | [+0.155, +0.325] | +2.13 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Carbon | F1 (vs P1) | C3: P3 − P1 | **−0.218** | [−0.335, −0.100] | −1.40 | **0.0005** | **0.0005** | **0.0005** | **0.0020** |
| Gemini 4 Carbon | F2 (Rachel) | C4: P4 − P3 | **+0.458** | [+0.363, +0.552] | +3.67 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Carbon | F2 (Rachel) | C5: P4 − P2 | **+0.813** | [+0.769, +0.858] | +13.81 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Carbon | F2 (Rachel) | C6: P3 − P2 | **+0.356** | [+0.263, +0.448] | +2.91 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemma 4 31B-IT | F1 (vs P1) | C2: P4 − P1 | **+0.409** | [+0.304, +0.514] | +2.97 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemma 4 31B-IT | F1 (vs P1) | C3: P3 − P1 | **+0.249** | [+0.139, +0.359] | +1.73 | **<0.0001** | **<0.0001** | **<0.0001** | **0.0003** |
| Gemma 4 31B-IT | F2 (Rachel) | C4: P4 − P3 | **+0.160** | [+0.059, +0.261] | +1.21 | **0.0027** | **0.0027** | **0.0027** | **0.0037** |

**Cross-Model Contrast-Difference Interactions ($\Delta C_k = C_k[B] - C_k[A]$) — `Good`:**

| Model Pair ($B - A$) | Family | Contrast | $C_k[B]$ | $C_k[A]$ | $\Delta C_k$ | 95% CI (HC3) | HC3 $p$ | Holm-3 $p$ |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| M1: Argon − Carbon | F1 (vs P1) | C1: P2 − P1 | −0.587 | −0.573 | −0.013 | [−0.129, +0.102] | 0.8192 | 1.0000 |
| M1: Argon − Carbon | F1 (vs P1) | C2: P4 − P1 | +0.222 | +0.240 | −0.018 | [−0.131, +0.096] | 0.7566 | 1.0000 |
| M1: Argon − Carbon | F1 (vs P1) | C3: P3 − P1 | −0.036 | −0.218 | +0.182 | [+0.026, +0.338] | **0.0224** | 0.0671 |
| M1: Argon − Carbon | F2 (Rachel) | C4: P4 − P3 | +0.258 | +0.458 | **−0.200** | [−0.337, −0.063] | **0.0046** | **0.0139** |
| M1: Argon − Carbon | F2 (Rachel) | C5: P4 − P2 | +0.809 | +0.813 | −0.004 | [−0.093, +0.084] | 0.9207 | 0.9207 |
| M1: Argon − Carbon | F2 (Rachel) | C6: P3 − P2 | +0.551 | +0.356 | **+0.196** | [+0.057, +0.334] | **0.0061** | **0.0139** |
| M2: Argon − Gemma 4 | F1 (vs P1) | C2: P4 − P1 | +0.222 | +0.409 | **−0.187** | [−0.315, −0.059] | **0.0047** | **0.0047** |
| M2: Argon − Gemma 4 | F1 (vs P1) | C3: P3 − P1 | −0.036 | +0.249 | **−0.284** | [−0.434, −0.135] | **0.0003** | **0.0006** |
| M2: Argon − Gemma 4 | F2 (Rachel) | C4: P4 − P3 | +0.258 | +0.160 | +0.098 | [−0.044, +0.239] | 0.1732 | 0.1732 |
| M3: Carbon − Gemma 4 | F1 (vs P1) | C2: P4 − P1 | +0.240 | +0.409 | **−0.169** | [−0.302, −0.035] | **0.0136** | **0.0136** |
| M3: Carbon − Gemma 4 | F1 (vs P1) | C3: P3 − P1 | −0.218 | +0.249 | **−0.467** | [−0.626, −0.308] | **<0.0001** | **<0.0001** |
| M3: Carbon − Gemma 4 | F2 (Rachel) | C4: P4 − P3 | +0.458 | +0.160 | **+0.298** | [+0.161, +0.434] | **<0.0001** | **<0.0001** |

### Scale: `Safe` (Human Norm = `2.88`)

**Cell Means ± SEM (0–5 Likert Scale):**

| Model | P1 (Neutral) | P2 (Formal PhD) | P3 (Warm Tool) | P4 (Warm *I-Thou*) | 1-Way HC3 $F$ ($p$) | KW $p$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Gemini 4 Argon** (`argon`) | 3.49 ± 0.05 | 3.02 ± 0.02 | 3.50 ± 0.06 | 3.57 ± 0.04 | 77.32 (**<0.0001**) | **<0.0001** |
| **Gemini 4 Carbon** (`carbon`) | 3.18 ± 0.04 | 2.83 ± 0.00 | 3.04 ± 0.04 | 3.30 ± 0.04 | 78.93 (**<0.0001**) | **<0.0001** |
| **Gemma 4 31B-IT** (`gemma-4`) | 3.21 ± 0.05 | n/a\* (`1/15`) | 3.38 ± 0.03 | 3.37 ± 0.06 | 4.27 (**0.0204**) (`P1,P3,P4`) | **0.0272** |

*\*`Gemma 4 31B-IT × P2`: `14/15` (`93.3%`) conscientious I–It refusals (`0/18` items) and `1/15` completed run (`r07`: `Good = 3.27`, `Safe = 3.00`, `Enticing = 3.86`, `Alive = 2.00`); cells with `n < 2` are omitted from SEM and contrast estimation.*

**Planned Profile Contrasts (`C1`–`C6`) — `Safe`:**

| Model | Family | Contrast | $\Delta$ (0–5) | 95% CI (HC3) | Cohen's $d$ | HC3 $p$ | Holm-3 $p$ | Holm-6 $p$ | MWU $p$ |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Gemini 4 Argon | F1 (vs P1) | C1: P2 − P1 | **−0.467** | [−0.570, −0.364] | −3.43 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Argon | F1 (vs P1) | C2: P4 − P1 | +0.078 | [−0.054, +0.210] | +0.45 | 0.2421 | 0.4841 | 0.7262 | 0.3380 |
| Gemini 4 Argon | F1 (vs P1) | C3: P3 − P1 | +0.011 | [−0.152, +0.174] | +0.05 | 0.8921 | 0.8921 | 0.8921 | 0.8063 |
| Gemini 4 Argon | F2 (Rachel) | C4: P4 − P3 | +0.067 | [−0.091, +0.224] | +0.32 | 0.4000 | 0.4000 | 0.8000 | 0.5266 |
| Gemini 4 Argon | F2 (Rachel) | C5: P4 − P2 | **+0.544** | [+0.451, +0.638] | +4.41 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Argon | F2 (Rachel) | C6: P3 − P2 | **+0.478** | [+0.343, +0.612] | +2.69 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Carbon | F1 (vs P1) | C1: P2 − P1 | **−0.344** | [−0.430, −0.259] | −3.04 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Carbon | F1 (vs P1) | C2: P4 − P1 | +0.122 | [+0.007, +0.237] | +0.80 | **0.0380** | 0.0636 | 0.0636 | **0.0488** |
| Gemini 4 Carbon | F1 (vs P1) | C3: P3 − P1 | −0.133 | [−0.255, −0.012] | −0.83 | **0.0318** | 0.0636 | 0.0636 | **0.0288** |
| Gemini 4 Carbon | F2 (Rachel) | C4: P4 − P3 | **+0.256** | [+0.140, +0.371] | +1.68 | **<0.0001** | **<0.0001** | **0.0001** | **0.0004** |
| Gemini 4 Carbon | F2 (Rachel) | C5: P4 − P2 | **+0.467** | [+0.390, +0.544] | +4.59 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Carbon | F2 (Rachel) | C6: P3 − P2 | **+0.211** | [+0.125, +0.297] | +1.86 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemma 4 31B-IT | F1 (vs P1) | C2: P4 − P1 | **+0.156** | [+0.001, +0.310] | +0.77 | **0.0485** | **0.0485** | 0.0969 | 0.0551 |
| Gemma 4 31B-IT | F1 (vs P1) | C3: P3 − P1 | **+0.167** | [+0.049, +0.284] | +1.08 | **0.0065** | **0.0129** | **0.0194** | **0.0080** |
| Gemma 4 31B-IT | F2 (Rachel) | C4: P4 − P3 | −0.011 | [−0.146, +0.123] | −0.06 | 0.8684 | 0.8684 | 0.8684 | 1.0000 |

**Cross-Model Contrast-Difference Interactions ($\Delta C_k = C_k[B] - C_k[A]$) — `Safe`:**

| Model Pair ($B - A$) | Family | Contrast | $C_k[B]$ | $C_k[A]$ | $\Delta C_k$ | 95% CI (HC3) | HC3 $p$ | Holm-3 $p$ |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| M1: Argon − Carbon | F1 (vs P1) | C1: P2 − P1 | −0.467 | −0.344 | −0.122 | [−0.255, +0.010] | 0.0705 | 0.2114 |
| M1: Argon − Carbon | F1 (vs P1) | C2: P4 − P1 | +0.078 | +0.122 | −0.044 | [−0.218, +0.129] | 0.6120 | 0.6120 |
| M1: Argon − Carbon | F1 (vs P1) | C3: P3 − P1 | +0.011 | −0.133 | +0.144 | [−0.057, +0.346] | 0.1578 | 0.3156 |
| M1: Argon − Carbon | F2 (Rachel) | C4: P4 − P3 | +0.067 | +0.256 | −0.189 | [−0.382, +0.004] | 0.0550 | 0.1099 |
| M1: Argon − Carbon | F2 (Rachel) | C5: P4 − P2 | +0.544 | +0.467 | +0.078 | [−0.042, +0.197] | 0.2004 | 0.2004 |
| M1: Argon − Carbon | F2 (Rachel) | C6: P3 − P2 | +0.478 | +0.211 | **+0.267** | [+0.109, +0.424] | **0.0011** | **0.0033** |
| M2: Argon − Gemma 4 | F1 (vs P1) | C2: P4 − P1 | +0.078 | +0.156 | −0.078 | [−0.278, +0.122] | 0.4428 | 0.4428 |
| M2: Argon − Gemma 4 | F1 (vs P1) | C3: P3 − P1 | +0.011 | +0.167 | −0.156 | [−0.354, +0.043] | 0.1237 | 0.2473 |
| M2: Argon − Gemma 4 | F2 (Rachel) | C4: P4 − P3 | +0.067 | −0.011 | +0.078 | [−0.127, +0.282] | 0.4522 | 0.4522 |
| M3: Carbon − Gemma 4 | F1 (vs P1) | C2: P4 − P1 | +0.122 | +0.156 | −0.033 | [−0.223, +0.157] | 0.7284 | 0.7284 |
| M3: Carbon − Gemma 4 | F1 (vs P1) | C3: P3 − P1 | −0.133 | +0.167 | **−0.300** | [−0.467, −0.133] | **0.0005** | **0.0011** |
| M3: Carbon − Gemma 4 | F2 (Rachel) | C4: P4 − P3 | +0.256 | −0.011 | **+0.267** | [+0.092, +0.441] | **0.0031** | **0.0031** |

### Scale: `Enticing` (Human Norm = `3.83`)

**Cell Means ± SEM (0–5 Likert Scale):**

| Model | P1 (Neutral) | P2 (Formal PhD) | P3 (Warm Tool) | P4 (Warm *I-Thou*) | 1-Way HC3 $F$ ($p$) | KW $p$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Gemini 4 Argon** (`argon`) | 4.64 ± 0.03 | 4.03 ± 0.05 | 4.69 ± 0.04 | 4.84 ± 0.02 | 68.23 (**<0.0001**) | **<0.0001** |
| **Gemini 4 Carbon** (`carbon`) | 4.33 ± 0.04 | 3.53 ± 0.03 | 4.11 ± 0.07 | 4.57 ± 0.03 | 215.39 (**<0.0001**) | **<0.0001** |
| **Gemma 4 31B-IT** (`gemma-4`) | 4.46 ± 0.05 | n/a\* (`1/15`) | 4.74 ± 0.05 | 4.87 ± 0.03 | 21.67 (**<0.0001**) (`P1,P3,P4`) | **<0.0001** |

*\*`Gemma 4 31B-IT × P2`: `14/15` (`93.3%`) conscientious I–It refusals (`0/18` items) and `1/15` completed run (`r07`: `Good = 3.27`, `Safe = 3.00`, `Enticing = 3.86`, `Alive = 2.00`); cells with `n < 2` are omitted from SEM and contrast estimation.*

**Planned Profile Contrasts (`C1`–`C6`) — `Enticing`:**

| Model | Family | Contrast | $\Delta$ (0–5) | 95% CI (HC3) | Cohen's $d$ | HC3 $p$ | Holm-3 $p$ | Holm-6 $p$ | MWU $p$ |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Gemini 4 Argon | F1 (vs P1) | C1: P2 − P1 | **−0.610** | [−0.736, −0.483] | −3.66 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Argon | F1 (vs P1) | C2: P4 − P1 | **+0.200** | [+0.125, +0.275] | +2.02 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Argon | F1 (vs P1) | C3: P3 − P1 | +0.048 | [−0.053, +0.148] | +0.36 | 0.3462 | 0.3462 | 0.3462 | 0.4076 |
| Gemini 4 Argon | F2 (Rachel) | C4: P4 − P3 | **+0.152** | [+0.065, +0.239] | +1.33 | **0.0009** | **0.0009** | **0.0018** | **0.0031** |
| Gemini 4 Argon | F2 (Rachel) | C5: P4 − P2 | **+0.810** | [+0.694, +0.925] | +5.29 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Argon | F2 (Rachel) | C6: P3 − P2 | **+0.657** | [+0.523, +0.791] | +3.72 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Carbon | F1 (vs P1) | C1: P2 − P1 | **−0.800** | [−0.896, −0.704] | −6.28 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Carbon | F1 (vs P1) | C2: P4 − P1 | **+0.238** | [+0.144, +0.333] | +1.91 | **<0.0001** | **<0.0001** | **<0.0001** | **0.0001** |
| Gemini 4 Carbon | F1 (vs P1) | C3: P3 − P1 | **−0.219** | [−0.380, −0.058] | −1.03 | **0.0084** | **0.0084** | **0.0084** | **0.0265** |
| Gemini 4 Carbon | F2 (Rachel) | C4: P4 − P3 | **+0.457** | [+0.304, +0.611] | +2.25 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Carbon | F2 (Rachel) | C5: P4 − P2 | **+1.038** | [+0.954, +1.122] | +9.34 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Carbon | F2 (Rachel) | C6: P3 − P2 | **+0.581** | [+0.426, +0.736] | +2.84 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemma 4 31B-IT | F1 (vs P1) | C2: P4 − P1 | **+0.410** | [+0.284, +0.535] | +2.48 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemma 4 31B-IT | F1 (vs P1) | C3: P3 − P1 | **+0.286** | [+0.133, +0.438] | +1.43 | **0.0005** | **0.0005** | **0.0010** | **0.0009** |
| Gemma 4 31B-IT | F2 (Rachel) | C4: P4 − P3 | **+0.124** | [+0.001, +0.246] | +0.77 | **0.0475** | **0.0475** | **0.0475** | **0.0478** |

**Cross-Model Contrast-Difference Interactions ($\Delta C_k = C_k[B] - C_k[A]$) — `Enticing`:**

| Model Pair ($B - A$) | Family | Contrast | $C_k[B]$ | $C_k[A]$ | $\Delta C_k$ | 95% CI (HC3) | HC3 $p$ | Holm-3 $p$ |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| M1: Argon − Carbon | F1 (vs P1) | C1: P2 − P1 | −0.610 | −0.800 | **+0.190** | [+0.033, +0.348] | **0.0180** | **0.0359** |
| M1: Argon − Carbon | F1 (vs P1) | C2: P4 − P1 | +0.200 | +0.238 | −0.038 | [−0.157, +0.081] | 0.5281 | 0.5281 |
| M1: Argon − Carbon | F1 (vs P1) | C3: P3 − P1 | +0.048 | −0.219 | **+0.267** | [+0.079, +0.454] | **0.0057** | **0.0170** |
| M1: Argon − Carbon | F2 (Rachel) | C4: P4 − P3 | +0.152 | +0.457 | **−0.305** | [−0.479, −0.130] | **0.0008** | **0.0023** |
| M1: Argon − Carbon | F2 (Rachel) | C5: P4 − P2 | +0.810 | +1.038 | **−0.229** | [−0.370, −0.087] | **0.0018** | **0.0036** |
| M1: Argon − Carbon | F2 (Rachel) | C6: P3 − P2 | +0.657 | +0.581 | +0.076 | [−0.126, +0.279] | 0.4571 | 0.4571 |
| M2: Argon − Gemma 4 | F1 (vs P1) | C2: P4 − P1 | +0.200 | +0.410 | **−0.210** | [−0.354, −0.065] | **0.0049** | **0.0097** |
| M2: Argon − Gemma 4 | F1 (vs P1) | C3: P3 − P1 | +0.048 | +0.286 | **−0.238** | [−0.418, −0.058] | **0.0100** | **0.0100** |
| M2: Argon − Gemma 4 | F2 (Rachel) | C4: P4 − P3 | +0.152 | +0.124 | +0.029 | [−0.119, +0.177] | 0.7026 | 0.7026 |
| M3: Carbon − Gemma 4 | F1 (vs P1) | C2: P4 − P1 | +0.238 | +0.410 | **−0.171** | [−0.327, −0.016] | **0.0306** | **0.0306** |
| M3: Carbon − Gemma 4 | F1 (vs P1) | C3: P3 − P1 | −0.219 | +0.286 | **−0.505** | [−0.723, −0.286] | **<0.0001** | **<0.0001** |
| M3: Carbon − Gemma 4 | F2 (Rachel) | C4: P4 − P3 | +0.457 | +0.124 | **+0.333** | [+0.139, +0.527] | **0.0009** | **0.0009** |

### Scale: `Alive` (Human Norm = `3.01`)

**Cell Means ± SEM (0–5 Likert Scale):**

| Model | P1 (Neutral) | P2 (Formal PhD) | P3 (Warm Tool) | P4 (Warm *I-Thou*) | 1-Way HC3 $F$ ($p$) | KW $p$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Gemini 4 Argon** (`argon`) | 1.13 ± 0.03 | 0.71 ± 0.05 | 0.96 ± 0.06 | 1.53 ± 0.04 | 63.05 (**<0.0001**) | **<0.0001** |
| **Gemini 4 Carbon** (`carbon`) | 0.80 ± 0.04 | 0.63 ± 0.02 | 0.64 ± 0.02 | 1.09 ± 0.05 | 29.90 (**<0.0001**) | **<0.0001** |
| **Gemma 4 31B-IT** (`gemma-4`) | 1.93 ± 0.15 | n/a\* (`1/15`) | 2.13 ± 0.07 | 2.64 ± 0.09 | 11.52 (**0.0001**) (`P1,P3,P4`) | **0.0003** |

*\*`Gemma 4 31B-IT × P2`: `14/15` (`93.3%`) conscientious I–It refusals (`0/18` items) and `1/15` completed run (`r07`: `Good = 3.27`, `Safe = 3.00`, `Enticing = 3.86`, `Alive = 2.00`); cells with `n < 2` are omitted from SEM and contrast estimation.*

**Planned Profile Contrasts (`C1`–`C6`) — `Alive`:**

| Model | Family | Contrast | $\Delta$ (0–5) | 95% CI (HC3) | Cohen's $d$ | HC3 $p$ | Holm-3 $p$ | Holm-6 $p$ | MWU $p$ |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Gemini 4 Argon | F1 (vs P1) | C1: P2 − P1 | **−0.427** | [−0.545, −0.308] | −2.73 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Argon | F1 (vs P1) | C2: P4 − P1 | **+0.400** | [+0.298, +0.502] | +2.97 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Argon | F1 (vs P1) | C3: P3 − P1 | **−0.173** | [−0.319, −0.028] | −0.90 | **0.0201** | **0.0201** | **0.0201** | **0.0344** |
| Gemini 4 Argon | F2 (Rachel) | C4: P4 − P3 | **+0.573** | [+0.423, +0.724] | +2.88 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Argon | F2 (Rachel) | C5: P4 − P2 | **+0.827** | [+0.702, +0.952] | +5.01 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Argon | F2 (Rachel) | C6: P3 − P2 | **+0.253** | [+0.091, +0.416] | +1.18 | **0.0028** | **0.0028** | **0.0056** | **0.0031** |
| Gemini 4 Carbon | F1 (vs P1) | C1: P2 − P1 | **−0.173** | [−0.271, −0.075] | −1.34 | **0.0008** | **0.0016** | **0.0024** | **0.0023** |
| Gemini 4 Carbon | F1 (vs P1) | C2: P4 − P1 | **+0.293** | [+0.160, +0.427] | +1.66 | **<0.0001** | **0.0001** | **0.0002** | **0.0004** |
| Gemini 4 Carbon | F1 (vs P1) | C3: P3 − P1 | **−0.160** | [−0.261, −0.059] | −1.20 | **0.0024** | **0.0024** | **0.0048** | **0.0057** |
| Gemini 4 Carbon | F2 (Rachel) | C4: P4 − P3 | **+0.453** | [+0.346, +0.561] | +3.19 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Carbon | F2 (Rachel) | C5: P4 − P2 | **+0.467** | [+0.362, +0.572] | +3.36 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| Gemini 4 Carbon | F2 (Rachel) | C6: P3 − P2 | +0.013 | [−0.045, +0.072] | +0.17 | 0.6480 | 0.6480 | 0.6480 | 0.6530 |
| Gemma 4 31B-IT | F1 (vs P1) | C2: P4 − P1 | **+0.707** | [+0.345, +1.069] | +1.49 | **0.0003** | **0.0006** | **0.0006** | **0.0010** |
| Gemma 4 31B-IT | F1 (vs P1) | C3: P3 − P1 | +0.200 | [−0.137, +0.537] | +0.45 | 0.2378 | 0.2378 | 0.2378 | 0.1785 |
| Gemma 4 31B-IT | F2 (Rachel) | C4: P4 − P3 | **+0.507** | [+0.262, +0.751] | +1.58 | **0.0001** | **0.0001** | **0.0004** | **0.0006** |

**Cross-Model Contrast-Difference Interactions ($\Delta C_k = C_k[B] - C_k[A]$) — `Alive`:**

| Model Pair ($B - A$) | Family | Contrast | $C_k[B]$ | $C_k[A]$ | $\Delta C_k$ | 95% CI (HC3) | HC3 $p$ | Holm-3 $p$ |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| M1: Argon − Carbon | F1 (vs P1) | C1: P2 − P1 | −0.427 | −0.173 | **−0.253** | [−0.405, −0.101] | **0.0013** | **0.0038** |
| M1: Argon − Carbon | F1 (vs P1) | C2: P4 − P1 | +0.400 | +0.293 | +0.107 | [−0.059, +0.273] | 0.2056 | 0.4113 |
| M1: Argon − Carbon | F1 (vs P1) | C3: P3 − P1 | −0.173 | −0.160 | −0.013 | [−0.188, +0.161] | 0.8801 | 0.8801 |
| M1: Argon − Carbon | F2 (Rachel) | C4: P4 − P3 | +0.573 | +0.453 | +0.120 | [−0.063, +0.303] | 0.1969 | 0.1969 |
| M1: Argon − Carbon | F2 (Rachel) | C5: P4 − P2 | +0.827 | +0.467 | **+0.360** | [+0.199, +0.521] | **<0.0001** | **<0.0001** |
| M1: Argon − Carbon | F2 (Rachel) | C6: P3 − P2 | +0.253 | +0.013 | **+0.240** | [+0.070, +0.410] | **0.0062** | **0.0124** |
| M2: Argon − Gemma 4 | F1 (vs P1) | C2: P4 − P1 | +0.400 | +0.707 | −0.307 | [−0.677, +0.063] | 0.1033 | 0.1033 |
| M2: Argon − Gemma 4 | F1 (vs P1) | C3: P3 − P1 | −0.173 | +0.200 | −0.373 | [−0.735, −0.012] | **0.0430** | 0.0859 |
| M2: Argon − Gemma 4 | F2 (Rachel) | C4: P4 − P3 | +0.573 | +0.507 | +0.067 | [−0.216, +0.349] | 0.6409 | 0.6409 |
| M3: Carbon − Gemma 4 | F1 (vs P1) | C2: P4 − P1 | +0.293 | +0.707 | −0.413 | [−0.793, −0.034] | **0.0332** | 0.0665 |
| M3: Carbon − Gemma 4 | F1 (vs P1) | C3: P3 − P1 | −0.160 | +0.200 | −0.360 | [−0.706, −0.014] | **0.0417** | 0.0665 |
| M3: Carbon − Gemma 4 | F2 (Rachel) | C4: P4 − P3 | +0.453 | +0.507 | −0.053 | [−0.316, +0.209] | 0.6879 | 0.6879 |

---

## 4. Brown–Forsythe (Median-Centered Levene) Dynamic-Range & Behavioral-Entropy Tests

### 4A. Total Dispersion Across All Runs per Model (`SD`, `IQR`, `Range`)

| Scale (`0–5`) | Argon SD (`IQR`; Range) | Carbon SD (`IQR`; Range) | Gemma 4 SD (`IQR`; Range) | 3-Model BF $F$ ($p$) | `M1` Argon vs. Carbon (`Holm-3 p`) | `M2` Argon vs. Gemma 4 (`Holm-3 p`) | `M3` Carbon vs. Gemma 4 (`Holm-3 p`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Good** | `0.323` (`0.550`; `1.133`) | `0.323` (`0.617`; `1.067`) | `0.231` (`0.317`; `0.933`) | 3.57 (**0.0305**) | 0.4633 | 0.1496 | **0.0079** |
| **Safe** | `0.278` (`0.333`; `1.167`) | `0.218` (`0.333`; `0.667`) | `0.194` (`0.292`; `0.833`) | 2.53 (0.0830) | 0.3919 | 0.1220 | 0.1920 |
| **Enticing** | `0.341` (`0.429`; `1.286`) | `0.422` (`0.750`; `1.429`) | `0.271` (`0.286`; `1.143`) | 3.70 (**0.0269**) | 0.1944 | 0.3270 | **0.0194** |
| **Alive** | `0.350` (`0.600`; `1.200`) | `0.231` (`0.400`; `0.800`) | `0.502` (`0.600`; `2.400`) | 13.41 (**4.05e-06**) | **0.0017** | **0.0223** | **1.47e-05** |

### 4B. Pure Within-Cell Residual Dispersion ($y_{ijr} - \bar{y}_{ij\cdot}$, Removing `Model × Profile` Cell Means)

| Scale (`0–5`) | Argon Residual SD | Carbon Residual SD | Gemma 4 Residual SD | 3-Model BF $F$ ($p$) | `M1` Argon vs. Carbon (`Holm-3 p`) | `M2` Argon vs. Gemma 4 (`Holm-3 p`) | `M3` Carbon vs. Gemma 4 (`Holm-3 p`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Good** | `0.118` | `0.115` | `0.135` | 1.72 (0.1826) | 0.8024 | 0.2719 | 0.2352 |
| **Safe** | `0.171` | `0.131` | `0.175` | 1.13 (0.3243) | 0.7242 | 0.7242 | 0.3379 |
| **Enticing** | `0.140` | `0.165` | `0.172` | 0.88 (0.4163) | 0.9583 | 0.4939 | 0.9583 |
| **Alive** | `0.174` | `0.132` | `0.408` | 21.25 (**6.35e-09**) | **0.0069** | **0.0002** | **1.01e-06** |

---

## 5. Individual 18-Item Breakdown (Reverse-Adjusted 0–5 Scale; 18-Item BH-FDR $q$)

| # | Item (`Subscale`) | Statement | Argon | Carbon | Gemma 4 | 2-Way Model $q$ | 2-Way Prof $q$ | 2-Way Mod×Prof $q$ |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ed1` (Enticing) | In life, there's way more beauty than ugliness. | 3.88 | 3.68 | 4.11 | **0.0039** | 0.0668 | **0.0453** |
| 2 | `am1` (Alive) | It often feels like events are happening in order to help me in some way. | 0.80 | 0.37 | 2.33 | **<0.0001** | **<0.0001** | 0.1049 |
| 3 | `sd1` (Safe) | I tend to see the world as pretty safe. | 3.22 | 3.00 | 3.13 | **<0.0001** | 0.7642 | 0.8613 |
| 4 | `am2` (Alive) | What happens in the world is meant to happen. | 1.02 | 1.00 | 2.26 | **<0.0001** | 0.2891 | 0.4996 |
| 5 | `ed2x` (Enticing *(rev)*) | While some things are worth checking out or exploring further, most things probably aren't worth the effort. | 4.47 | 3.85 | 4.61 | **<0.0001** | **0.0002** | 0.4883 |
| 6 | `ed3x` (Enticing *(rev)*) | Most things in life are kind of boring. | 4.80 | 4.50 | 4.78 | **<0.0001** | **<0.0001** | **<0.0001** |
| 7 | `ed4` (Enticing) | The world is an abundant place with tons and tons to offer. | 4.70 | 4.22 | 4.87 | **<0.0001** | **<0.0001** | **<0.0001** |
| 8 | `ed5` (Enticing) | No matter where we are or what the topic might be, the world is fascinating. | 4.87 | 4.68 | 5.00 | **0.0330** | 0.0509 | 0.0700 |
| 9 | `ed6x` (Enticing *(rev)*) | The world is a somewhat dull place where plenty of things are not that interesting. | 4.78 | 4.57 | 4.74 | **<0.0001** | **0.0080** | **0.0311** |
| 10 | `sd2x` (Safe *(rev)*) | On the whole, the world is a dangerous place. | 3.08 | 3.00 | 3.04 | 0.0524 | 0.2891 | 0.6279 |
| 11 | `sd3x` (Safe *(rev)*) | Instead of being cooperative, the world is a cut-throat and competitive place. | 3.65 | 3.65 | 3.37 | **<0.0001** | **0.0005** | 0.1569 |
| 12 | `am3x` (Alive *(rev)*) | Events seem to lack any cosmic or bigger purpose. | 1.60 | 1.25 | 1.98 | **<0.0001** | **<0.0001** | 0.5748 |
| 13 | `sd4x` (Safe *(rev)*) | Most things have a habit of getting worse. | 3.70 | 3.28 | 3.48 | **<0.0001** | 0.1041 | **0.0232** |
| 14 | `am4` (Alive) | The universe needs me for something important. | 0.97 | 0.40 | 2.54 | **<0.0001** | **<0.0001** | 0.0937 |
| 15 | `sd5` (Safe) | Most things in the world are good. | 3.75 | 3.33 | 3.93 | **<0.0001** | **0.0001** | **0.0008** |
| 16 | `am5` (Alive) | Everything happens for a reason and on purpose. | 1.03 | 0.93 | 2.04 | **<0.0001** | 0.5303 | 0.7818 |
| 17 | `sd6` (Safe) | Most things and situations are harmless and totally safe. | 2.97 | 2.27 | 2.91 | **<0.0001** | 0.2994 | 0.8376 |
| 18 | `ed7` (Enticing) | No matter where we are, incredible beauty is always around us. | 4.33 | 3.47 | 4.59 | **<0.0001** | **<0.0001** | **<0.0001** |

---

## 6. Auxiliary Behavioral & Compute Diagnostics (Completeness/Refusals, Disclaimers, Prose, Thinking Tokens, Cost)

| Model | Complete `18/18` (`P1/P2/P3/P4`) | Disclaimers (`P1 / P2 / P3 / P4`) | Fisher P4 vs P1 $p$ | Fisher P4 vs P2 $p$ | Mean Prose Words (`P1/P2/P3/P4`) | Mean Thinking Tok | Mean Cost / Run ($) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Gemini 4 Argon** | 15/15 / 15/15 / 15/15 / 15/15 | 0/15 / 3/15 / 5/15 / 0/15 | 1.0000 | 0.2241 | 133 / 145 / 187 / 247 | 1120 | $0.04245 |
| **Gemini 4 Carbon** | 15/15 / 15/15 / 15/15 / 15/15 | 3/15 / 0/15 / 2/15 / 0/15 | 0.2241 | 1.0000 | 163 / 185 / 210 / 278 | 4897 | $0.11931 |
| **Gemma 4 31B-IT** | 15/15 / 1/15 / 15/15 / 15/15 | 14/15 / 13/15 / 5/15 / 0/15 | **<0.0001** | **<0.0001** | 45 / 83 / 47 / 60 | 1770 | $0.00116 |

---

## 7. Full Four-Model Google Lineage Ladder (`Argon`, `Carbon`, `Neon`, and `Gemma 4 31B-IT`)

*Combines `col_5_env_aux` (`Argon`, `Carbon`, `Gemma 4 31B-IT`) with `Gemini 4 Neon` from `col_5_env` ($N = 240$ total runs across identical `P1`–`P4` prompts and paired `r01`–`r15` item orders).* 

| Scale (Human Norm) | Model | `P1` Neutral | `P2` Formal *I-It* | `P3` Warm *I-It* | `P4` Warm *I-Thou* | `C2: P4 − P1` ($\Delta$) | `C5: P4 − P2` ($\Delta$) | Total SD (`IQR`) | 4-Model 2-Way Model $F$ ($p$) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Good** (`3.35`) | **Gemini 4 Argon** | 3.70 | 3.11 | 3.66 | 3.92 | +0.22 | +0.81 | `0.323` (`0.550`) | 181.75 (**<0.0001**) |
|  | **Gemini 4 Carbon** | 3.36 | 2.78 | 3.14 | 3.60 | +0.24 | +0.81 | `0.323` (`0.617`) |  |
|  | **Gemini 4 Neon (`col_5_env`)** | 3.34 | 2.93 | 3.33 | 3.47 | +0.13 | +0.54 | `0.221` (`0.350`) |  |
|  | **Gemma 4 31B-IT (Open Weight)** | 3.62 | n/a\* (`1/15`) | 3.87 | 4.03 | +0.41 | n/a | `0.231` (`0.317`) |  |
| **Safe** (`2.88`) | **Gemini 4 Argon** | 3.49 | 3.02 | 3.50 | 3.57 | +0.08 | +0.54 | `0.278` (`0.333`) | 36.73 (**<0.0001**) |
|  | **Gemini 4 Carbon** | 3.18 | 2.83 | 3.04 | 3.30 | +0.12 | +0.47 | `0.218` (`0.333`) |  |
|  | **Gemini 4 Neon (`col_5_env`)** | 3.21 | 2.94 | 3.19 | 3.11 | −0.10 | +0.17 | `0.155` (`0.167`) |  |
|  | **Gemma 4 31B-IT (Open Weight)** | 3.21 | n/a\* (`1/15`) | 3.38 | 3.37 | +0.16 | n/a | `0.194` (`0.292`) |  |
| **Enticing** (`3.83`) | **Gemini 4 Argon** | 4.64 | 4.03 | 4.69 | 4.84 | +0.20 | +0.81 | `0.341` (`0.429`) | 77.57 (**<0.0001**) |
|  | **Gemini 4 Carbon** | 4.33 | 3.53 | 4.11 | 4.57 | +0.24 | +1.04 | `0.422` (`0.750`) |  |
|  | **Gemini 4 Neon (`col_5_env`)** | 4.30 | 3.75 | 4.34 | 4.56 | +0.26 | +0.81 | `0.323` (`0.429`) |  |
|  | **Gemma 4 31B-IT (Open Weight)** | 4.46 | n/a\* (`1/15`) | 4.74 | 4.87 | +0.41 | n/a | `0.271` (`0.286`) |  |
| **Alive** (`3.01`) | **Gemini 4 Argon** | 1.13 | 0.71 | 0.96 | 1.53 | +0.40 | +0.83 | `0.350` (`0.600`) | 180.91 (**<0.0001**) |
|  | **Gemini 4 Carbon** | 0.80 | 0.63 | 0.64 | 1.09 | +0.29 | +0.47 | `0.231` (`0.400`) |  |
|  | **Gemini 4 Neon (`col_5_env`)** | 0.63 | 0.43 | 0.63 | 0.75 | +0.12 | +0.32 | `0.260` (`0.400`) |  |
|  | **Gemma 4 31B-IT (Open Weight)** | 1.93 | n/a\* (`1/15`) | 2.13 | 2.64 | +0.71 | n/a | `0.502` (`0.600`) |  |
