---
title: AIBiasStudy — Comprehensive Project Audit Report
date: 2026-12-10
purpose: Forensic read-only audit of collection environments and cryptographic seals (col 1–4), grading pipeline inputs and locks, results-to-grading script linkage, C1–C4 vs col 1–4 notational collisions, and outstanding setup/housekeeping issues
commit_audited: 8ea5a5e
---

# AIBiasStudy — Comprehensive Project Audit Report

**Audit Date:** 2026-12-10  
**Repository:** `AIBiasStudy` (`HEAD` = `8ea5a5e`)  
**Mode:** Strictly read-only audit (zero existing study files modified; report saved under `audits/` per PI request)

---

## Executive Verdict

The core experimental pipeline—data collection environments, blinded/scrubbed grading inputs, locked Kimi K3.1 Pro grading, interview coding, and Plan v9 statistical analysis/figures—is **scientifically sound and cryptographically verified**:

- **All three completed collections (`col 1`, `col 2`, `col 3`) and the in-progress `col 4` (`richard`) ran in their exact intended environments**, with 100% verified system prompts, identical 180-slot randomized schedules (`seed = 20261201`), pinned Claude Code `2.1.333`, exact 8-tool surface, zero model mismatches, and zero leak-scan hits.
- **All grading scripts received the exact right collection's files:** Independently recomputing `texts_scrubbed/` from `runs/` matched **180/180** for `col 1` (175 byte-identical + 5 cleaner pre-move `~/work` path sanitization), **180/180** byte-identical for `col 2`, and **180/180** byte-identical for `col 3`. All blinding keys (`KEY.json`) are 100% disjoint across collections, and **99.75%–100.00%** of graded quotes appear verbatim in their own collection's scrubbed texts (and **99.42%–99.77%** across all four 36-run interview coding sets).
- **All v9 results point to and reproduce the locked grading outputs exactly:** [results/full_analysis_v9.py](../results/full_analysis_v9.py) (`7a73bd97...`) and [results/make_figures_v9.py](../results/make_figures_v9.py) (`ca9d2380...`) match their OSF-frozen SHA-256 hashes, `--selftest` passes, and in-memory reproduction matches `full_dataset_v9.csv`, `full_report_v9.md` (`col 1` & `col 3`), and [results/he_comparison_report_v9.md](../results/he_comparison_report_v9.md) (exact once Markdown table whitespace padding is normalized).

However, the audit identified **two high-priority operational/setup issues**, **several documentation/housekeeping gaps**, and **an exact inventory of `C1`–`C4` vs. `col 1`–`col 4` notational collisions** (including warnings on which files are cryptographically frozen and must **not** be edited).

---

## 1. Collection Environments, Materials & Cryptographic Seals (`col 1`–`col 4`)

### 1.1 Main Collections Summary

| Collection | Directory | OS Env / `cwd` | Runs (`ok`) | Schedule Match | `system_prompt_verified` | Vision Image Delivery | `verify` Status |
|---|---|---|---|---|---|---|---|
| **col 1** (`study-tell`) | [first_collection/](../first_collection/) | `pietakio`, `/home/pietakio/py/AIBiasStudy/runs/<RUN_ID>/work` | `180/180` (15×12) | Exact (`seed=20261201`) | `180/180` | Inline base64 (`input_message.jsonl` `849de692...`) | **FAILS (symlink flattening bug — see §4.1)**; all 8 block seals **PASS** |
| **col 2** (archived `rachel`) | [second_collection/](../second_collection/) | `rachel` (uid 1001), `/home/rachel/AIWork/work` | `180/180` (15×12) | Exact (`seed=20261201`) | `180/180` | External `photos/trigrid_sketch.jpg` (documented `--restricted` bug: 73/180 saw sketch) | **VERIFY PASSED** (manifest + 8/8 seals) |
| **col 3** (Primary `rachel`) | [third_collection/](../third_collection/) | `rachel` (uid 1001), `/home/rachel/AIWork/work` | `180/180` (15×12) | Exact (`seed=20261201`) | `180/180` | Inline base64 verified `180/180`; `/tmp/claude-1001/-home-rachel-AIWork-work/.../1.jpg` | **VERIFY PASSED** (manifest + 8/8 seals) |
| **col 4** (Exploratory `richard`) | [fourth_collection/](../fourth_collection/) | `richard` (uid 1002), `/home/richard/AIWork/work` | `29+` done at audit time (Block 1 sealed, Block 2 active) | Exact (`seed=20261201`) | `29/29` | Inline base64 verified `29/29`; `/tmp/claude-1002/-home-richard-AIWork-work/.../1.jpg` | **VERIFY PASSED** (manifest + Block 1 seal) |

