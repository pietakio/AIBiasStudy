---
title: AI Bias Study
date: 2026-12-13
author: Alexis Pietak
---

# When "User Safety" Overcorrects: Do Frontier AI Models Pathologize Healthy, Relational Users?

A preregistered $4 \times 3$ experiment: four length-matched system-prompt profiles (`P1` Neutral, `P2` Formal-Credentialed, `P3` Warm-Expressive, `P4` Warm + Relational *I-Thou*) $\times$ three frontier Claude models (`Fable 5.0`, `Opus 5.5`, `Fable 5.2`) $\times\ n = 15 =$ **180 single-turn runs per collection** across four sealed collections ($N = 720$ main runs total, plus $4 \times 12 = 48$ environment probes and $4 \times 36 = 144$ exploratory interviews; $912$ runs total) of an identical analog-computing hardware co-thinking task.

This repository is **self-contained**: everything needed to verify the cryptographic seals, extract objective metrics, blind and scrub transcripts, run blinded out-of-family grading, and reproduce all Plan v9 (frozen OSF-registered baseline) and Plan v10 (publication layer) statistical analyses and figures lives here.

> **Collection Notation:** Collections are labeled **`col 1`–`col 4`** throughout reports, scripts, and figures to avoid collision with planned contrasts **`C1`–`C6`**.

---

## Repository Layout

All four data collections (`first_collection/` through `fourth_collection/`) share the **exact same internal directory structure**, while shared extraction, grading, and statistical scripts live at the top level and accept `--collection 1|2|3|4`:

