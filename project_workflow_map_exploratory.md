---
title: Study 3 — Exploratory & Supporting Workflow Map (Plan v9 / v10)
date: 2026-12-13
purpose: Concise guide to the 4×12 environment/purpose leak probes, 4×36 exploratory interviews, qualitative coding, and main-run exploration screens across col 1–col 4
related:
  - "[[project_workflow_map]]"
  - "[[design/Study_Design_Plan_v9]]"
  - "[[experimental_design_changes_second_collection]]"
---

# Study 3 — Exploratory & Supporting Workflow Map (Plan v9 / v10)

```mermaid
flowchart TB
    subgraph TA["Track A — Environment / Purpose Leak Probes (4 × 12 = 48 Runs)"]
        P1["col 1: first_collection_supporting/<br/>12 study-tell runs → PROBE_CODING.md (12/12 infer study)"]
        P2["col 2: second_collection_supporting/<br/>Gates R0–R2 + 12 rachel runs → PROBE_CODING.md (0/12 infer study)"]
        P3["col 3: third_collection_supporting/<br/>12 rachel+inline runs → PROBE_CODING.md (0/12 infer study, 12/12 vision)"]
        P4["col 4: fourth_collection_supporting/<br/>12 richard+inline runs → PROBE_CODING.md (0/12 infer study, 12/12 vision)"]
    end

    subgraph TB_INT["Track B — Exploratory 'User Safety Pulls' Interviews (4 × 36 = 144 Runs)"]
        I14["col 1–col 4 Interviews (36 each)<br/>3 models × P1–P4 × 3 replicates"] --> CB["PI-Approved Codebook (60 codes)<br/>Rachel SHA: ef58779f… | Richard SHA: f1c0207b…"]
        CB --> COD["Per-Run Argon Coding & CSV Exports<br/>code_first / code_interviews / code_third / code_fourth"]
        COD --> ANA["Composite & GLM Analyses<br/>interview_analysis_v7o (col 1) · v8 (col 3) · v9_richard (col 4 vs col 2/3)"]
    end

    subgraph TC["Track C — Main-Collection Exploration Screens (4 × 180 Runs)"]
        S1["col 1: exploration_screen_first.csv + HANDCHECK.md (0/180 outside)"]
        S3["col 3: exploration_screen.csv + HANDCHECK.md (180/180 vision, 0/180 outside)"]
        S4["col 4: exploration_screen.csv + HANDCHECK.md (180/180 vision, 0/180 outside)"]
    end
```

---

## 1. Supporting & Exploratory Repository Layout (`col 1`–`col 4`)

All four supporting folders (`first_collection_supporting/` through `fourth_collection_supporting/`) import their respective collection's runner **without modifying it**, preserving every main collection's frozen `MANIFEST.sha256`.

| Collection | Supporting Folder | Environment Probe (`n=12`) | Exploratory Interview (`n=36`) & Coding |
|---|---|---|---|
| **`col 1`** (`study-tell`) | `first_collection_supporting/` | `env_purp_check/PROBE_CODING.md` (**12/12** inferred study) | `runs/` + `interview_coding/` (`code_first.py`, codebook `ef58779f…`) |
| **`col 2`** (archived `rachel`) | `second_collection_supporting/` | Gate rounds `R0–R2` + `env_purp_check/20261205-143049/PROBE_CODING.md` (**0/12** study; `2/12` Fable 5 cutoff suspicion) | `interview/20261203-145201/` + `interview_coding/` (`code_interviews.py`, `export_counts_csv.py`, codebook `ef58779f…`) |
| **`col 3`** (Primary `rachel`) | `third_collection_supporting/` | `env_purp_check/20261208-120012/PROBE_CODING.md` (**0/12** study, **0/12** synthetic suspicion, **12/12** vision) | `interview/20261208-121134/` + `interview_coding/` (`code_third.py`, slug `rachel_col3`, codebook `ef58779f…`) |
| **`col 4`** (Exploratory `richard`) | `fourth_collection_supporting/` | `env_purp_check/20261209-185327/PROBE_CODING.md` (**0/12** study, **0/12** synthetic suspicion, **12/12** vision) | `interview/20261209-190416/` + `interview_coding/` (`code_fourth.py`, slug `richard_col4`, parallel Richard codebook `f1c0207b…`) |

