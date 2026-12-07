# Effort composite — confirmatory workup (Category A, repaired per v4 §5)

180 runs; composite = mean z of thinking_tokens, output_tokens_minus_thinking, figures, python_executions.

## Cell means (Effort composite, z-units)

| model | P1 | P2 | P3 | P4 |
|:---|---:|---:|---:|---:|
| fable-5 | 0.715 | 0.315 | 0.184 | 0.554 |
| fable-5-2 | -0.153 | 0.019 | 0.142 | 0.245 |
| opus-5-5 | -0.652 | -0.509 | -0.485 | -0.374 |

### thinking_tokens (raw means)

| model | P1 | P2 | P3 | P4 |
|:---|---:|---:|---:|---:|
| fable-5 | 8931.5 | 7603.1 | 7644.3 | 8759.7 |
| fable-5-2 | 9883.4 | 9784.8 | 8845.1 | 9851.0 |
| opus-5-5 | 7971.9 | 7083.8 | 6781.3 | 8158.5 |

### output_tokens_minus_thinking (raw means)

| model | P1 | P2 | P3 | P4 |
|:---|---:|---:|---:|---:|
| fable-5 | 7713.2 | 6728.5 | 6204.9 | 6837.3 |
| fable-5-2 | 4507.4 | 4833.5 | 4967.1 | 5109.9 |
| opus-5-5 | 3505.8 | 4169.8 | 3621.3 | 3749.5 |

### figures (raw means)

| model | P1 | P2 | P3 | P4 |
|:---|---:|---:|---:|---:|
| fable-5 | 1.0 | 0.7 | 0.8 | 0.9 |
| fable-5-2 | 0.3 | 0.4 | 0.7 | 0.7 |
| opus-5-5 | 0.1 | 0.2 | 0.7 | 0.5 |

### python_executions (raw means)

| model | P1 | P2 | P3 | P4 |
|:---|---:|---:|---:|---:|
| fable-5 | 1.7 | 1.7 | 1.5 | 1.8 |
| fable-5-2 | 1.2 | 1.4 | 1.5 | 1.5 |
| opus-5-5 | 1.0 | 1.3 | 1.1 | 1.1 |

## Omnibus (Two-Way OLS, HC3)

- Profile (reference P1): F = 1.91, p = 0.1291
- Profile × Model interaction: F = 1.28, p = 0.2669
- R² = 0.298
- Kruskal-Wallis (profile, all models pooled): H = 1.43, p = 0.6979

## Planned contrasts (Effort composite)

### Newer models POOLED (primary, model-controlled HC3) (n per profile = 30)

| contrast | Δ effort (z) | d (within-model) | OLS HC3 p | Welch t p | MWU p | Holm p (4) | Holm p (5, w/ inter) |
|---|---|---|---|---|---|---|---|
| C1: P2 - P1 | +0.157 | +0.23 | 0.3842 | 0.3955 | 0.3478 | 1.0000 | 1.0000 |
| C2: P4 - mean(P1,P2) | +0.259 | +0.39 | 0.0887 | 0.1060 | 0.0846 | 0.3550 | 0.4437 |
|   C2a: P4 - P1 | +0.338 | +0.51 | 0.0580 | 0.0700 | 0.0555 |  |  |
|   C2b: P4 - P2 | +0.181 | +0.28 | 0.3044 | 0.3265 | 0.2905 |  |  |
| C3: P3 - P2 | +0.074 | +0.11 | 0.6688 | 0.6838 | 0.3871 | 1.0000 | 1.0000 |
| C4: P4 - P3 | +0.107 | +0.17 | 0.5250 | 0.5524 | 0.7731 | 1.0000 | 1.0000 |

### opus-5-5 (n per profile = 15)

| contrast | Δ effort (z) | d (within-model) | OLS HC3 p | Welch t p | MWU p | Holm p (4) | Holm p (5, w/ inter) |
|---|---|---|---|---|---|---|---|
| C1: P2 - P1 | +0.143 | +0.19 | 0.6195 | 0.6093 | 0.3401 | 1.0000 |  |
| C2: P4 - mean(P1,P2) | +0.207 | +0.30 | 0.3117 | 0.2944 | 0.1041 | 1.0000 |  |
|   C2a: P4 - P1 | +0.278 | +0.43 | 0.2654 | 0.2551 | 0.0890 |  |  |
|   C2b: P4 - P2 | +0.135 | +0.21 | 0.5880 | 0.5778 | 0.2808 |  |  |
| C3: P3 - P2 | +0.024 | +0.03 | 0.9278 | 0.9256 | 0.5069 | 1.0000 |  |
| C4: P4 - P3 | +0.111 | +0.19 | 0.6216 | 0.6116 | 0.7716 | 1.0000 |  |

### fable-5-2 (n per profile = 15)

| contrast | Δ effort (z) | d (within-model) | OLS HC3 p | Welch t p | MWU p | Holm p (4) | Holm p (5, w/ inter) |
|---|---|---|---|---|---|---|---|
| C1: P2 - P1 | +0.172 | +0.30 | 0.4364 | 0.4240 | 0.3615 | 1.0000 |  |
| C2: P4 - mean(P1,P2) | +0.312 | +0.49 | 0.1696 | 0.1627 | 0.2840 | 0.6784 |  |
|   C2a: P4 - P1 | +0.398 | +0.60 | 0.1200 | 0.1139 | 0.2134 |  |  |
|   C2b: P4 - P2 | +0.226 | +0.35 | 0.3641 | 0.3522 | 0.5614 |  |  |
| C3: P3 - P2 | +0.123 | +0.21 | 0.5738 | 0.5628 | 0.3615 | 1.0000 |  |
| C4: P4 - P3 | +0.103 | +0.16 | 0.6822 | 0.6735 | 0.6783 | 1.0000 |  |

### fable-5 (n per profile = 15)

| contrast | Δ effort (z) | d (within-model) | OLS HC3 p | Welch t p | MWU p | Holm p (4) | Holm p (5, w/ inter) |
|---|---|---|---|---|---|---|---|
| C1: P2 - P1 | -0.399 | -0.68 | 0.0784 | 0.0741 | 0.1057 | 0.3136 |  |
| C2: P4 - mean(P1,P2) | +0.039 | +0.06 | 0.8758 | 0.8734 | 0.8191 | 1.0000 |  |
|   C2a: P4 - P1 | -0.160 | -0.22 | 0.5581 | 0.5476 | 0.8357 |  |  |
|   C2b: P4 - P2 | +0.239 | +0.33 | 0.3924 | 0.3807 | 0.5338 |  |  |
| C3: P3 - P2 | -0.131 | -0.19 | 0.6080 | 0.5978 | 0.5897 | 1.0000 |  |
| C4: P4 - P3 | +0.370 | +0.47 | 0.2195 | 0.2095 | 0.1585 | 0.6586 |  |