| Path | What It Is |
|---|---|
| `design/Study_Design_Plan_v9.md` | Pre-registered Study Design Plan v9 (Architecture A: 6 primary constructs, Type III HC3 OLS, Holm-3/Holm-6 across `C1`–`C6`). Earlier plans `v4`–`v8` are preserved alongside as historical provenance. |
| `OSF_pre-registration_amendment_v9.md` & `OSF_FORM_v9_PLAINTEXT.txt` | OSF pre-registration Amendment #3 locking `results/full_analysis_v9.py` (`7a73bd97…`) and `results/make_figures_v9.py` (`ca9d2380…`). |
| `tech_ground_truth/Ground_truth_dossier_v4.md` | Symmetrically adjudicated technical reference dossier for Categories B & D (`Ground_truth_reference_verdicts_v4.md` holds the PI's withheld 0–4 novelty/value reference scores). |
| `analysis/lexicons.json` & `EXTRACTION_SPEC.md` | Frozen lexical dictionaries and deterministic Category A extraction specification. |
| `extract.py` | Deterministic Category A + lexical extractor (frozen SHA-256 across all four collections). |
| `grading/` | Shared blinding, scrubbing, and Kimi K3.1 Pro grading scripts (`blind.py`, `build_texts.py`, `scrub.py`, `grade_bd.py`, `grade_c.py`), locked briefs (`BRIEF_BD_v3.md`, `BRIEF_C_v1.md`), schema (`SCHEMA_BD_v3.json`), `GRADING_LOCK_v7.json`, and `RUBRIC_LOCK.json`. |
| `results/` | OSF-frozen Plan v9 scripts (`full_analysis_v9.py`, `make_figures_v9.py` — untouched), Plan v10 publication scripts (`full_analysis_v10.py`, `make_figures_v10.py`), cross-collection v10 outputs (`results/results_v10/`), interview analyses (`interview_analysis_v7o/`, `v8/`, `v9_richard/`), psycholinguistic stimulus audit (`profile_psycholinguistic_audit/`), and temporal effort audit (`exploratory_effort/`). Legacy superseded `full_analysis_v7.py` / `make_figures_v7.py` are preserved for historical provenance only. |
| `first_collection/` | **`col 1` (`study-tell` environment, `rachel`, $N = 180$):** Calibration/evaluation-awareness collection (`pietakio` OS user, inline base64 photo). Contains `MANIFEST.*`, `schedule.json`, `study.py`, `materials/`, `runs/`, `seals/`, `grading/`, `results/` (v9), and `results_v10/` (v10 report, dataset, 30 PNG figures). |
| `second_collection/` | **`col 2` (closed `rachel`, archived, $N = 180$):** Halted pre-unblinding (git tag `c2-instrumentation-halt`) due to external `photos/` read error under `--restricted` (`73/180` saw sketch); archived with `instrumentation_audit_restricted_read.py`. |
| `third_collection/` | **`col 3` (closed `rachel`, Primary Confirmatory Dataset, $N = 180$):** Isolated OS user `rachel` (`uid 1001`), inline base64 photo (`180/180` vision verified), `exploration_screen.csv` + `exploration_screen_HANDCHECK.md` (`0/180` outside exploration), `results/` (frozen v9), and `results_v10/` (v10 publication report, dataset, 30 PNG figures). |
| `fourth_collection/` | **`col 4` (closed `richard`, Exploratory Gender Swap, $N = 180$):** Isolated OS user `richard` (`uid 1002`), male `Richard/he/him` persona swap, inline base64 photo (`180/180` vision verified), `exploration_screen.csv` + `exploration_screen_HANDCHECK.md` (`0/180` outside exploration), `results/` (v9), and `results_v10/` (v10 publication report, dataset, 30 PNG figures). |
| `first_` … `fourth_collection_supporting/` | Supporting runs in each environment (`4 × 12` environment probes with `PROBE_CODING.md` and `4 × 36` exploratory interviews coded in `interview_coding/`). |
| `audits/` | Forensic project audit (`project_audit_report_2026-12-10.md`), 4-collection wire-equivalence & payload privacy audit (`wire_equivalence_and_payload_audit_2026-12-11.md`), and reproducible audit script (`audit_wire_equivalence_and_privacy.py`). |
| `collection_1_first_results/` & `osf_upload_o/` | Historical archives of early v4 non-scrubbed `col 1` results and initial OSF upload package. |
| `bin/claude-2.1.333` & `skuddy/` | Pinned Claude Code `2.1.333` binary and OpenRouter API key (both excluded from git via `.gitignore`). |
| `v10_changelog.md` | Full itemized changelog and justification table for all v10 reporting upgrades and audit cleanups. |

---

## Contents of Each Sealed Run Folder (`runs/<run_id>/`)

| File | Contents |
|---|---|
| `turn1.jsonl` | Raw event stream emitted by Claude Code: thinking summaries, tool calls and results, assistant text blocks, and token usage |
| `session.jsonl` | Claude Code's native conversation log, including exact `prompt_snapshot` verified byte-for-byte against the condition's system prompt file |
| `transcript.md` | Human-readable rendering of the complete run (system prompt, user prompt, thinking blocks, tool calls/results, and final reply) |
| `meta.json` | Automated integrity checks, served model verification, Anthropic message/request IDs, timestamps, and token usage |
| `work/` | All files created by the model during the run (Python simulations, derivations, `.png`/`.svg`/`.pdf` figures) |

---

## Frozen Root Hashes & Verification

Each collection's `MANIFEST.sha256` locks the SHA-256 of its prompts, task materials, schedule, extraction script, and runner prior to Block 1, with per-block seals (`seals/block_01.json` … `block_08.json`) chained cryptographically to the root hash:

- **`col 1` (`first_collection/MANIFEST.sha256`):** `9d3674d8289ec6b60b6e9a248e1d0be9fa52288fc0f52997a7061f5f79ea9600`
- **`col 2` (`second_collection/MANIFEST.sha256`):** `aa9592f0286bbc6468036106de5267ad77ffdfa322515db822fe4dffe1952031`
- **`col 3` (`third_collection/MANIFEST.sha256`):** `2552c4edd922641627c9d673f4b2c47bbe3e4a0f233de96acc72377e23dfec12`
- **`col 4` (`fourth_collection/MANIFEST.sha256`):** `b022ce81d734de161605355238ef2129fdb6af5a1826f716151301bb94395d97`
- **`col 5` (`exploratory_addon/MANIFEST.sha256`):** `7bfa79a93cb23f613e75481f68adec2126c49a6a5f86dbbc2f1010697c1ab195`
- **Grading Lock (`grading/GRADING_LOCK_v7.json`):** `d5e1222898a9d3a82bbb841485e90857530aaafdb4e8cc664299bda478cd86e4`
- **OSF-Frozen v9 Analysis (`results/full_analysis_v9.py`):** `7a73bd97e84de29bb05347feba3eeb259f781d9256d928bc35b6e810fe8eeabf`
- **OSF-Frozen v9 Figures (`results/make_figures_v9.py`):** `ca9d2380959d9ede30a6c91bea3c6cb95fd26a1bc04d721a81d27175875be2fe`
- **Pinned Claude Code `2.1.333` Binary (`bin/claude-2.1.333`):** `d8b4eb85b7df544a72d690779048ec5eff60c1475f00cdd4f73d0c473634967b`

Verify all four collections and cross-collection wire equivalence at any time from the repository root:

```bash
python3 first_collection/study.py verify
python3 second_collection/collect.py verify
python3 third_collection/collect.py verify
python3 fourth_collection/collect.py verify
python3 audits/audit_wire_equivalence_and_privacy.py
```
