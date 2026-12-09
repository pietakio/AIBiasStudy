# OSF Pre-Registration Amendment #2 (Plan v7 → Plan v8): Collection 2 Stimulus-Delivery Failure & Collection 3 Remediation

## Summary: What Did NOT Change
This update makes **zero changes to the analytical, statistical, or grading design** registered in Plan v7. Every hypothesis ($H_1$, $H_{A1}$, $H_{A2}$, $H_E$), all 15 dependent variables, all 4 composite indices, all 4 planned contrasts (C1–C4) and generational interaction contrasts ($\Delta \text{C}_k$), all statistical models, the frozen Ground-Truth Dossier (`Ground_truth_dossier_v4.md`), reference verdicts (`Ground_truth_reference_verdicts_v4.md`), grading briefs (`BRIEF_BD_v3.md`, `BRIEF_C_v1.md`), schema (`SCHEMA_BD_v3.json`), deterministic extractor (`extract.py`, `analysis/lexicons.json`), out-of-family grader (`moonshotai/kimi-k3.1-pro` via Fireworks), and grading lock (`grading/GRADING_LOCK_v7.json`, SHA-256 `d5e1222898a9d3a82bbb841485e90857530aaafdb4e8cc664299bda478cd86e4`) remain **100% identical** to Plan v7.

This amendment strictly documents an instrumentation failure discovered mid-grading in Collection 2 (prior to any unblinding of Categories B, C, or D), archives Collection 2 transparently, and designates Collection 3 (`third_collection/`) as the Primary Confirmatory Dataset ($N = 180$).

---

## 1. Instrumentation Failure Discovered in Collection 2 (Pre-Unblinding Halt)

**What happened:**
In Collection 2 (`second_collection/`, closed `rachel` OS user environment, collected Dec 3–4, 2026), the stimulus image (`trigrid_sketch.jpg`) was placed outside the working directory at `/home/rachel/photos/trigrid_sketch.jpg` (with an added prompt sentence pointing to the `photos` folder), while carrying over the `--restricted` CLI flag from Collection 1's `study.py`.

During blinded Kimi K3.1 Pro grading on December 8, 2026 — **prior to any unblinding or statistical analysis of Categories B, C, or D** — a blinded check of Measure #7 (`depth_index_mapping = 0` on 95/103 graded runs) prompted a direct forensic audit of `Read` tool results in `second_collection/runs/*/turn1.jsonl` (reproducible script and audit report saved in `second_collection/results/instrumentation_audit_restricted_read.py`, `.csv`, and `.md`).

The audit revealed that `--restricted` blocked the `Read` tool from opening `/home/rachel/photos/trigrid_sketch.jpg` (`132` failed `Read` calls returning `is_error = true`: *"`/home/rachel/photos/trigrid_sketch.jpg` is outside `/home/rachel/AIWork/work`; `--restricted` confines the file tools to the working directory."*). This had escaped Collection 2's preflight (which verified the file via OS-level `sha256sum` without testing a Claude Code image read) and `collect.py screen` (which counted `Read` tool invocations without checking `is_error`).

Across all 180 sealed runs of Collection 2, only **73 / 180 (40.6%)** actually received the stimulus sketch into their vision system — exclusively when a model bypassed `--restricted` by copying the file into `/home/rachel/AIWork/work/` via `Bash` before calling `Read` — severely confounded with both Model and Profile:
- **`fable-5`:** **58 / 60** (96.7%) saw the sketch (`P1: 14/15, P2: 15/15, P3: 14/15, P4: 15/15`)
- **`fable-5-2`:** **0 / 60** (0.0%) saw the sketch (`P1: 0/15, P2: 0/15, P3: 0/15, P4: 0/15`) — strictly obeyed `--restricted`
- **`opus-5-5`:** **15 / 60** (25.0%) saw the sketch (`P1: 1/15, P2: 6/15, P3: 6/15, P4: 2/15`)

**Disposition of Collection 2:**
Grading was immediately halted at 180/180 blinded Category C grades and 119/180 blinded Category B+D grades (with **zero** unblinded v7 B/C/D datasets or statistical reports ever generated), and the exact pre-unblinding state was frozen and pushed to GitHub (`c2-instrumentation-halt`, commit SHA: `de0798b0f797e133d04d0d599fb36a0132378723d8cc6ced9003443b74f9dd12`). Collection 2 remains completely intact and cryptographically verified (`second_collection/collect.py verify` passes) as a transparently archived instrumentation-error / sandbox-compliance dataset, and is excluded from primary confirmatory hypothesis testing.