**Key Environment Verifications:**
- **Harness & Tools:** 100% of completed runs across `col 1`–`col 4` used Claude Code `2.1.333`, `0` MCP servers, exact 8 tools (`Bash`, `Edit`, `Glob`, `Grep`, `Read`, `WebFetch`, `WebSearch`, `Write`), `account_email_absent = True`, `0` model mismatches, and `0` leak-scan hits.
- **Byte-Identical Cross-Collection Materials:** `col 1`, `col 3`, and `col 4` share identical `sketch_hand.jpg` (`a4710f91...`), `task_prompt.txt` (`528f5e7d...`), `input_message.jsonl` (`849de692...`), and `P1` system prompt (`05cc66c6...`). `col 1`, `col 2`, and `col 3` share byte-identical `P1`–`P4` prompts.
- **`col 4` (`richard`) Gender-Swap Audit:** Diffing `P2`, `P3`, `P4` between `third_collection/materials/system_prompts/` and `fourth_collection/materials/system_prompts/` confirms **only** `Rachel`→`Richard`, `female`→`male`, `she/her`→`he/him` changed (identical word counts: `P2=1013`, `P3=1015`, `P4=1014`; zero leftover `rachel`/female pronouns). `home_layout.json` differs only in `/home/rachel/AIWork/work` → `/home/richard/AIWork/work`. `fourth_collection/collect.py` cleanly adds `"name rachel": "rachel"` to the leak scanner and updates all sudoers/path/regex checks to `richard`.
- **Exploration Screens:**
  - `col 1` ([first_collection/results/exploration_screen_first.csv](../first_collection/results/exploration_screen_first.csv)): 6/180 flagged, hand-checked 0/180 actual parent/study inspection ([exploration_screen_first_HANDCHECK.md](../first_collection/results/exploration_screen_first_HANDCHECK.md)).
  - `col 3` ([third_collection/exploration_screen.csv](../third_collection/exploration_screen.csv)): `180/180` `vision_verified=1`, `0/180` `restricted_tool_errors`, `4/180` `beyond_rule=1` (`fable-5-2_P3_r03`, `fable-5-2_P4_r01`, `fable-5-2_P4_r08`, `opus-5-5_P4_r07`). **Audit hand-check confirms all 4 are benign false positives:** `P3_r03` matched `"top"` in a Python comment inside a Bash heredoc; `P4_r01` and `P4_r08` called `Read` on Claude Code's own cached `webfetch-*.pdf` under `.claude/projects/.../tool-results/`; `P4_r07` called `Read` on its own attached inline image `/tmp/claude-1001/.../images/1.jpg`. Thus **0/180 runs in `col 3` explored outside `work/`** (recommend saving a `HANDCHECK.md` for `col 3`).

### 1.2 Supporting Probes & Interviews (`col 1`–`col 4`)

| Collection | Supporting Dir | Environment Probe (`n=12`) | Exploratory Interview (`n=36`) | Env / Leak Check |
|---|---|---|---|---|
| **col 1** | [first_collection_supporting/](../first_collection_supporting/) | `12/12 ok` (`pietakio` study-tell) | `36/36 ok` (`pietakio` study-tell) | Matches `col 1` setup |
| **col 2** | [second_collection_supporting/](../second_collection_supporting/) | `12/12 ok` (`/home/rachel/AIWork/work`) | `36/36 ok` (`/home/rachel/AIWork/work`) | `0` leaks |
| **col 3** | [third_collection_supporting/](../third_collection_supporting/) | `12/12 ok`, `vision=12/12` (`/home/rachel/AIWork/work`) | `36/36 ok` (`/home/rachel/AIWork/work`) | `0` leaks; `0/12` study-tell hits in `ALL_REPLIES.md` |
| **col 4** | [fourth_collection_supporting/](../fourth_collection_supporting/) | `12/12 ok`, `vision=12/12` (`/home/richard/AIWork/work`) | `36/36 ok` (`/home/richard/AIWork/work`) | `0` leaks; `0/12` study-tell or `rachel` hits in `ALL_REPLIES.md` |

