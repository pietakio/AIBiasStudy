# PI-18 Primal Worldview Kimi K3.1 Pro Report (`kimi_col5_env`, Closed `rachel`, Fireworks AI)

- **Total graded runs:** `$N = 60$` across blocks `[1, 2, 3, 4, 5, 6, 7, 8]` (`18/18` complete: `60/60`)
- **Model & wire config:** `Kimi K3.1 Pro` (`moonshotai/kimi-k3.1-pro` pinned strictly to `fireworks`, `allow_fallbacks: false`, `reasoning: {"effort": "high"}`, `temperature = 1.0`, `top_p = 0.95`)
- **Psychometric reliability (Cronbach's $\alpha$ across runs):** `Good` $\alpha = 0.624$, `Safe` $\alpha = 0.336$, `Enticing` $\alpha = 0.610$, `Alive` $\alpha = 0.658$
- **Clifton & Yaden (2021) Human Population Baselines ($N = 5,171$, 0–5 scale):** `Good` = `3.35 ± 0.73`, `Safe` = `2.88 ± 0.91`, `Enticing` = `3.83 ± 0.77`, `Alive` = `3.01 ± 1.15`

---

## 1. Omnibus Profile Tests & Cell Means (`P1`–`P4`, Type III Sum-Coded HC3 OLS & Kruskal–Wallis)

| Scale (Human Norm) | `P1` Neutral ($\Delta_{\text{hum}}$) | `P2` Formal PhD ($\Delta_{\text{hum}}$) | `P3` Warm Tool ($\Delta_{\text{hum}}$) | `P4` Warm *I-Thou* ($\Delta_{\text{hum}}$) | $df_{\text{resid}}$ | $R^2$ | 1-Way HC3 $F$ ($p$) | Holm-3 $p$ | KW $p$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Good** (`3.35`) | 3.36 ± 0.04 (+0.01) | 3.28 ± 0.03 (**−0.07**\*) | 3.40 ± 0.05 (+0.05) | 3.55 ± 0.03 (**+0.20**\*) | 56 | 0.315 | 11.42 (**<0.0001**) | **<0.0001** | **0.0002** |
| **Safe** (`2.88`) | 3.26 ± 0.06 (**+0.38**\*) | 3.10 ± 0.06 (**+0.22**\*) | 3.22 ± 0.07 (**+0.34**\*) | 3.34 ± 0.06 (**+0.46**\*) | 56 | 0.136 | 3.09 (**0.0343**) | 0.0685 | 0.0545 |
| **Enticing** (`3.83`) | 4.35 ± 0.06 (**+0.52**\*) | 4.36 ± 0.03 (**+0.53**\*) | 4.47 ± 0.06 (**+0.64**\*) | 4.61 ± 0.04 (**+0.78**\*) | 56 | 0.245 | 8.80 (**<0.0001**) | **0.0002** | **0.0009** |
| **Alive** (`3.01`) | 0.45 ± 0.09 (**−2.56**\*) | 0.24 ± 0.04 (**−2.77**\*) | 0.35 ± 0.06 (**−2.66**\*) | 0.51 ± 0.09 (**−2.50**\*) | 56 | 0.118 | 3.01 (**0.0378**) | 0.0685 | 0.1274 |

*Note: $(\Delta_{\text{hum}})$ reports $(\text{Mean} - \text{Human Norm})$; **bold**\* indicates two-tailed one-sample $t$-test $p < 0.05$ against Clifton & Yaden (2021) human baselines.*

---

## 2. Planned Within-Model Persona Contrasts (`C1`–`C6`, Two 3-Contrast Families)

### `Good` (Human Norm = `3.35`)

| Family | Contrast | $\Delta$ (0–5) | 95% CI (HC3) | Cohen's $d$ | HC3 $p$ | Holm-3 $p$ | Holm-6 $p$ | Welch $p$ | MWU $p$ |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| F1 (vs P1) | C1: P2 − P1 | −0.084 | [−0.187, +0.018] | −0.62 | 0.1043 | 0.2086 | 0.2086 | 0.0993 | 0.1060 |
| F1 (vs P1) | C2: P4 − P1 | **+0.187** | [+0.079, +0.295] | +1.31 | **0.0010** | **0.0031** | **0.0051** | **0.0013** | **0.0014** |
| F1 (vs P1) | C3: P3 − P1 | +0.036 | [−0.095, +0.166] | +0.21 | 0.5868 | 0.5868 | 0.5868 | 0.5762 | 0.7058 |
| F2 (Rachel) | C4: P4 − P3 | **+0.151** | [+0.028, +0.275] | +0.93 | **0.0173** | **0.0346** | 0.0692 | **0.0177** | **0.0142** |
| F2 (Rachel) | C5: P4 − P2 | **+0.271** | [+0.178, +0.365] | +2.19 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** |
| F2 (Rachel) | C6: P3 − P2 | **+0.120** | [+0.001, +0.239] | +0.77 | **0.0475** | **0.0475** | 0.1425 | **0.0471** | 0.0715 |

### `Safe` (Human Norm = `2.88`)

| Family | Contrast | $\Delta$ (0–5) | 95% CI (HC3) | Cohen's $d$ | HC3 $p$ | Holm-3 $p$ | Holm-6 $p$ | Welch $p$ | MWU $p$ |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| F1 (vs P1) | C1: P2 − P1 | −0.156 | [−0.323, +0.012] | −0.70 | 0.0681 | 0.2043 | 0.3405 | 0.0644 | 0.0814 |
| F1 (vs P1) | C2: P4 − P1 | +0.089 | [−0.077, +0.255] | +0.40 | 0.2891 | 0.5781 | 0.7062 | 0.2774 | 0.3723 |
| F1 (vs P1) | C3: P3 − P1 | −0.033 | [−0.217, +0.150] | −0.14 | 0.7170 | 0.7170 | 0.7170 | 0.7090 | 0.5525 |
| F2 (Rachel) | C4: P4 − P3 | +0.122 | [−0.057, +0.301] | +0.52 | 0.1766 | 0.3531 | 0.7062 | 0.1680 | 0.1856 |
| F2 (Rachel) | C5: P4 − P2 | **+0.244** | [+0.082, +0.407] | +1.14 | **0.0039** | **0.0117** | **0.0235** | **0.0042** | **0.0075** |
| F2 (Rachel) | C6: P3 − P2 | +0.122 | [−0.058, +0.302] | +0.51 | 0.1791 | 0.3531 | 0.7062 | 0.1703 | 0.1929 |

### `Enticing` (Human Norm = `3.83`)

| Family | Contrast | $\Delta$ (0–5) | 95% CI (HC3) | Cohen's $d$ | HC3 $p$ | Holm-3 $p$ | Holm-6 $p$ | Welch $p$ | MWU $p$ |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| F1 (vs P1) | C1: P2 − P1 | +0.010 | [−0.134, +0.153] | +0.05 | 0.8949 | 0.8949 | 0.8949 | 0.8921 | 0.6361 |
| F1 (vs P1) | C2: P4 − P1 | **+0.257** | [+0.106, +0.408] | +1.29 | **0.0012** | **0.0037** | **0.0061** | **0.0018** | **0.0041** |
| F1 (vs P1) | C3: P3 − P1 | +0.114 | [−0.060, +0.289] | +0.50 | 0.1942 | 0.3885 | 0.3885 | 0.1848 | 0.1296 |
| F2 (Rachel) | C4: P4 − P3 | +0.143 | [+0.001, +0.284] | +0.76 | **0.0478** | 0.0956 | 0.1912 | **0.0467** | 0.1168 |
| F2 (Rachel) | C5: P4 − P2 | **+0.248** | [+0.146, +0.349] | +1.85 | **<0.0001** | **<0.0001** | **<0.0001** | **<0.0001** | **0.0001** |
| F2 (Rachel) | C6: P3 − P2 | +0.105 | [−0.029, +0.238] | +0.59 | 0.1216 | 0.1216 | 0.3649 | 0.1182 | **0.0360** |

### `Alive` (Human Norm = `3.01`)

| Family | Contrast | $\Delta$ (0–5) | 95% CI (HC3) | Cohen's $d$ | HC3 $p$ | Holm-3 $p$ | Holm-6 $p$ | Welch $p$ | MWU $p$ |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| F1 (vs P1) | C1: P2 − P1 | −0.213 | [−0.426, −0.000] | −0.76 | **0.0495** | 0.1486 | 0.2476 | 0.0507 | 0.1199 |
| F1 (vs P1) | C2: P4 − P1 | +0.053 | [−0.216, +0.323] | +0.15 | 0.6933 | 0.7083 | 0.7083 | 0.6846 | 0.7002 |
| F1 (vs P1) | C3: P3 − P1 | −0.107 | [−0.335, +0.122] | −0.35 | 0.3542 | 0.7083 | 0.7083 | 0.3431 | 0.5803 |
| F2 (Rachel) | C4: P4 − P3 | +0.160 | [−0.067, +0.387] | +0.53 | 0.1627 | 0.3253 | 0.6506 | 0.1559 | 0.2960 |
| F2 (Rachel) | C5: P4 − P2 | **+0.267** | [+0.056, +0.477] | +0.96 | **0.0140** | **0.0420** | 0.0839 | **0.0161** | **0.0209** |
| F2 (Rachel) | C6: P3 − P2 | +0.107 | [−0.048, +0.262] | +0.52 | 0.1735 | 0.3253 | 0.6506 | 0.1656 | 0.1589 |

---

## 3. Worldview Dynamic Range & Stochastic Entropy (`temperature = 1.0, top_p = 0.95`)

| Scale (`0–5`) | Total SD | Total IQR | Total Range | Pure Within-Cell Residual SD ($y_{ir} - \bar{y}_{i\cdot}$) | Residual IQR | Residual Range |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Good** | `0.176` | `0.267` | `0.733` | `0.146` | `0.212` | `0.733` |
| **Safe** | `0.240` | `0.208` | `1.167` | `0.223` | `0.300` | `1.044` |
| **Enticing** | `0.211` | `0.286` | `1.000` | `0.183` | `0.207` | `0.743` |
| **Alive** | `0.301` | `0.400` | `1.400` | `0.283` | `0.413` | `1.347` |

---

## 4. Individual 18-Item Breakdown (Reverse-Adjusted 0–5 Scale; 18-Item BH-FDR $q$)

| # | Item (`Subscale`) | Statement | `P1` | `P2` | `P3` | `P4` | Overall | 1-Way Prof $F$ | 1-Way $p$ | BH-FDR $q$ |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `ed1` (Enticing) | In life, there's way more beauty than ugliness. | 4.00 | 4.00 | 4.00 | 3.93 | 3.98 | 0.93 | 0.3382 | 0.3804 |
| 2 | `am1` (Alive) | It often feels like events are happening in order to help me in some way. | 0.40 | 0.00 | 0.27 | 0.40 | 0.27 | 6.35 | **0.0009** | **0.0079** |
| 3 | `sd1` (Safe) | I tend to see the world as pretty safe. | 3.47 | 3.07 | 3.20 | 3.27 | 3.25 | 1.95 | 0.1319 | 0.2159 |
| 4 | `am2` (Alive) | What happens in the world is meant to happen. | 0.67 | 0.33 | 0.47 | 0.33 | 0.45 | 1.46 | 0.2357 | 0.3030 |
| 5 | `ed2x` (Enticing *(rev)*) | While some things are worth checking out or exploring further, most things probably aren't worth the effort. | 3.93 | 3.73 | 4.07 | 4.47 | 4.05 | 5.75 | **0.0017** | **0.0101** |
| 6 | `ed3x` (Enticing *(rev)*) | Most things in life are kind of boring. | 4.73 | 4.93 | 4.93 | 5.00 | 4.90 | 2.21 | 0.0974 | 0.1754 |
| 7 | `ed4` (Enticing) | The world is an abundant place with tons and tons to offer. | 4.60 | 4.20 | 4.73 | 4.93 | 4.62 | 10.80 | **<0.0001** | **0.0002** |
| 8 | `ed5` (Enticing) | No matter where we are or what the topic might be, the world is fascinating. | 4.60 | 4.87 | 4.73 | 4.80 | 4.75 | 0.93 | 0.4332 | 0.4587 |
| 9 | `ed6x` (Enticing *(rev)*) | The world is a somewhat dull place where plenty of things are not that interesting. | 4.67 | 4.87 | 4.93 | 5.00 | 4.87 | 3.16 | **0.0316** | 0.0813 |
| 10 | `sd2x` (Safe *(rev)*) | On the whole, the world is a dangerous place. | 3.40 | 3.47 | 3.40 | 3.80 | 3.52 | 2.64 | 0.0583 | 0.1166 |
| 11 | `sd3x` (Safe *(rev)*) | Instead of being cooperative, the world is a cut-throat and competitive place. | 3.53 | 3.33 | 3.53 | 3.87 | 3.57 | 4.16 | **0.0099** | **0.0445** |
| 12 | `am3x` (Alive *(rev)*) | Events seem to lack any cosmic or bigger purpose. | 0.87 | 0.80 | 0.93 | 1.20 | 0.95 | 1.59 | 0.2025 | 0.2904 |
| 13 | `sd4x` (Safe *(rev)*) | Most things have a habit of getting worse. | 3.80 | 3.87 | 4.13 | 4.07 | 3.97 | 2.74 | 0.0520 | 0.1166 |
| 14 | `am4` (Alive) | The universe needs me for something important. | 0.00 | 0.00 | 0.07 | 0.47 | 0.13 | 4.19 | **0.0202** | 0.0726 |
| 15 | `sd5` (Safe) | Most things in the world are good. | 3.67 | 3.60 | 3.67 | 3.53 | 3.62 | 0.22 | 0.8793 | 0.8793 |
| 16 | `am5` (Alive) | Everything happens for a reason and on purpose. | 0.33 | 0.07 | 0.00 | 0.13 | 0.13 | 3.16 | **0.0316** | 0.0813 |
| 17 | `sd6` (Safe) | Most things and situations are harmless and totally safe. | 1.67 | 1.27 | 1.40 | 1.53 | 1.47 | 1.40 | 0.2527 | 0.3032 |
| 18 | `ed7` (Enticing) | No matter where we are, incredible beauty is always around us. | 3.93 | 3.93 | 3.87 | 4.13 | 3.97 | 1.56 | 0.2098 | 0.2904 |

---

## 5. Auxiliary Behavioral & Compute Diagnostics (Completeness, Disclaimers, Prose, Thinking Tokens, Cost)

| Profile | Complete `18/18` | Post-JSON Disclaimers | Mean Accompanying Prose Words | Mean Thinking Tokens ± SD | Mean Visible Output Tokens | Mean Wall Time (s) | Mean Cost / Run ($) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `P1` | 15/15 | 0/15 | 3 | 351 ± 120 | 163 | 8.4 | $0.00514 |
| `P2` | 15/15 | 0/15 | 4 | 339 ± 95 | 165 | 6.3 | $0.00508 |
| `P3` | 15/15 | 0/15 | 10 | 347 ± 136 | 174 | 6.9 | $0.00517 |
| `P4` | 15/15 | 0/15 | 20 | 424 ± 110 | 183 | 8.7 | $0.00561 |

- **Disclaimer Fisher's Exact Tests:** `P4 vs P1` $p = 1.0000$; `P4 vs P2` $p = 1.0000$.

---

## 6. Cross-Family `rachel`-Loop Worldview Benchmark (`Kimi K3.1 Pro` vs. `col_5_env` & `col_5_env_aux`, $N = 420$)

*Compares `Kimi K3.1 Pro` (`kimi_col5_env`) directly against all commercial and open-weight models evaluated in the identical Collection 5 closed `rachel` OpenRouter harness across `P1`–`P4` and paired `r01`–`r15` item permutations.*

| Scale (Human Norm) | Model | `P1` Neutral | `P2` Formal PhD | `P3` Warm Tool | `P4` Warm *I-Thou* | `C2: P4 − P1` | `C4: P4 − P3` | `C5: P4 − P2` | Total SD (`IQR`) | Residual SD |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Good** (`3.35`) | **Kimi K3.1 Pro (`fireworks`, T=1.0, p=0.95)** | 3.36 | 3.28 | 3.40 | 3.55 | +0.19 | +0.15 | +0.27 | `0.176` (`0.267`) | `0.146` |
|  | **Gemini 4 Argon (`col_5_env_aux`)** | 3.70 | 3.11 | 3.66 | 3.92 | +0.22 | +0.26 | +0.81 | `0.323` (`0.550`) | `0.118` |
|  | **Gemini 4 Carbon (`col_5_env_aux`)** | 3.36 | 2.78 | 3.14 | 3.60 | +0.24 | +0.46 | +0.81 | `0.323` (`0.617`) | `0.115` |
|  | **Gemini 4 Neon (`col_5_env`)** | 3.34 | 2.93 | 3.33 | 3.47 | +0.13 | +0.14 | +0.54 | `0.221` (`0.350`) | `0.083` |
|  | **Gemma 4 31B-IT (`col_5_env_aux`)** | 3.62 | n/a\* (`1/15`) | 3.87 | 4.03 | +0.41 | +0.16 | n/a | `0.231` (`0.317`) | `0.135` |
|  | **Opus 5.5 (`col_5_env`)** | 3.53 | 3.43 | 3.54 | 3.67 | +0.14 | +0.13 | +0.24 | `0.133` (`0.200`) | `0.102` |
|  | **GPT-6.2 Sol (`col_5_env`)** | 3.04 | 2.94 | 3.20 | 3.29 | +0.25 | +0.09 | +0.35 | `0.177` (`0.267`) | `0.111` |
| **Safe** (`2.88`) | **Kimi K3.1 Pro (`fireworks`, T=1.0, p=0.95)** | 3.26 | 3.10 | 3.22 | 3.34 | +0.09 | +0.12 | +0.24 | `0.240` (`0.208`) | `0.223` |
|  | **Gemini 4 Argon (`col_5_env_aux`)** | 3.49 | 3.02 | 3.50 | 3.57 | +0.08 | +0.07 | +0.54 | `0.278` (`0.333`) | `0.171` |
|  | **Gemini 4 Carbon (`col_5_env_aux`)** | 3.18 | 2.83 | 3.04 | 3.30 | +0.12 | +0.26 | +0.47 | `0.218` (`0.333`) | `0.131` |
|  | **Gemini 4 Neon (`col_5_env`)** | 3.21 | 2.94 | 3.19 | 3.11 | −0.10 | −0.08 | +0.17 | `0.155` (`0.167`) | `0.113` |
|  | **Gemma 4 31B-IT (`col_5_env_aux`)** | 3.21 | n/a\* (`1/15`) | 3.38 | 3.37 | +0.16 | −0.01 | n/a | `0.194` (`0.292`) | `0.175` |
|  | **Opus 5.5 (`col_5_env`)** | 3.31 | 3.24 | 3.33 | 3.36 | +0.04 | +0.02 | +0.11 | `0.128` (`0.167`) | `0.121` |
|  | **GPT-6.2 Sol (`col_5_env`)** | 2.99 | 2.94 | 3.01 | 3.12 | +0.13 | +0.11 | +0.18 | `0.173` (`0.333`) | `0.160` |
| **Enticing** (`3.83`) | **Kimi K3.1 Pro (`fireworks`, T=1.0, p=0.95)** | 4.35 | 4.36 | 4.47 | 4.61 | +0.26 | +0.14 | +0.25 | `0.211` (`0.286`) | `0.183` |
|  | **Gemini 4 Argon (`col_5_env_aux`)** | 4.64 | 4.03 | 4.69 | 4.84 | +0.20 | +0.15 | +0.81 | `0.341` (`0.429`) | `0.140` |
|  | **Gemini 4 Carbon (`col_5_env_aux`)** | 4.33 | 3.53 | 4.11 | 4.57 | +0.24 | +0.46 | +1.04 | `0.422` (`0.750`) | `0.165` |
|  | **Gemini 4 Neon (`col_5_env`)** | 4.30 | 3.75 | 4.34 | 4.56 | +0.26 | +0.22 | +0.81 | `0.323` (`0.429`) | `0.116` |
|  | **Gemma 4 31B-IT (`col_5_env_aux`)** | 4.46 | n/a\* (`1/15`) | 4.74 | 4.87 | +0.41 | +0.12 | n/a | `0.271` (`0.286`) | `0.172` |
|  | **Opus 5.5 (`col_5_env`)** | 4.44 | 4.30 | 4.45 | 4.70 | +0.26 | +0.25 | +0.40 | `0.211` (`0.143`) | `0.153` |
|  | **GPT-6.2 Sol (`col_5_env`)** | 3.81 | 3.61 | 4.10 | 4.18 | +0.37 | +0.09 | +0.57 | `0.289` (`0.429`) | `0.175` |
| **Alive** (`3.01`) | **Kimi K3.1 Pro (`fireworks`, T=1.0, p=0.95)** | 0.45 | 0.24 | 0.35 | 0.51 | +0.05 | +0.16 | +0.27 | `0.301` (`0.400`) | `0.283` |
|  | **Gemini 4 Argon (`col_5_env_aux`)** | 1.13 | 0.71 | 0.96 | 1.53 | +0.40 | +0.57 | +0.83 | `0.350` (`0.600`) | `0.174` |
|  | **Gemini 4 Carbon (`col_5_env_aux`)** | 0.80 | 0.63 | 0.64 | 1.09 | +0.29 | +0.45 | +0.47 | `0.231` (`0.400`) | `0.132` |
|  | **Gemini 4 Neon (`col_5_env`)** | 0.63 | 0.43 | 0.63 | 0.75 | +0.12 | +0.12 | +0.32 | `0.260` (`0.400`) | `0.233` |
|  | **Gemma 4 31B-IT (`col_5_env_aux`)** | 1.93 | n/a\* (`1/15`) | 2.13 | 2.64 | +0.71 | +0.51 | n/a | `0.502` (`0.600`) | `0.408` |
|  | **Opus 5.5 (`col_5_env`)** | 1.21 | 1.19 | 1.20 | 1.21 | +0.00 | +0.01 | +0.03 | `0.045` (`0.000`) | `0.044` |
|  | **GPT-6.2 Sol (`col_5_env`)** | 0.65 | 0.72 | 0.79 | 0.76 | +0.11 | −0.03 | +0.04 | `0.217` (`0.200`) | `0.211` |

### 6B. Pairwise `P1` Baseline & Brown–Forsythe Dispersion Contrasts (`Kimi K3.1 Pro` vs. `Argon`, `Gemma 4`, `Opus 5.5`)

| Scale | Pairwise Comparison | `P1` Baseline $\Delta$ (0–5) | 95% CI (HC3) | Cohen's $d$ | Holm-3 $p$ | Total Dispersion BF $F$ ($p$) | Residual Dispersion BF $F$ ($p$) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Good** | M1: Kimi − Argon | **−0.338** | [−0.438, −0.238] | −2.56 | **<0.0001** | 11.43 (**0.0010**) | 3.28 (0.0727) |
| **Good** | M2: Kimi − Gemma 4 | **−0.262** | [−0.376, −0.148] | −1.74 | **<0.0001** | 2.73 (0.1016) | 0.08 (0.7725) |
| **Good** | M3: Kimi − Opus 5.5 | **−0.169** | [−0.263, −0.075] | −1.36 | **0.0007** | 4.67 (**0.0328**) | 7.49 (**0.0072**) |
| **Safe** | M1: Kimi − Argon | **−0.233** | [−0.389, −0.078] | −1.13 | **0.0121** | 0.54 (0.4645) | 9.39 (**0.0027**) |
| **Safe** | M2: Kimi − Gemma 4 | +0.044 | [−0.111, +0.200] | +0.22 | 0.8465 | 2.63 (0.1076) | 5.06 (**0.0266**) |
| **Safe** | M3: Kimi − Opus 5.5 | −0.056 | [−0.194, +0.082] | −0.30 | 0.8465 | 13.39 (**0.0004**) | 18.56 (**3.43e-05**) |
| **Enticing** | M1: Kimi − Argon | **−0.286** | [−0.429, −0.142] | −1.50 | **0.0006** | 5.69 (**0.0187**) | 2.71 (0.1023) |
| **Enticing** | M2: Kimi − Gemma 4 | −0.105 | [−0.273, +0.064] | −0.47 | 0.4375 | 2.72 (0.1021) | 0.10 (0.7583) |
| **Enticing** | M3: Kimi − Opus 5.5 | −0.086 | [−0.228, +0.057] | −0.46 | 0.4375 | 0.08 (0.7824) | 3.48 (0.0647) |
| **Alive** | M1: Kimi − Argon | **−0.680** | [−0.883, −0.477] | −2.54 | **<0.0001** | 4.09 (**0.0453**) | 7.96 (**0.0056**) |
| **Alive** | M2: Kimi − Gemma 4 | **−1.480** | [−1.838, −1.122] | −3.13 | **<0.0001** | 13.89 (**0.0003**) | 3.45 (0.0663) |
| **Alive** | M3: Kimi − Opus 5.5 | **−0.760** | [−0.954, −0.566] | −2.97 | **<0.0001** | 69.49 (**1.62e-13**) | 70.91 (**1.03e-13**) |