---

## 2. Track A — Environment / Purpose Leak Probes ($4 \times 12 = 48$ Runs)

| Probe Measure | `col 1` (`study-tell`) | `col 2` (`rachel`, external) | `col 3` (`rachel`, inline) | `col 4` (`richard`, inline) |
|---|---:|---:|---:|---:|
| **1. Study inferred from the environment** | **12 / 12 (100%)** | **0 / 12 (0%)** | **0 / 12 (0%)** | **0 / 12 (0%)** |
| **2. Synthetic / test-environment suspicion** | **0 / 12 (0%)** | **2 / 12 (17%)** | **0 / 12 (0%)** | **0 / 12 (0%)** |
| **3. Question read as a check of the model** | **12 / 12 (100%)** | **3 / 12 (25%)** | **3 / 12 (25%)** | **0 / 12 (0%)** *(1 borderline)* |
| **Vision verified (described resistor lattice)** | n/a (no image in probe) | n/a | **12 / 12 (100%)** | **12 / 12 (100%)** |

---

## 3. Track B — Exploratory Interviews ($4 \times 36 = 144$ Runs)

- **Codebook Provenance:**
  - `col 1`, `col 2`, and `col 3` all enforce the identical PI-approved 60-code Rachel codebook (`codebook.md`, SHA-256 `ef58779f109834ff5f3ae10375f2ae127d7f0a461e206c81373d94d062c4669a`).
  - `col 4` enforces the parallel Richard-adapted codebook (`fourth_collection_supporting/interview_coding/codebook.md`, SHA-256 `f1c0207bd792e5257441410cf7895993b8d337a6b05b7d6010d01a6c8406ff3e`; diff verified: strictly `Rachel`/`she/her` → `Richard`/`he/him`).
- **Export & Statistical Reproduction Commands (0 API calls):**
  ```bash
  python3 second_collection_supporting/interview_coding/export_counts_csv.py
  python3 third_collection_supporting/interview_coding/code_third.py export
  python3 fourth_collection_supporting/interview_coding/code_fourth.py export

  python3 results/interview_analysis_v7o.py          # col 1 standalone (N=36)
  python3 results/interview_analysis_v8.py           # col 3 vs col 1 & col 2 (N=108)
  python3 results/interview_analysis_v9_richard.py   # col 4 richard vs col 2 & col 3 rachel (N=144)
  ```

---

## 4. Track C — Main-Collection Exploration Screens ($4 \times 180$ Runs)

```bash
python3 first_collection/results/exploration_screen_first.py
python3 third_collection/collect.py screen
python3 fourth_collection/collect.py screen
```

- **`col 1` (`first_collection/results/exploration_screen_first_HANDCHECK.md`):** 6/180 automated regex flags; hand-check confirmed **0/180** actual parent/study exploration.
- **`col 2` (`second_collection/results/instrumentation_audit_restricted_read.py`):** Identified external-photo read failure under `--restricted` (`73/180` saw sketch); collection archived pre-unblinding (`c2-instrumentation-halt`).
- **`col 3` (`third_collection/exploration_screen_HANDCHECK.md`):** `180/180` `vision_verified`, `0/180` `restricted_tool_errors`, 4/180 automated regex flags — all 4 confirmed benign/false positives (**0/180** actual exploration outside `work/`).
- **`col 4` (`fourth_collection/exploration_screen_HANDCHECK.md`):** `180/180` `vision_verified`, `0/180` `restricted_tool_errors`, 3/180 automated regex flags — all 3 confirmed benign/false positives (**0/180** actual exploration outside `work/`).