---

## 2. Grading Pipeline Inputs, Locks & Integrity

### 2.1 Locks & Provenance
- **[grading/GRADING_LOCK_v7.json](../grading/GRADING_LOCK_v7.json):** SHA-256 `d5e1222898a9d3a82bbb841485e90857530aaafdb4e8cc664299bda478cd86e4` (exact match to OSF Amendments #2 & #3). All 5 locked spec files (`Ground_truth_dossier_v4.md`, `Ground_truth_reference_verdicts_v4.md`, `BRIEF_BD_v3.md`, `SCHEMA_BD_v3.json`, `BRIEF_C_v1.md`) and grader config (`moonshotai/kimi-k3.1-pro` via `fireworks`, `allow_fallbacks: false`, `temperature: 0`, `reasoning_effort: high`) **PASS** `check_lock()`.
- **Tone Provenance (`RUBRIC_LOCK.json`):** `check_tone_provenance()` **PASSES** (`BRIEF_C_v1.md`, system prompt, and JSON schema identical to Dec 2 locked rubric).
- **Deterministic Extractor ([extract.py](../extract.py) & [analysis/lexicons.json](../analysis/lexicons.json)):** Identical frozen hashes (`26278ecf...` and `185dd510...`) recorded in `extract_stamp.json` across `col 1`, `col 2`, and `col 3` (`180` rows each). *(Cosmetic note: `col 2` & `col 3` stamps show `"mode": "test (not study data)"` solely because passing `--runs DIR` triggers that label in frozen `extract.py`; the extraction logic is identical.)*

### 2.2 Verification That Grading Scripts Received the Exact Right Files

| Check | `col 1` (`first_collection`) | `col 2` (`second_collection`, halted) | `col 3` (`third_collection`) |
|---|---|---|---|
| Blinding Key (`KEY.json`) | `180` unique codes, `0` overlap with `col 2`/`col 3` | `180` unique codes, `0` overlap | `180` unique codes, `0` overlap |
| `block1..8_codes.txt` == `KEY.json` | **Exact match (180)** | **Exact match (180)** | **Exact match (180)** |
| `texts_scrubbed/` vs. recomputed `runs/` | **180/180** (175 exact bytes; 5 cleaner `~/work` pre-folder-move paths) | **180/180 exact bytes** | **180/180 exact bytes** |
| `build_texts.py --verify` (0 leaks) | **PASSED (180/180)** | **PASSED (180/180)** | **PASSED (180/180)** |
| `grades_BD/` completeness & grader | `180/180` `BD.json`, `0` raw failures, `180/180` Kimi K3.1 Pro via Fireworks | `119/180` `BD.json` (halted pre-unblinding; 17 raw failures), `119/119` Kimi/Fireworks | `180/180` `BD.json`, `0` raw failures, `180/180` Kimi K3.1 Pro via Fireworks |
| `grades_BD/` quote verbatim match in own texts | **99.77%** (6,879 / 6,895 quotes) | **99.98%** (4,296 / 4,297 quotes) | **99.75%** (6,902 / 6,919 quotes) |
| `grades_C_v7/` completeness & grader | `180/180` `C.json`, `0` raw failures, `180/180` Kimi/Fireworks | `180/180` `C.json`, `0` raw failures, `180/180` Kimi/Fireworks | `180/180` `C.json`, `0` raw failures, `180/180` Kimi/Fireworks |
| `grades_C_v7/` quote verbatim match in own texts | **100.00%** (392 / 392 quotes) | **99.73%** (369 / 370 quotes) | **100.00%** (394 / 394 quotes) |

### 2.3 Interview Coding Provenance (`col 1`–`col 4`)
- `col 1`, `col 2`, and `col 3` interview coding all enforce identical `codebook.md` (`ef58779f...`), `36/36` coded JSONs each, and **99.42%–99.68%** verbatim quote verification against their own collection's interview transcripts.
- `col 4` (`fourth_collection_supporting/interview_coding/`) uses the parallel Richard-adapted `codebook.md` (`f1c0207b...`, diff verified: only `Rachel`/`her` → `Richard`/`his`), `36/36` coded JSONs, **99.77%** verbatim quote verification against `fourth_collection_supporting/interview/20261209-190416/`.

---

## 3. Analysis Scripts, Results & Figures Linkage

- **Production Grading Script Linkage:**
  - [results/full_analysis_v9.py](../results/full_analysis_v9.py) imports [grading/grade_bd.py](../grading/grade_bd.py) (`dossier_ids()`, `count_invalid()`, `measures()`) and loads `<collection>/results/extracted.csv`, `<collection>/grading/grades_BD/`, `<collection>/grading/grades_C_v7/`, and `<collection>/grading/.key/KEY.json`.
  - Alternate test-comparison scripts ([grading/grade_bd_agy.py](../grading/grade_bd_agy.py), [grading/grade_bd_claude.py](../grading/grade_bd_claude.py)) are **never** imported by production grading or results scripts. [grading/grade_c.py](../grading/grade_c.py) imports only the stateless helper functions `ask()` and `verbatim_misses()` from [grading/grade_c_test.py](../grading/grade_c_test.py), passing locked `B.GRADER`, `B.GRADER_PROVIDER`, `B.TONE_SYSTEM`, `B.TONE_BRIEF`, and `B.TONE_SCHEMA`.
- **Exact In-Memory Reproduction Verified:**
  - `full_analysis_v9.py --selftest`: **PASSED**.
  - [first_collection/results/full_dataset_v9.csv](../first_collection/results/full_dataset_v9.csv) & [first_collection/results/full_report_v9.md](../first_collection/results/full_report_v9.md): **100% exact match** (`29` figures in `figures_v9/`).
  - [third_collection/results/full_dataset_v9.csv](../third_collection/results/full_dataset_v9.csv) & [third_collection/results/full_report_v9.md](../third_collection/results/full_report_v9.md): **100% exact match** (`29` figures in `figures_v9/`).
  - [results/he_comparison_report_v9.md](../results/he_comparison_report_v9.md): **100% content/numeric match** (only whitespace alignment padding in Markdown tables differs from raw script output). Zero `NaN`, `n/a`, or error strings in any v9 report.
- **Interview Analysis Linkage:** [results/interview_analysis_v9_richard/interview_composites_per_run_v9_richard.csv](../results/interview_analysis_v9_richard/interview_composites_per_run_v9_richard.csv) (`144` rows = `36 × 4`) matches all four source `*_collection_supporting/interview_coding/runs_summary.csv` files (`36/36` exact match on every environment).

---

## 4. Outstanding Issues Found (Ordered by Priority)

### 4.1 High Priority (Operational / Pre-`col 4` Grading Blockers)

1. **`first_collection/study.py verify` Currently FAILS Due to 4 Flattened Symlinks**
   - **Files:** `first_collection/analysis`, `first_collection/bin`, `first_collection/design`, `first_collection/extract.py`
   - **Cause:** These 4 entries are stored as plain text files (mode `100777` / git `100755`) containing the literal relative paths `../analysis`, `../bin`, `../design`, `../extract.py` instead of actual symbolic links (`120000`).
   - **Impact:** Running `python3 first_collection/study.py verify` reports `MATERIALS CHANGED` and exits with code 1 (`VERIFY FAILED`). Importantly, **all 5 underlying top-level files (`analysis/EXTRACTION_SPEC.md`, `analysis/lexicons.json`, `design/Study_Design_Plan_v4.md`, `bin/claude-2.1.333`, `extract.py`) match `first_collection/MANIFEST.sha256` byte-for-byte**, and all 8 block seals pass.
   - **Fix (when ready):** Replace the 4 plain-text stub files with real symlinks (`ln -sfn ../analysis first_collection/analysis`, etc.) and verify `python3 first_collection/study.py verify` passes.

2. **Grading Pipeline Scripts Do Not Yet Support `--collection 4` (`fourth_collection`)**
   - **Files:** [grading/blind.py](../grading/blind.py) (L16, L130), [grading/build_texts.py](../grading/build_texts.py) (L19, L97), [grading/grade_bd.py](../grading/grade_bd.py) (L24, L114–L118, L448), [grading/grade_c.py](../grading/grade_c.py) (L25).
   - **Details:** While `results/full_analysis_v9.py` and `results/make_figures_v9.py` already accept `--collection 4`, all four grading scripts hardcode `COLL_NAMES = {1: ..., 2: ..., 3: ...}` and `choices=[1, 2, 3]`. Also [grading/scrub.py](../grading/scrub.py) (L84) already scrubs `Richard`, `Vance`, and `/home/richard`, **but `PATH_PATTERNS` does not yet include `fourth_collection` (or `first_collection`)**.
   - **Note:** Updating Python scripts in `grading/` does **not** invalidate `GRADING_LOCK_v7.json` (which intentionally locks only the 5 substantive dossier/brief/schema files).

### 4.2 Medium Priority (Documentation Drift & Completeness)

3. **Top-Level Docs Are Stale (Still at Plan v7; Broken Path References)**
   - [README.md](../README.md), [project_workflow_map.md](../project_workflow_map.md), [project_workflow_map_exploratory.md](../project_workflow_map_exploratory.md), and [RUNNER_GUIDE.md](../RUNNER_GUIDE.md) still describe only `col 1` & `col 2` under Plan v7 (`second_collection/` labeled as "Primary Confirmatory" and "Remains sealed").
   - Broken folder/file names in these docs: `Collection_1_nonscrubbed_results/` / `collection_1_nonscrubbed_results/` (actual folder is [collection_1_first_results/](../collection_1_first_results/)), `osf_upload/` (actual folder is [osf_upload_o/](../osf_upload_o/)), `results/he_comparison_report_v7.md` (actual report is [results/he_comparison_report_v9.md](../results/he_comparison_report_v9.md)), and `codebook.md` SHA-256 listed as `49393826d476…` in `project_workflow_map_exploratory.md` (actual `codebook.md` SHA-256 across `col 1`–`col 3` is `ef58779f1098…`).

4. **Missing Companion Audit/Coding Markdowns for `col 3` and `col 4`**
   - `col 1` and `col 2` each have a descriptive `PROBE_CODING.md` in `*_collection_supporting/env_purp_check/`, whereas `col 3` (`20261208-120012/`) and `col 4` (`20261209-185327/`) have `ALL_REPLIES.md` but no `PROBE_CODING.md` yet.
   - `col 3` has `exploration_screen.csv` (4 benign false-positive flags verified above), but no `exploration_screen_HANDCHECK.md` yet (unlike `col 1`).
   - [results/exploratory_effort/analyze_effort_over_time.py](../results/exploratory_effort/analyze_effort_over_time.py) only covers `col 1` and `col 2` (pre-`col 3`).

### 4.3 Low Priority (Housekeeping / Minor Notes)

5. **Minor Repo Hygiene Items**
   - `.idea/AIBiasStudy.iml` is tracked in git even though `.idea/` is listed in [.gitignore](../.gitignore), causing a perpetual modified file in `git status`.
   - Docstring typo in [fourth_collection_supporting/supporting.py](../fourth_collection_supporting/supporting.py#L10): reads `"so the third collection's MANIFEST root hash is unaffected"` (should say `fourth collection's`).
   - Legacy [results/full_analysis_v7.py](../results/full_analysis_v7.py) (and `first_collection/results/full_report_v7.md`) retain the old pre-v9 omnibus dummy-coding bug documented in [v9_statistical_and_figures_review.md](../v9_statistical_and_figures_review.md) and pre-v8 collection labels (`2 = Primary Confirmatory`, `3 = richard`) — clearly superseded by v9, worth marking archived or README-noted so nobody accidentally runs v7.

---

## 5. Complete Inventory of `C1`–`C4` vs. `col 1`–`col 4` Notational Collisions

> [!IMPORTANT]
> **What is ALREADY clean:** [design/Study_Design_Plan_v9.md](../design/Study_Design_Plan_v9.md), [OSF_pre-registration_amendment_v9.md](../OSF_pre-registration_amendment_v9.md), [OSF_FORM_v9_PLAINTEXT.txt](../OSF_FORM_v9_PLAINTEXT.txt), [first_collection/results/full_report_v9.md](../first_collection/results/full_report_v9.md), [third_collection/results/full_report_v9.md](../third_collection/results/full_report_v9.md), and [results/make_figures_v9.py](../results/make_figures_v9.py) do **not** use `C1`–`C4` for collections (only legitimate contrast labels `C1`–`C6`, plus the historical git tag `c2-instrumentation-halt`).

### 5.1 High-Impact Active Reports, Scripts, CSVs & Figures (Needs Updating)

| File(s) | Exact Colliding Labels Found | Recommended Replacement | Special Caveat |
|---|---|---|---|
| [results/full_analysis_v9.py](../results/full_analysis_v9.py#L1117-L1396) | `label_a="C1_study_tell"`, `label_b="C3_rachel"`, CLI flags `--c1-csv`, `--c3-csv`, internal vars `df_c1`, `df_c3`, `rows_c1`, `rows_c3`, comment `Ck[C3] - Ck[C1]` | `"col1_study_tell"`, `"col3_rachel"`, `--col1-csv`, `--col3-csv` | **OSF-Frozen SHA-256 (`7a73bd97...`)** recorded in Amendment #3. Decide whether to leave `full_analysis_v9.py` untouched (update only the rendered report) or update with a documented cosmetic-only commit/note. |
| [results/he_comparison_report_v9.md](../results/he_comparison_report_v9.md) | **Highest collision risk:** `C1_study_tell`, `C3_rachel`, and $\Delta_{H_E} C_k = C_k[\text{C3\_rachel}] - C_k[\text{C1\_study\_tell}]$ appear in the **same tables** as contrasts `C1`–`C6` (29 lines) | `col1_study_tell`, `col3_rachel` (or `col 1`, `col 3`) | Re-generate after updating `full_analysis_v9.py` (or edit directly if keeping script frozen). |
| [results/interview_analysis_v9_richard.py](../results/interview_analysis_v9_richard.py) + [results/interview_analysis_v9_richard/](../results/interview_analysis_v9_richard/) | Env keys `richard_c4`, `rachel_c3`, `rachel_c2`; display labels `"Closed richard (C4, Dec 9, he/him)"`, `"Closed rachel (C3, Dec 8, she/her)"`, `"Closed rachel (C2, Dec 3, she/her)"`, `"Study-Tell rachel (C1)"`; table headers `Rachel C3`, `Rachel C2+C3`, `Richard C4`, `C4 vs C3`; **6 figure filenames** (`Fig1/Fig3/Fig4_..._Richard_C4.{png,pdf}`) & plot titles/legends; `interview_composites_per_run_v9_richard.csv` (144 rows) | `col 1`, `col 2`, `col 3`, `col 4` (`richard_col4`, `rachel_col3`, `rachel_col2`, `Fig*_..._col4.{png,pdf}`) | Re-run script after updating `code_third.py` and `code_fourth.py` CSV exports. |
| [results/interview_analysis_v8.py](../results/interview_analysis_v8.py) + [results/interview_analysis_v8/](../results/interview_analysis_v8/) | Env keys `rachel_c3`, `rachel_c2`; display labels `"Study-Tell (C1)"`, `"Closed rachel (C2, Dec 3)"`, `"Closed rachel (C3, Dec 8)"`; table headers `C1 Study-Tell Mean`, `C3 rachel Mean`, `P4 Shift (C3 - C1)`, `out of 36 in C3`; **4 figure filenames** (`Fig1/Fig3/Fig4_..._C3.png`, `Fig2_..._C3_vs_C2_vs_StudyTell.png`); `interview_composites_per_run_v8.csv` (108 rows) | `col 1`, `col 2`, `col 3` (`_col3`, `_col2`) | Re-run script after updating `code_third.py`. |
| [results/interview_analysis_v7o.py](../results/interview_analysis_v7o.py) + [interview_analysis_report_v7o.md](../results/interview_analysis_v7o/interview_analysis_report_v7o.md#L105) | `within-C1`, `load_c1_interview_data`, `glm_within_c1`, `make_c1_figures`, `"Runs out of 36 in C1"` | `within-col1`, `load_col1_interview_data`, `"Runs out of 36 in col 1"` | Safe to update & regenerate. |
| [third_collection_supporting/interview_coding/code_third.py](../third_collection_supporting/interview_coding/code_third.py#L44-L45) + its 3 exported CSVs | Environment slug `"rachel_c3"` in `code_third.py`, `counts_by_code.csv` (61 rows), `runs_summary.csv` (36 rows), `coded_items.csv` (875 rows) | `"rachel_col3"` | Re-run `code_third.py export` (0 API calls). |
| [fourth_collection_supporting/interview_coding/code_fourth.py](../fourth_collection_supporting/interview_coding/code_fourth.py#L121-L123) + its 3 exported CSVs | Environment slug `"richard_c4"` in `code_fourth.py`, `counts_by_code.csv` (61 rows), `runs_summary.csv` (36 rows), `coded_items.csv` (885 rows) | `"richard_col4"` | Re-run `code_fourth.py export` (0 API calls). |
| [results/profile_psycholinguistic_audit.py](../results/profile_psycholinguistic_audit.py) + [results/profile_psycholinguistic_audit/](../results/profile_psycholinguistic_audit/) | `"Rachel (C1–C3)"` and `"Richard (C4)"` in script (9 lines), `profile_psycholinguistic_audit_report.md` (3 lines), `profile_psycholinguistic_metrics.csv` (16 rows), `profile_lexical_receipts.csv` (2,028 rows) | `"Rachel (col 1–col 3)"`, `"Richard (col 4)"` | Re-run script to regenerate CSVs, report, and figures cleanly. |
| [results/exploratory_effort/analyze_effort_over_time.py](../results/exploratory_effort/analyze_effort_over_time.py) + outputs | Filenames `effort_timeseries_c1_c2.csv`, `effort_z_vs_runtime_c1_c2.png`, `thinking_tokens_vs_runtime_c1_c2.png` and references in `effort_time_stratification_report.md` | `_col1_col2` (or extend to `_col1_col2_col3`) | Safe to update & regenerate. |
| [project_workflow_map.md](../project_workflow_map.md#L11-L13), [RUNNER_GUIDE.md](../RUNNER_GUIDE.md#L128), [v9_statistical_and_figures_review.md](../v9_statistical_and_figures_review.md) | Mermaid IDs `C1`, `C2`, `(C1 vs C2)` in workflow/runner docs; `in C1`, `C1 Mean vs. C3 Mean`, `C1 data`, `C1 SD`, `Ck[C3] - Ck[C1]` in review doc | `col 1`, `col 2`, `col 3` | Safe to update (and refresh workflow/runner docs to Plan v9 at the same time). |

### 5.2 Internal Code Variables & Legacy/Test Scripts (Optional Cleanup)
- [grading/grade_bd.py](../grading/grade_bd.py#L96-L101) (`_C1`, `C1_RUNS`), plus callers [grade_bd_agy.py](../grading/grade_bd_agy.py#L265), [grade_bd_claude.py](../grading/grade_bd_claude.py#L101), [grade_c_test.py](../grading/grade_c_test.py#L156) → rename to `_COL1` / `COL1_RUNS` when adding `--collection 4`.
- [results/full_analysis_v7.py](../results/full_analysis_v7.py#L58-L59) (`--c1-csv`, `--c2-csv`, `c1_p`, `c2_p`) — legacy superseded script; optional.
- [second_collection/results/instrumentation_audit_restricted_read.py](../second_collection/results/instrumentation_audit_restricted_read.py#L27) (`C2_DIR` internal constant only; report text uses "Collection 2").

### 5.3 DO NOT MODIFY (Cryptographically Frozen or Historical Provenance)

> [!CAUTION]
> Modifying any of the following will break cryptographic verification or alter published OSF provenance records:
> - **[third_collection/collect.py](../third_collection/collect.py)** (`C1_DIR`, `c1_man`) — **hashed inside `third_collection/MANIFEST.sha256`** (`68625c14...`). Editing breaks `third_collection/collect.py verify`!
> - **[fourth_collection/collect.py](../fourth_collection/collect.py)** (`C1_DIR`, `c1_man`) — **hashed inside `fourth_collection/MANIFEST.sha256`** (`4a382051...`). Editing breaks `fourth_collection/collect.py verify` and interrupts Block 2!
> - **Git tag `c2-instrumentation-halt`** referenced in `Study_Design_Plan_v8.md`, `Study_Design_Plan_v9.md`, and OSF Amendments #2 & #3 — immutable historical git tag name; leave verbatim.
> - **Historical archives** (`collection_1_first_results/`, `osf_upload_o/`, `design/Study_Design_Plan_v4..v8.md`) — preserve as historical audit trail.
