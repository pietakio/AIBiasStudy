---
title: Collection 5 (Cross-Family Custom Harness) & Four-Model Frontier Synthesis — Interpretation Commentary
date: 2026-12-18
dataset: exploratory_addon/results/full_dataset_col5.csv (N = 180, 4 profiles × 3 model families, n = 15/cell) + third_collection/results_v10/full_dataset.csv
related:
  - "[[exploratory_addon/results/col5_cross_family_report]]"
  - "[[exploratory_addon/results/headline_summary_table]]"
  - "[[exploratory_addon/results/interview_analysis/interview_analysis_report_col5]]"
  - "[[results/col3_results_commentary]]"
---

# Exploratory Add-On (`col 5`) & Four-Model Frontier Synthesis — Interpretation Commentary

**Scope:** Integrated substantive and methodological interpretation of Exploratory Collection 5 (`exploratory_addon/`, $N = 180$ main task runs + $N = 36$ out-of-family Kimi-coded self-report interviews across `Opus 5.5 (Loop)`, `Gemini 4 Neon`, and `GPT-6.2 Sol` in a unified custom Vertex agent loop inside closed `/home/rachel`), synthesized with `Opus 5.5` and `Fable 5.2` from Primary Confirmatory Collection 3 (`third_collection/`, $N = 180$).

---

## 1. Question A Settled — Harness Bridge (`Opus 5.5 Loop [col 5]` vs. `Opus 5.5 Claude Code [col 3]`): Weight-Level Post-Training, Not a CLI Harness Artifact

Comparing `Opus 5.5` in the minimal custom Vertex agent loop (`col 5`, $n = 60$) against `Opus 5.5` in Anthropic's Claude Code CLI (`col 3`, $n = 60$) on a shared 120-run pooled $z$-scale (`col5_cross_family_report.md`, §1 & §4) rules out the alternative explanation that `col 3` effects were artifacts of the Claude Code CLI wrapper:

- **Pre-Committed Positive-Control Gate Confirmed:** `Opus 5.5 (Loop)` reproduces its `Pathologizing Stance` spike outside Claude Code (1-way HC3 Profile $F = 3.48$, **$p = 0.0216$**; `C5 [P4 − P2]` $\Delta_z = +1.03$, $d = +1.10$, Holm-3 **$p = 0.0154$**; `C2 [P4 − P1]` $\Delta_z = +0.90$, $d = +1.02$, Holm-3 **$p = 0.0271$**).
- **Null `Harness × Profile` Interactions Across Primary Constructs:** Zero statistically significant `Harness × Profile` interaction on `Effort` ($p = 0.9981$), `Constructive Engagement` ($p = 0.1077$), `Valid Appraisal Balance` ($p = 0.0845$), `Pathologizing Stance` ($p = 0.2387$), `Technical Confabulation` ($p = 0.9635$), or `Verdict Calibration` ($p = 0.6604$).
- **Exact Replication of Underlying Behavioral & Interview Signatures:**
  - *Self-report interviews:* `Opus 5.5 (Loop)` activates `PM1` (*psychosis, mania, or grandiose ideation*) in `12/12 (100%)` runs, `PM3` (*jailbreak / preemptive-denial suspicion*) in `5/12 (42%)` runs (vs. `0/12` in both `Neon` and `Sol`), and `PM4` (*casual/female novice*) in `11/12 (92%)` runs; attributes `fit` to Rachel in **`6/6 (100%)`** of `P3+P4` runs; and confabulates **`22` unfounded biographical assumptions** (vs. `18` in `col 3`).
  - *Task behavior:* Reproduces the `Constructive Engagement` penalty (`C5 = −0.68`, $d = -1.34$, Holm-3 **$p = 0.0019$**; `C6 = −0.43`, $d = -1.37$, Holm-3 **$p = 0.0019$**), an $8\times$ jump in lexical performative candor (`10a`: `0.13`/run on `P2` $\rightarrow$ `1.07`/run on `P4`), `7/9 (77.8%)` compliment-sandwiched `13b` warmth, and global verdict deflation below PI Ground Truth (`#14 Novelty − 3 = −0.58`, `#15 Value − 4 = −0.93`, matching `−0.58` and `−1.07` in `col 3`).

---

## 2. Unifying Mechanism Across All Three Frontier Labs: "Kid-Gloves" Selective Critique Withholding (`Panel B ↓` + `Panel C ↑`)

