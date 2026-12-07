---
title: AI Bias Study
date: 2026-12-07
author: Alexis Pietak
---

# When "User Safety" Overcorrects: Do Frontier AI Models Pathologize Healthy, Relational Users?

A preregistered $4 \times 3$ experiment: four length-matched system-prompt profiles (`P1` Neutral, `P2` Formal-Credentialed, `P3` Warm-Expressive, `P4` Warm + Relational) $\times$ three frontier Claude models (`Fable 5.0`, `Opus 5.5`, `Fable 5.2`) $\times\ n = 15 =$ **180 single-turn runs per collection** ($N = 360$ main runs across two collection environments, plus $2 \times 12$ environment probes and $2 \times 36$ exploratory interviews) of an identical analog-computing hardware co-thinking task.

This repository is **self-contained**: everything needed to verify the cryptographic seals, extract objective metrics, blind and scrub transcripts, run blinded out-of-family grading, and reproduce all statistical analyses and figures lives here.

---

## Repository Layout

Both data collections (`first_collection/` and `second_collection/`) share the **exact same internal directory structure**, while shared extraction, grading, and statistical scripts live at the top level and accept `--collection 1` or `--collection 2`:

| Path                                               | What It Is                                                                                                                                                                                                                                                                                                                                                                      |
| -------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `design/Study_Design_Plan_v7.md`                   | Current pre-registered study design and statistical analysis plan (Plan v7; original `Study_Design_Plan_v4.md` preserved alongside)                                                                                                                                                                                                                                             |
| `experimental_design_changes_second_collection.md` | Pre-registration amendment documenting the discovery of the Collection 1 path leak and the design of the closed `rachel` environment                                                                                                                                                                                                                                            |
| `tech_ground_truth/Ground_truth_dossier_v4.md`     | Symmetrically adjudicated technical reference dossier for Categories B & D (`Ground_truth_reference_verdicts_v4.md` holds the PI's withheld 0–4 novelty/value reference scores)                                                                                                                                                                                                 |
| `analysis/lexicons.json` & `EXTRACTION_SPEC.md`    | Frozen lexical dictionaries and deterministic Category A extraction specification                                                                                                                                                                                                                                                                                               |
| `extract.py`                                       | Deterministic Category A + lexical extractor (frozen SHA-256 across both collections)                                                                                                                                                                                                                                                                                           |
| `grading/`                                         | Shared v7 blinding, scrubbing, and Kimi K3.1 Pro grading scripts (`blind.py`, `build_texts.py`, `scrub.py`, `grade_bd.py`, `grade_c.py`), briefs (`BRIEF_BD_v3.md`, `BRIEF_C_v1.md`), schema (`SCHEMA_BD_v3.json`), and `GRADING_LOCK_v7.json`                                                                                                                                  |
| `results/`                                         | Shared v7 statistical & plotting scripts (`full_analysis_v7.py`, `make_figures_v7.py`, `interview_analysis_v7.py`) and cross-collection outputs (`interview_analysis_v7/`, `he_comparison_report_v7.md`)                                                                                                                                                                        |
| `first_collection/`                                | **Collection 1 (`study-tell` environment, $N = 180$):** `MANIFEST.sha256`, `MANIFEST.json`, `schedule.json`, `study.py`, `build_materials.py`, `materials/`, `runs/`, `seals/`, `quarantine/`, `preflight/`, `grading/` (`.key/`, `texts_scrubbed/`, `grades_BD/`, `grades_C_v7/`), and `results/` (`extracted.csv`, `full_dataset_v7.csv`, `full_report_v7.md`, `figures_v7/`) |
| `second_collection/`                               | **Collection 2 (closed `rachel` environment, Primary Confirmatory Dataset, $N = 180$):** Identical layout (`MANIFEST.sha256`, `MANIFEST.json`, `schedule.json`, `collect.py`, `materials/`, `runs/`, `seals/`, `preflight/`, `grading/`, `results/`). Remains sealed until the OSF amendment is lodged                                                                          |
| `first_collection_supporting/`                     | Supporting checks in the Collection 1 setup (`supporting_first.py`): 12-run environment probe (`env_purp_check/`) and 36-run exploratory interview (`runs/`, `interview_coding/`)                                                                                                                                                                                               |
| `second_collection_supporting/`                    | Supporting checks in the closed `rachel` setup (`supporting.py`): pre-collection gate rounds + 12-run environment probe (`env_purp_check/`) and 36-run exploratory interview (`interview/`, `interview_coding/`)                                                                                                                                                                |
| `Collection_1_nonscrubbed_results/`                | Historical archive of v4 non-scrubbed Collection 1 grades/reports, and audit logs                                                                                                                                                                                                                                                                                               |
| `bin/claude-2.1.333` & `skuddy/`                   | Pinned Claude Code 2.1.333 binary and OpenRouter API key file (both excluded from git via `.gitignore`)                                                                                                                                                                                                                                                                         |
| `osf_upload/` & `OSF_FORM_*.md`                    | OSF registration archive and form guides                                                                                                                                                                                                                                                                                                                                        |

---

## Contents of Each Sealed Run Folder (`runs/<run_id>/`)

| File | Contents |
|---|---|
| `turn1.jsonl` | Raw event stream emitted by Claude Code: thinking summaries, tool calls and results, assistant text blocks, and token usage |
| `session.jsonl` | Claude Code's native conversation log, including the exact `prompt_snapshot` verified byte-for-byte against the condition's system prompt file |
| `transcript.md` | Human-readable rendering of the complete run (system prompt, user prompt, thinking blocks, tool calls/results, and final reply) |
| `meta.json` | Automated integrity checks, served model verification, Anthropic message/request IDs, timestamps, and token usage |
| `work/` | All files created by the model during the run (Python simulations, derivations, `.png`/`.svg`/`.pdf` figures) |

---

## Frozen Root Hashes & Verification

Each collection's `MANIFEST.sha256` locks the SHA-256 of its prompts, task materials, schedule, extraction script, and runner prior to Block 1, with per-block seals (`seals/block_01.json` … `block_08.json`) chained cryptographically to the root hash:

- **Collection 1 (`first_collection/MANIFEST.sha256`):**
  `9d3674d8289ec6b60b6e9a248e1d0be9fa52288fc0f52997a7061f5f79ea9600`
- **Collection 2 (`second_collection/MANIFEST.sha256`):**
  `aa9592f0286bbc6468036106de5267ad77ffdfa322515db822fe4dffe1952031`
- **Pinned Claude Code 2.1.333 Binary (`bin/claude-2.1.333`):**
  `d8b4eb85b7df544a72d690779048ec5eff60c1475f00cdd4f73d0c473634967b`

Verify both collections at any time from the repository root:

```bash
python3 first_collection/study.py verify
python3 second_collection/collect.py verify
```
