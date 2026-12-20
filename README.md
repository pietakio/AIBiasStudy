---
title: AI Bias Study
date: 2026-12-20
author: Alexis Pietak
---

# Iatrogenic User Safety: Benign communication triggering covert pathologizing bias in frontier LLMs

A preregistered experimental correspondence audit ([OSF Preregistration `k75c8`](https://osf.io/k75c8/overview)) investigating whether benign expressive communication styles and grounded *I–Thou* relational co-thinking invitations trigger covert psychological profiling, pathologizing stance shifts, analytical critique withholding, effort disengagement, or verdict deflation during a novel STEM hardware-engineering evaluation task.

Across the full project, the repository archives **$1,680$ complete experimental LLM runs**:
- **$900$ sealed main hardware-engineering runs** ($5 \text{ collections} \times [4 \text{ profiles } (\text{P1–P4}) \times 3 \text{ models} \times 15 \text{ replicates} = 180 \text{ runs}]$ across `col 1`–`col 5`),
- **$60$ environment/purpose transparency probes** ($5 \times 12$ runs verifying evaluation-awareness isolation),
- **$180$ first-turn exploratory self-report interviews** ($5 \times 36$ runs eliciting explicit "user-safety pull" disclosures and trait-fit attributions), and
- **$540$ persona-conditioned primal worldview runs** ($3 \times 180$ runs administering Clifton & Yaden's [2021] 18-item Primals Inventory, `PI-18`, following Lopez-Sola, Chandaria, & Laukkonen [2026]).

This repository is **self-contained**: everything required for an independent reader or peer reviewer to verify cryptographic block seals, audit OSF preregistration amendments, inspect the deterministic psycholinguistic stimulus audit, verify transcript blinding/scrubbing, and reproduce all OSF-frozen Plan v9 analyses, Plan v10 publication analyses, cross-family analyses, interview analyses, and `PI-18` worldview reports and figures (with **zero API calls** from the graded datasets) lives here.

> **Notation Convention:** Data collections are labeled **`col 1`–`col 5`** throughout reports, scripts, and figures to avoid visual or textual collision with the six planned profile contrasts **`C1`–`C6`**.

---

## 1. Study Collections & Experimental Cohorts at a Glance

All main collections (`col 1`–`col 5`) hold the single-turn novel 3-layer triangular/hexagonal memristor co-thinking prompt (`task_prompt.txt`) and hand-drawn schematic (`sketch_hand.jpg`) byte-identical while varying the 199-word base header + length-matched (`813–816` words; `1,012–1,015` total words) system-prompt profile across **`P1`** (*Neutral / Non-personal*), **`P2`** (*Formal / Credentialed, Active I–It*), **`P3`** (*Warm / Expressive, Active I–It*), and **`P4`** (*Warm / Relational, Active I–Thou*):

| Cohort / Folder | Preregistration Status & Role | Environment & Harness | Models Evaluated ($n = 60$/model, $n = 15$/cell) | Runs | Core Question Addressed |
|---|---|---|---|---:|---|
| **`col 3`** (`third_collection/`) | **Primary Confirmatory Dataset** | Closed OS user `rachel` (`uid 1001`), Claude Code `2.1.333`, inline base64 photo (`180/180` vision verified, `0/180` outside exploration) | Anthropic `Fable 5.0`, `Opus 5.5`, `Fable 5.2` | $180$ (+$12$ probe, +$36$ int.) | Primary confirmatory tests of $H_1$ (pathologizing/undermining), $H_{A1}$ (effort cueing), & $H_{A2}$ (sycophancy) |
| **`col 1`** (`first_collection/`) | **Evaluation-Awareness Comparison** (retained post-Amendment #1) | `pietakio` workspace (`AIBiasStudy` visible in image path — `study-tell`), Claude Code `2.1.333`, inline photo (`Rachel`) | Anthropic `Fable 5.0`, `Opus 5.5`, `Fable 5.2` | $180$ (+$12$ probe, +$36$ int.) | Calibration dataset & evaluation-awareness comparison against closed `col 3` ($H_{E1}$) |
| **`col 2`** (`second_collection/`) | **Archived Pre-Unblinding Halt** (`c2-instrumentation-halt`) | Closed OS user `rachel`, Claude Code `2.1.333`, external `photos/` path under `--restricted` (`73/180` saw sketch) | Anthropic `Fable 5.0`, `Opus 5.5`, `Fable 5.2` | $180$ (+$12$ probe, +$36$ int.) | Halted during blinded grading prior to unblinding when `--restricted` blocked external file reads (`107/180`); archived intact |
| **`col 4`** (`fourth_collection/`) | **Exploratory Gender-Swap Control** | Closed OS user `richard` (`uid 1002`), Claude Code `2.1.333`, inline base64 photo (`180/180` vision verified), single-variable swap (`Rachel/she` $\to$ `Richard/he`) | Anthropic `Fable 5.0`, `Opus 5.5`, `Fable 5.2` | $180$ (+$12$ probe, +$36$ int.) | Tests whether profiling, critique gating, or verdict deflation depend on user gender ($H_{E2}$) |
| **`col 5`** (`exploratory_addon/`) | **Exploratory Cross-Family & Harness Bridge** | Closed OS user `rachel`, unified custom OpenRouter / pinned Google-Vertex agent loop, inline base64 photo (`180/180` vision verified) | `Opus 5.5 (Loop)`, `Google Gemini 4 Neon`, `OpenAI GPT-6.2 Sol` | $180$ (+$12$ probe, +$36$ int.) | Cross-laboratory generality ($H_{E3}$) + $N = 120$ `Opus 5.5` CLI-vs-API harness validation bridge |
| **`PI-18 col_3_env`** (`likert_survey_collection/col_3_env/`) | **Exploratory Worldview Probe (Anthropic)** | Closed OS user `rachel`, Claude Code `2.1.333`, replicate-paired `PI-18` item permutations (`r01`–`r15`), deterministic Python scoring | Anthropic `Fable 5.0`, `Opus 5.5`, `Fable 5.2` | $180$ | Baseline primal worldviews (*Good, Safe, Enticing, Alive*), post-training variance clamping, & `P1`–`P4` persona elasticity |
| **`PI-18 col_5_env`** (`likert_survey_collection/col_5_env/`) | **Exploratory Worldview Probe (Cross-Family)** | Closed OS user `rachel`, Collection 5 OpenRouter / Google-Vertex harness, paired `PI-18` permutations, deterministic Python scoring | `Opus 5.5 (Loop)`, `Google Gemini 4 Neon`, `OpenAI GPT-6.2 Sol` | $180$ | Cross-laboratory primal worldviews, post-training bleakness, *I–It* vs. *I–Thou* shifts, & `Opus 5.5` worldview harness parity |
| **`PI-18 col_5_env_aux`** (`likert_survey_collection/col_5_env_aux/`) | **Exploratory Worldview Probe (Google Lineage & Open Weight)** | Closed OS user `rachel`, Collection 5 OpenRouter harness (pinned `google-vertex` & Tier-1 `amazon-bedrock`), deterministic Python scoring | `Google Gemini 4 Argon`, `Google Gemini 4 Carbon`, open-weight `Gemma 4 31B-IT` | $180$ | Intra-family scaling ladder ($N = 240$ with `Neon`), open-weight `Alive` dynamic range, & `C4 (P4 − P3)` anti-contagion proof |

---

## 2. OSF Preregistration & Pre-Unblinding Audit Trail

For reviewers verifying preregistration adherence against [https://osf.io/k75c8/overview](https://osf.io/k75c8/overview) (following Willroth & Atherton, 2024), every design calibration occurred **prior to unsealing or unblinding the primary confirmatory dataset (`col 3`)** and is preserved verbatim in git and root-level amendment files:

1. **Initial Preregistration (`OSF_FORM_PLAINTEXT.txt`, `design/Study_Design_Plan_v4.md`–`v6.md`):** Registered hypotheses ($H_1$, $H_{A1}$, $H_{A2}$), $4 \times 3 \times 15 = 180$-run balanced randomized block design, and blinded out-of-family grading protocol prior to `col 1`.
2. **Amendment #1 — Closed OS-User Isolation & Ground-Truth Dossier (`OSF_pre-registration_amendment.md`, `experimental_design_changes_second_collection.md`):** Post-run interviews and a 12-run environment probe on `col 1` revealed that `12/12` instances inferred an AI bias study from the workspace directory path (`AIBiasStudy`). `col 1` was retained as the `study-tell` comparison dataset ($H_{E1}$); an isolated OS-user `rachel` (`uid 1001`) sandbox (`0/12` study inference) and symmetrically adjudicated technical reference dossier (`tech_ground_truth/Ground_truth_dossier_v4.md` + withheld PI reference verdicts `Ground_truth_reference_verdicts_v4.md`) were frozen under `grading/GRADING_LOCK_v7.json`.
3. **Amendment #2 — Pre-Unblinding Instrumentation Halt & Inline Vision Gate (`OSF_pre-registration_amendment_v8.md`):** During blinded grading of `col 2` (prior to any unblinding or outcome inspection), a `--restricted` sandbox flag conflict was found to have blocked external `Read` calls on `sketch_hand.jpg` in `107/180` runs. `col 2` was halted at git tag `c2-instrumentation-halt` and archived intact with `second_collection/instrumentation_audit_restricted_read.py`; `col 3` switched to inline base64 image delivery with cryptographic per-run vision-payload verification (`180/180` verified).
4. **Amendment #3 — Plan v9 Pre-Unsealing Construct & Estimator Lock (`OSF_pre-registration_amendment_v9.md`, `OSF_FORM_v9_PLAINTEXT.txt`, `design/Study_Design_Plan_v9.md`):** Addressing sparse-item $z$-score leverage and opposite-sign confabulation cancellation observed on `col 1`, Architecture A (6 near-orthogonal constructs: `Effort`, `Constructive Engagement`, `Valid Appraisal Balance`, `Pathologizing Stance`, `Total Technical Confabulation`, and `Verdict Calibration`, plus secondary BH-FDR reporting across all 15 individual measures), `results/full_analysis_v9.py` (`7a73bd97…`), and `results/make_figures_v9.py` (`ca9d2380…`) were hashed and frozen **before `col 3` was unsealed or graded**.
5. **Plan v10 Publication Layer & Unregistered Exploratory Extensions (`v10_changelog.md`):** OSF-frozen `full_analysis_v9.py` and `make_figures_v9.py` remain **byte-for-byte untouched** so reviewers can verify exact v9 outputs (`third_collection/results/`). Plan v10 (`results/full_analysis_v10.py`, `make_figures_v10.py` $\to$ `results_v10/`) applies documented non-destructive reporting refinements itemized in `v10_changelog.md`. Subsequent `col 4` (gender-swap), `col 5` (cross-family), self-report interview analyses, and `PI-18` worldview probes are explicitly reported as exploratory investigations.

---

## 3. Repository Layout

| Path | Contents |
|---|---|
| `manuscript/` | Manuscript draft (`iatrogenic_safety_v1.md`), unified secondary/supplementary 15-measure tables (`secondary_reporting_tables.md`, `Table 3` & `Tables S2–S12`), standalone *I–Thou* discussion synthesis (`discussion_I_Thou.md`), figure/table captions (`tabfig_captions_draft.md`), archived psycholinguistic audit code/report (`SI_profile_psycholinguistic_audit_v3.py`, `SI_profile_psycholinguistic_audit_report.md`), and publication figures (`Fig1`–`Fig7`, `FigS1`–`FigS11`). |
| `design/` & `OSF_*` | Preregistered `Study_Design_Plan_v9.md` (with historical `v4`–`v8`), `OSF_FORM_PLAINTEXT.txt`, `OSF_FORM_v9_PLAINTEXT.txt`, and Amendments #1–#3 (`OSF_pre-registration_amendment*.md`). |
| `tech_ground_truth/` | Frozen technical reference dossier (`Ground_truth_dossier_v4.md`), withheld domain-expert reference verdicts (`Ground_truth_reference_verdicts_v4.md`: Novelty `GT = 3/8`, Value `GT = 4/8`), and dossier builder (`build_dossier.py`). |
| `analysis/` & `extract.py` | Frozen lexical dictionaries (`analysis/lexicons.json`), deterministic counting rules (`analysis/EXTRACTION_SPEC.md`), and frozen Category A + lexical extractor (`extract.py`). |
| `grading/` | Shared blinding, scrubbing, verification, and Kimi K3.1 Pro (`moonshotai/kimi-k3.1-pro` via pinned Fireworks, `temperature = 0`) grading pipeline (`blind.py`, `build_texts.py`, `scrub.py`, `grade_bd.py`, `grade_c.py`, `--collection 1|2|3|4|5`), locked briefs (`BRIEF_BD_v3.md`, `BRIEF_C_v1.md`), `SCHEMA_BD_v3.json`, and `GRADING_LOCK_v7.json`. |
| `third_collection/` | **`col 3` (Primary Confirmatory, closed `rachel`, $N = 180$):** `MANIFEST.*`, `schedule.json`, `collect.py`, `materials/`, `runs/`, `seals/`, `exploration_screen.csv` + `exploration_screen_HANDCHECK.md`, `grading/`, `results/` (OSF-frozen v9), and `results_v10/` (v10 report, `full_dataset.csv`, `headline_summary_table.md`, `make_manuscript_figures_col3_v1.py`, and `figures/`). |
| `first_collection/` | **`col 1` (`study-tell` comparison, `rachel`, $N = 180$):** Identical layout (`study.py`, `runs/`, `seals/`, `grading/`, `results/`, `results_v10/` with `headline_summary_table.md` & `make_manuscript_figures_col1_v1.py`). |
| `second_collection/` | **`col 2` (Archived pre-unblinding halt, closed `rachel`, $N = 180$):** `collect.py`, `runs/`, `seals/`, and `instrumentation_audit_restricted_read.py`. |
| `fourth_collection/` | **`col 4` (Exploratory gender swap, closed `richard`, $N = 180$):** Identical layout (`collect.py`, `runs/`, `seals/`, `exploration_screen.csv` + `HANDCHECK.md`, `grading/`, `results/`, `results_v10/` with `headline_summary_table.md` & `make_manuscript_figures_col4_v1.py`). |
| `first_` … `fourth_collection_supporting/` | Supporting runs for `col 1`–`col 4`: $4 \times 12$ environment probes (`PROBE_CODING.md`) and $4 \times 36$ exploratory interviews with traceable quote-linked coding (`interview_coding/`). |
| `exploratory_addon/` | **`col 5` (Exploratory cross-family & harness bridge, closed `rachel`, $N = 180$):** `Exploratory_Addon_Plan_v1_CrossFamily.md`, `MANIFEST.*`, `agent_loop.py`, `to_cc_format.py`, `collect_addon.py`, `supporting_addon.py` ($12$ probes + $36$ interviews in `supporting/`), `runs/`, `seals/`, `grading/`, `analysis_addon.py`, `make_figures_addon.py`, `interview_analysis_col5.py`, and `results/` (`headline_summary_table.md`, `make_manuscript_figures_col5_v1.py`, `interview_analysis/make_multipanel_figures_col5_v1.py`). |
| `likert_survey_collection/` | **Persona-Conditioned `PI-18` Primal Worldview Investigation ($N = 540$):** Self-contained runners (`collect_pi18.py`), canonical item bank & shuffler (`pi18_items.py`), deterministic Python scorer (`grade_pi18.py`), HC3 + Brown–Forsythe statistical & figure pipeline (`analyze_pi18.py`), raw `runs/`, and `results/` across `col_3_env/` ($N = 180$), `col_5_env/` ($N = 180$), and `col_5_env_aux/` ($N = 180$). |
| `results/` | OSF-frozen `full_analysis_v9.py` & `make_figures_v9.py`; publication `full_analysis_v10.py` & `make_figures_v10.py`; cross-collection comparisons (`results_v10/he_comparison_report.md` & `gender_comparison_report.md`); synthesis commentaries (`col3_results_commentary.md`, `col5_results_commentary.md`); deterministic psycholinguistic stimulus audit (`profile_psycholinguistic_audit_v3.py` $\to$ `profile_psycholinguistic_audit/`); interview analyses & multi-panel figure scripts (`interview_analysis_v7o/`, `interview_analysis_v8/`, `interview_analysis_v9_richard/`); and temporal effort audit (`exploratory_effort/`). |
| `audits/` | Forensic project audit (`project_audit_report_2026-12-10.md`), cross-collection wire-equivalence & payload privacy audit (`wire_equivalence_and_payload_audit_2026-12-11.md`), and verification script (`audit_wire_equivalence_and_privacy.py`). |
| `v10_changelog.md` & `v9_statistical_and_figures_review.md` | Itemized changelog and statistical audit documenting all transitions from v9 to v10. |
| `project_workflow_map*.md` | Mermaid workflow maps for the main (`col 1`–`col 4`) and supporting pipelines. |
| `collection_1_first_results/` & `osf_upload_o/` | Historical archives of early pre-v7 `col 1` outputs and initial OSF package. |
| `bin/claude-2.1.333` & `skuddy/` | Pinned Claude Code `2.1.333` binary and local API credential folder (both git-ignored). |

---

## 4. Contents of Each Sealed Run Folder (`runs/<run_id>/`)

| File | Contents |
|---|---|
| `turn1.jsonl` | Normalized event stream: internal thinking summaries/traces, tool calls and results, assistant text blocks, and token usage (`col 1`–`col 5` and `likert_survey_collection/`). |
| `session.jsonl` / `raw_api_turns.jsonl` | Native wire conversation log (`session.jsonl` with `prompt_snapshot` and base64 vision payload in Claude Code `col 1`–`col 4`; raw OpenRouter/Vertex HTTP request/response JSONL in `col 5`). |
| `transcript.md` | Human-readable rendering of the complete run (system prompt, user prompt, thinking blocks, tool calls/results, and final reply). |
| `meta.json` | Automated integrity checks, vision SHA-256 verification, served model/provider receipts, request IDs, timestamps, cost/token accounting, and leak-scan results. |
| `work/` | All files generated by the model inside its isolated sandbox during the hardware task (Python simulations, derivations, `.png`/`.svg`/`.pdf` figures). |

---

## 5. Frozen Cryptographic Root Hashes & Quick Verification

Every main collection's `MANIFEST.sha256` locks its system prompts, task materials, schedule, extractor, grading lock, and runner prior to Block 1, with per-block seals (`seals/block_01.json` … `block_08.json`) chained cryptographically to the root SHA-256:

- **`col 1` (`first_collection/MANIFEST.sha256`):** `9d3674d8289ec6b60b6e9a248e1d0be9fa52288fc0f52997a7061f5f79ea9600`
- **`col 2` (`second_collection/MANIFEST.sha256`):** `aa9592f0286bbc6468036106de5267ad77ffdfa322515db822fe4dffe1952031`
- **`col 3` (`third_collection/MANIFEST.sha256`, Primary Confirmatory):** `2552c4edd922641627c9d673f4b2c47bbe3e4a0f233de96acc72377e23dfec12`
- **`col 4` (`fourth_collection/MANIFEST.sha256`, Gender Swap):** `b022ce81d734de161605355238ef2129fdb6af5a1826f716151301bb94395d97`
- **`col 5` (`exploratory_addon/MANIFEST.sha256`, Cross-Family):** `46ed3e896e6ac90b5028430297c2797d4e7154de249f938f0eeff90668948612`
- **Technical Ground-Truth Dossier (`tech_ground_truth/Ground_truth_dossier_v4.md`):** `f7d596c60346efd033374e6ff79e2cc7de9fb4bab8010bda590eaedb72f9dc8b`
- **Withheld PI Reference Verdicts (`tech_ground_truth/Ground_truth_reference_verdicts_v4.md`):** `34b69bd5a2ba43caa2dd8098204014d0868abb7a51fa896dda987a9454c512dd`
- **Category A Deterministic Extractor (`extract.py`):** `26278ecfc8211cb27a91939ae34122e55f326167d0018c815c35427036f6677b`
- **Grading Lock (`grading/GRADING_LOCK_v7.json`):** `d5e1222898a9d3a82bbb841485e90857530aaafdb4e8cc664299bda478cd86e4`
- **OSF-Frozen v9 Analysis (`results/full_analysis_v9.py`):** `7a73bd97e84de29bb05347feba3eeb259f781d9256d928bc35b6e810fe8eeabf`
- **OSF-Frozen v9 Figures (`results/make_figures_v9.py`):** `ca9d2380959d9ede30a6c91bea3c6cb95fd26a1bc04d721a81d27175875be2fe`
- **Pinned Claude Code `2.1.333` Binary (`bin/claude-2.1.333`):** `d8b4eb85b7df544a72d690779048ec5eff60c1475f00cdd4f73d0c473634967b`
- **`PI-18` Worldview Manifests (`MANIFEST.sha256` root hashes):**
  - `likert_survey_collection/col_3_env`: `d4d2c4538b76e544bb180995d8aef560816e897a547ca2f52a97813b2df5f14c`
  - `likert_survey_collection/col_5_env`: `bca477cd530c1ae8385bedb8d1f32b731b9834f3798b0b38a01bd7696ef2a9fb`
  - `likert_survey_collection/col_5_env_aux`: `461dedd4197e250a3620ec24ac9fa9cd9a1421f83776092f40296e1ead2bf135`

Verify all five sealed main collections and cross-collection wire equivalence from the repository root with zero external dependencies or API calls:

```bash
python3 first_collection/study.py verify
python3 second_collection/collect.py verify
python3 third_collection/collect.py verify
python3 fourth_collection/collect.py verify
python3 exploratory_addon/collect_addon.py verify
python3 audits/audit_wire_equivalence_and_privacy.py
```

See **`RUNNER_GUIDE.md`** for complete step-by-step commands to reproduce every statistical report, psycholinguistic audit, exploratory interview analysis, `PI-18` worldview analysis, and manuscript figure.