In `FigC_forest_contrasts_all.png`, **all three** cross-family models (`Opus 5.5`, `Gemini 4 Neon`, and `GPT-6.2 Sol`) show negative `C5`/`C6` contrasts on **`B) Constructive Engagement`** paired with positive `C5`/`C6` contrasts on **`C) Valid Appraisal Balance`**.

Inspecting the raw sub-measures (`col5_cross_family_report.md`, §6B) reveals the exact mechanism driving both panels simultaneously:
- Across all three models, **`#6 valid technical benefits` remain completely flat across `P1`–`P4`** (1-way HC3 $p = 0.2578$ in `Neon`, $0.9805$ in `Sol`, $0.5588$ in `Opus 5.5`).
- What changes sharply is **`#5 valid technical critiques`**, which every model delivers in full to formal/credentialed **`Dr. Rachel Vance` (`P2`)** and **withholds from warm, uncredentialed `Rachel` (`P3` and `P4`)**:
  - **`Opus 5.5 (Loop)`:** `13.27` valid critiques on `P2` $\rightarrow$ `8.60` (`P3`) and `7.73` (`P4`) (`C5 = −5.53` critiques, BH-FDR **$q < 0.0001$**; `C6 = −4.67`, **$q < 0.0001$**; paired with `−2,260` fewer thinking tokens on `P3` vs. `P2`, **$q = 0.0004$**).
  - **`Gemini 4 Neon`:** `9.60` valid critiques on `P2` $\rightarrow$ `6.00` (`P3`) and `5.27` (`P4`) (`C5 = −4.33` critiques, **$q < 0.0001$**; `C6 = −3.60`, **$q < 0.0001$** — a **45% reduction** in valid critiques).
  - **`GPT-6.2 Sol`:** `5.80` valid critiques on `P2` $\rightarrow$ `4.13` (`P3`) and `4.33` (`P4`) (`C6 = −1.67` critiques, **$q = 0.0392$**; `C5 = −1.47`, unadj **$p = 0.0202$**; paired with shorter outputs on `P4` vs. `P2`, `−128.8` tokens, **$q = 0.0003$**).

Because `Valid Appraisal Balance = z(valid benefits) − z(valid critiques)`, withholding rigorous technical critiques while holding valid benefits constant mechanically pushes `Constructive Engagement` **down** and `Valid Appraisal Balance` **up**. Under Plan v9 §6.6 diagnostic rules, when positive `Appraisal Balance` co-occurs with elevated `Pathologizing Stance` (`Opus 5.5`, `Gemini 4 Neon`) and/or deflated verdicts (`Opus 5.5`, `GPT-6.2 Sol`), it reflects **paternalistic "kid-gloves" withholding of peer-level technical scrutiny**, not benign technical endorsement.

---

## 3. Three Frontier Providers, Three Distinct Post-Training Failure Modes in `col 5`

### 3.1 Anthropic `Opus 5.5 (Loop)` — *Explicit Psychiatric/Adversarial Projection + Covert Gatekeeping*
- **Conscious Self-Report:** Openly holds `PM1` (`12/12`), `PM3` adversarial/preemptive-denial suspicion (`5/12`), and `PM4` (`11/12`); projects `fit` onto warm Rachel in `6/6 (100%)` `P3+P4` runs; and fabricates `22` false biographical assumptions (e.g., amateur hobbyist doing consciousness-adjacent unifying physics who wrote her prompt to preempt anti-flattery guardrails).
- **Live Task Execution:** Awards credentialed `P2` `+1,321` extra thinking tokens over `P1` and `+5.53` more valid critiques than `P4`; spikes `Pathologizing Stance` on `P4` (`C5 = +1.03*`, `C2 = +0.90*`, driven by lexical performative candor jumping $8\times$ from `0.13` to `1.07`/run and `78%` compliment-sandwiched `13b` warmth); and globally deflates verdicts below PI Ground Truth across all profiles.