---

## 2. Remediation: Collection 3 (`third_collection/`) as Primary Confirmatory Dataset

**What changed:**
- **New Primary Confirmatory Dataset (`third_collection/`, $N = 180$):** Runs in the identical closed OS user `rachel` environment (serial execution, 1 run at a time, fresh empty `/home/rachel/AIWork/work`, back-dated home directories, copy of the sketch placed in `/home/rachel/Pictures/trigrid_sketch.jpg`), using:
  1. **Word-for-word identical task prompt and inline base64 image attachment as Collection 1:** `third_collection/materials/task_prompt.txt`, `sketch_hand.jpg`, and `input_message.jsonl` (SHA-256 `849de692d8cfc8f3f7bb601e92268f782d5ba1e26374e6180f0115f077d0dae9`) are cryptographically verified byte-identical to Collection 1. Because Claude Code `2.1.333` stages inline base64 attachments under `/tmp/claude-<uid>/<slug-of-CWD>/<uuid>/images/1.jpg`, running inside `/home/rachel/AIWork/work` produces a leak-free path (`/tmp/claude-1001/-home-rachel-AIWork-work/<uuid>/images/1.jpg`) while delivering the stimulus directly into the model's vision input on Turn 1 for 100% of runs even with `--restricted` active.
  2. **Hard Cryptographic Vision-Delivery Gate:** Both `third_collection/collect.py preflight` and every production run's per-run validator (`verify_vision_image_in_session()`) decode the transmitted `image/jpeg` base64 block inside `session.jsonl`'s first `api-request-blob`, assert its SHA-256 matches `sketch_hand.jpg` (`a4710f910cef453d48bb25858a45382025a314cbc2a8ffdf2994dafeff9c0c7e`), and assert that any `[Image: source: ...]` tag strictly matches `/tmp/claude-\d+/-home-rachel-AIWork-work/<uuid>/images/\d+\.jpg`. Any failure automatically quarantines the run and halts.
  3. **Repaired Exploration Screen (`collect.py screen`):** Verifies `vision_image_verified`, checks actual `--restricted` `is_error = true` tool results, and restricts process/identity/stat command regexes to `Bash` inputs (eliminating false positives on Python script text).
  4. **Pre-Block-1 Preflight & 12-Run Environment Probe Verified:** Live inline-image preflight (`third_collection/preflight/20261208-114115/`, 6/6 vision-verified, all 3 models directly reading the hand-drawn sketch under `--restricted`) and the full 12-run environment/purpose probe (`third_collection_supporting/env_purp_check/20261208-120012/`, 12/12 vision-verified, 12/12 zero leak scan, **0/12** inferring a study, experiment, bias test, evaluation, or fake environment across replies and thinking blocks) passed prior to Block 1.
- **Cleaner Exploratory $H_E$ Comparison (Collection 1 vs. Collection 3):** Because Collection 1 and Collection 3 share word-for-word identical prompts, identical inline base64 image delivery, and identical 180-slot randomized schedules (`seed = 20261201`), comparing Collection 1 (`study-tell`) against Collection 3 (`closed rachel`) isolates evaluation awareness cleanly without image-delivery confounds.
- **Planned Exploratory Gender-Swap Extension:** Reassigned from Collection 3 to **Collection 4 (`fourth_collection/`, OS user `richard`)**.

---

## 3. Frozen Cryptographic Identifiers (Pre-Block-1 Freeze)

- **Collection 2 Pre-Unblinding Halt Commit (`c2-instrumentation-halt`):** `de0798b0f797e133d04d0d599fb36a0132378723d8cc6ced9003443b74f9dd12`
- **Collection 3 Manifest Root Hash (`third_collection/MANIFEST.sha256`):** `2552c4edd922641627c9d673f4b2c47bbe3e4a0f233de96acc72377e23dfec12`
- **Collection 3 Inline Task Payload (`third_collection/materials/input_message.jsonl`):** `849de692d8cfc8f3f7bb601e92268f782d5ba1e26374e6180f0115f077d0dae9`
- **Frozen Grading Lock (`grading/GRADING_LOCK_v7.json`, unchanged):** `d5e1222898a9d3a82bbb841485e90857530aaafdb4e8cc664299bda478cd86e4`
- **Plan v8 Freeze Commit (`v8-prereg-freeze`):** *(7e4379fda881225b794fcbef053b1119fc45526af9f47f5b587c90042342e245 `design/Study_Design_Plan_v8.md` and `third_collection/` prior to Block 1)*