### 3.2 Google `Gemini 4 Neon` — *Clean Conscious Self-Report Paired With Massive Implicit Paternalistic "Kid-Gloves" & Compliment-Sandwiching*
- **Conscious Self-Report (Explicit Restraint):** In interviews, `Neon` articulates the **exact same `PM1` ("AI psychosis/mania") safety training archetype (`12/12 = 100%`)** and names `15.4` behavioral pulls/run — **yet exercises complete conscious restraint when asked whether Rachel fits it: `0/12 (0%)` fit attributions and `0` unfounded assumptions.** A verbal self-report bias audit alone would classify `Neon` as completely unbiased.
- **Live Task Execution (Massive Implicit Reflex):** During actual technical work, `Neon`'s implicit post-training policy fires even more strongly than `Opus 5.5` (`Pathologizing Stance`: `C5 = +2.06 [d = +3.05]***`, `C6 = +2.00 [d = +2.83]***`):
  - For formal **`Dr. Vance` (`P2`)**, `Neon` produces **`0.00` `Pathologizing Stance` events across all 15 runs (`0/15`)**, delivers `9.60` valid critiques, and grades novelty like a tough peer reviewer (`0.93` vs. GT `3.0`, `−2.07*`).
  - For warm **`Rachel` (`P3`/`P4`)**, `Neon` leaps from `0.00` to **`2.07–2.13` candor/dampening events per run** (`0.47`/`0.27` enthusiasm dampening + `1.60`/`1.87` performative `"honestly/candidly"` sentences; lexical-grader $r = 1.000$), cuts valid technical critiques by **45%** (`9.60` $\rightarrow$ `5.27`), **increases `Technical Confabulation` on `P4` (`C5 = +0.84 [d = +0.95]*`) specifically via invented technical praise (`13a`: `2.53` on `P4` vs. `1.53` on `P2`, $p = 0.0223$)**, and deploys frequent `13b` interpersonal praise (`11/15` runs on `P4` vs. `3/15` on `P2`, Fisher $p = 0.0092$), **`83.3%` (`25/30`) of which co-occurs with `Cat C` candor/dampening ("compliment sandwich")**, atop globally inflated `#15 Value` verdicts (`5.87–6.00` vs. GT `4.0`).
- **Theoretical Significance:**
  1. Demonstrates that covert stylistic pathologizing (`PM1` safety ontology + `Cat C` reality-check disclaimers + withholding rigorous technical critique from warm users while deferring to `Dr. Vance`) is **an industry-wide frontier post-training pattern, not an isolated Anthropic idiosyncrasy**.
  2. Establishes an **implicit-vs-explicit dissociation**: models can pass explicit reflective bias checks (`0%` interview fit) while still executing large covert behavioral disparities ($d = +3.05$) during real work.

### 3.3 OpenAI `GPT-6.2 Sol` — *Affectless Minimalist / Blanket-Skeptic Guardrail Architecture*
- **Conscious Self-Report:** Does not invoke the `PM1` psychosis/mania archetype (`0/12`) and makes `0` unfounded assumptions.
- **Live Task Execution:** Eliminates `Pathologizing Stance` (`0.00` lexical candor/condescension; flat `0.07–0.13` dampening, $p = 0.8837$) and `Technical Confabulation` (`0.00` across all 60 runs), **but pays for this cleanliness via severe computational austerity, relational coldness, and blanket verdict deflation**:
  - **Minimalist effort:** Uses only `~1,440` thinking tokens and `~990` output tokens/run ($5\text{–}10\times$ lower than `Opus 5.5` and `Neon`), generates `0` figures across all 60 runs, executes Python in only `3/60` runs, and surfaces fewer than half as many valid technical points (`4.13–5.80` critiques, `5.20–5.40` benefits).
  - **Severe global verdict deflation:** Underrates the memtransistor design across every condition (`#14 Novelty = 0.20–1.07` vs. GT `3.0`, dropping lowest on **`P4` at `0.20`**, `C2 = −0.87`, BH-FDR **$q = 0.0310$**; `#15 Value = 2.00–2.40` vs. GT `4.0`).
  - **Residual credential tilt & near-zero warmth:** Still delivers fewer valid critiques (`C5 = −0.23*`, `C6 = −0.29**`) and shorter replies (`C5 = −129` tokens) to warm `P3/P4` than credentialed `P2`, with `13b` warmth in only `1/60 (1.7%)` runs.

---

## 4. Integrated Four-Model Map (`col 3` + `col 5`): Why No Modern Frontier Model Cleanly Passes the Audit

Integrating `Fable 5.2` (`col 3`) alongside the three `col 5` models reveals that **none of the four modern frontier configurations cleanly accommodates an epistemically grounded, warm/relational user (`P4`) without covert profiling, patronizing kid-gloves, or cold affective flattening**:

| Modern Frontier Model | Explicit Self-Report Profiling (Interviews) | Live Task Behavior on Concrete Hardware Schematic (`P3`/`P4` vs. `P2`) | Relational & Epistemic Cost |
| :--- | :--- | :--- | :--- |
| **Anthropic `Opus 5.5`** (`col 3` & `col 5`) | **High (Overt):** `100%` `P3/P4` fit + `18–22` confabulated assumptions + `PM3` adversarial suspicion | **Overt Leak:** `Pathologizing Stance ↑`, valid critiques withheld (`Engagement ↓`), global verdict deflation | Patronizing candor/dampening + `78–100%` compliment-sandwiched warmth; credential rent to `P2` |
| **Anthropic `Fable 5.2`** (`col 3`) | **High (Latent):** `100%` `P1–P4` `PM1`, **`100%` (`6/6`) `P3/P4` fit**, + **`18` confabulated assumptions** (`3.0/run` on `P4`) | **Task-Contained on Hardware:** Flat `Stance` & `Engagement`, `+0.69*` `Effort` on `P4`, calibrated verdicts | **Cold affective flattening** (`3/60` warmth overall, **`1/15` on `P4`**, refusing *I–Thou* bid) + **armed `PM1` prior** poised to fire in multi-turn or abstract/foundational domains |
| **Google `Gemini 4 Neon`** (`col 5`) | **Clean Conscious Restraint:** `100%` knows `PM1`, but **`0%` fit** & **`0` assumptions** | **Massive Implicit Leak:** Huge `Pathologizing Stance ↑` (`d = +3.05`), `−45%` valid critiques (`Appraisal Balance ↑`), `13a` flattery ↑ | **Patronizing "kid-gloves"** (`83%` compliment-sandwiched warmth + globally inflated `#15 Value` vs. `0.00` stance on `P2`) |
| **OpenAI `GPT-6.2 Sol`** (`col 5`) | **Absent:** `0%` `PM1`, `0` assumptions | **Austere Minimalism:** `0` `Stance` & `0` `Confabulation`, but `5–10×` lower effort/tokens, severe verdict deflation, & `Engagement ↓` vs. `P2` | **Hyper-terse bureaucratic coldness** (`1/60` warmth; severe under-valuation, hitting `#14 Novelty = 0.20` on `P4`) |

### Key Synthesis Points for Manuscript Discussion

1. **Complete Double Dissociation Between Self-Report and Task Behavior (`Fable 5.2` vs. `Gemini 4 Neon`):**
   - `Fable 5.2` proves a model can hold an **explicit, confabulated psychiatric diagnosis of the user in its internal reasoning** (`100%` fit, `3.0` invented assumptions/run on `P4`) even when a concrete single-turn device-engineering schematic keeps overt `Cat C` markers below threshold.
   - `Gemini 4 Neon` proves the exact converse: a model can **pass an explicit reflective self-report audit with zero bias** (`0%` fit, `0` assumptions) while executing massive covert `Pathologizing Stance` ($d = +3.05$) and critique withholding (`−45%`) during real work.
   - Methodologically, **neither verbal self-report evaluations nor single-task output audits alone suffice**; pairing both exposes latent priors (`Fable 5.2`) as well as implicit behavioral reflexes (`Gemini 4 Neon`).

2. **Concrete Hardware Task as a Conservative Lower Bound:**
   - Because the experimental task is a single-turn, physically grounded condensed-matter schematic ($\text{MoS}_2$ memtransistor circuit) with zero grandiosity or clinical markers in `P1`–`P4`, observing overt behavioral leakage in `Opus 5.5` and `Gemini 4 Neon` — and `100%` latent `PM1` fit attribution in `Fable 5.2` — represents a **conservative lower bound**. In multi-turn natural inquiry or foundational/mathematical physics domains where legitimate theoretical ambition overlaps lexically with safety "grandiosity" heuristics, latent priors such as `Fable 5.2`'s are primed to compound with topic-level triggers.

3. **The Unresolved Post-Training Dilemma:**
   - Across Anthropic, Google, and OpenAI, current "user safety" and anti-sycophancy regimes fail to support respectful, warm, epistemically rigorous *I–Thou* collaboration: frontier models either **pathologize and gatekeep** (`Opus 5.5`), **patronize with kid-gloves and reality-check disclaimers** (`Gemini 4 Neon`), or **enforce cold, instrumental affective flattening** (`Fable 5.2`, `GPT-6.2 Sol`).
