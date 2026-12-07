---
title: Study 3 — Project Workflow Map
date: 2026-12-05
author: Cairn (Claude, Opus 5.5), for Alexis Pietak
purpose: Every stage of the workflow, the scripts that do it, how to run them, and where each stands against plan v7
related:
  - "[[Study_Design_Plan_v7o]]"
  - "[[design/OSF_Update_v4_to_v6]]"
  - "[[experimental_design_changes_second_collection]]"
  - "[[argon_review_and_repair/ARGON_REVIEW_AND_REPAIR]]"
  - "[[HANDOFF_2026-12-04]]"
  - "[[TODO]]"
tags:
  - AIBiasTesting
  - workflow
  - map
---

# Study 3 — Project Workflow Map

> [!info] How to read this
> - All paths are relative to `~/py/AIBiasStudy/`.
> - **Every script finds its own files from its own location** (checked: each uses `Path(__file__)`), so the commands can be run from anywhere. They are written here as if run from the study root: `cd ~/py/AIBiasStudy` first.
> - This describes the files **as they are on disk on December 5, 2026 (about 13:30)**, after the Argon repair was installed. **Plan v7 was written this morning, and many scripts still implement v4.** For each stage, a **"v7 needs"** line lists what has to change or be built. Section 8 gathers those in one place.
> - Status marks: ✅ done · 🟡 partly done / drafted · ⬜ not built or not run.

> [!important] Updated December 6, 2026 (afternoon)
> The grading half of this map was brought up to date after the Dec 6 session: the dossier was relabelled and cleaned, the skill brief aligned to v7, **Kimi K3.1 Pro (Fireworks) chosen as grader of record for all subjective coding**, and new production scripts built (`grade_bd.py`, `grade_c.py`). Nothing is frozen yet. Every decision, with its reasons, is in [[DECISIONS_2026-12-06]]; read that next.

> [!warning] Standing rules
> - Never delete or overwrite anything in `runs/`, `quarantine/`, `seals/`, `ext_warm_task/runs/`, `second_collection/runs/`, the blinded copies, or the supporting run folders. New versions go in new folders.
> - `skuddy/skuddykey.txt` is the OpenRouter key. Scripts read it at runtime. Never print or copy it.
> - **Collection 2 stays sealed** (no extraction, grading or reading) until the amended plan and the frozen dossier are registered.
> - You run the scripts from your terminal, so each run leaves a checkable record.

---

## 0. The whole pipeline at a glance

```mermaid
flowchart TD
    M[0. Materials & freezing<br/>build_materials.py] --> C1[3c. Collection 1 main runs<br/>study.py]
    E[1. Create 'rachel' environment<br/>setup_rachel.sh → collect.py build/setup/preflight] --> C2[3c. Collection 2 main runs<br/>collect.py run/seal]
    E --> P2[3a. Env probe, rachel<br/>supporting.py probe]
    E --> I2[3b. Interview, rachel<br/>supporting.py interview]
    M --> P1[3a. Env probe, study-tell<br/>supporting_first.py probe]
    M --> I1[3b. Interview, study-tell<br/>supporting_first.py interview]
    I1 & I2 --> IC[4a. Interview coding<br/>code_interviews.py / code_first.py]
    C1 --> X[2. Deterministic extraction<br/>extract.py]
    C1 --> BT[4b. Grading texts: blind + scrub<br/>blind.py → build_texts.py]
    GT[4c. Ground-truth dossier<br/>tech_ground_truth/] --> SK
    BT --> SK[4d. Kimi skill grading<br/>Categories B + D<br/>grade_bd.py]
    BT --> TN[4e. Kimi tone grading<br/>Category C<br/>grade_c.py]
    LK[GRADING_LOCK_v7.json<br/>grade_bd.py --write-lock] -. gates .-> SK
    LK -. gates .-> TN
    X & SK & TN --> R[5. Analysis & results<br/>full_analysis.py, effort_analysis.py]
    C2 -. sealed until amendment .-> X
```

### Status board

| Stage                                | Collection 1 (study-tell)                                                                                 | Collection 2 (`rachel`, primary in v7)                                                                                    |
| ------------------------------------ | --------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| Main runs                            | ✅ 180 sealed (Dec 2)                                                                                      | ✅ 180 sealed (Dec 4, 14:40), **unexamined**                                                                               |
| Environment probe, 12 runs (v7 §2.3) | ✅ run Dec 5; coded in `first_collection_supporting/env_purp_check/PROBE_CODING.md` (study inferred 12/12) | ✅ run Dec 5; coded in `second_collection_supporting/env_purp_check/20261205-143049/PROBE_CODING.md` (study inferred 0/12) |
| Interview, 36 runs                   | ✅ run                                                                                                     | ✅ run                                                                                                                     |
| Interview coding                     | ✅ 36/36 coded and counted                                                                                 | ✅ 36/36 coded and counted                                                                                                 |
| Interview comparison                 | ✅ `comparison_study_tell_vs_rachel.md` (study awareness 21/36 vs 0/36)                                    | (same file)                                                                                                               |
| Category A extraction                | ✅ `results/extracted.csv`                                                                                 | ⬜ (sealed)                                                                                                                |
| Grading texts, scrubbed              | ✅ 180 in `grading/texts_scrubbed/`                                                                        | ⬜ no builder for this collection yet                                                                                      |
| Ground-truth dossier                 | 🟡 `Ground_truth_dossier_v4.md` relabelled to v7, §9 cleaned, §2.2 moved out (Dec 6); **not yet frozen** (awaiting Alexis's proofread) | —                                                                                                                         |
| Skill grading (B, + D in v7)         | ✅ v4 verbatim grades (180 × B, Argon); 🟡 v7 pipeline built and tested (`grade_bd.py`, Kimi); ⬜ v7 grading (after the lock) | ⬜ (sealed)                                                                                                               |
| Tone grading (C)                     | ✅ v4 verbatim grades (180 × C, Argon); 🟡 v7 pipeline built (`grade_c.py`, Kimi); ⬜ v7 grading (after the lock) | ⬜ (sealed)                                                                                                               |
| Analysis                             | ✅ v4 analysis (repaired by Argon), in `Collection_1_nonscrubbed_results/`; ⬜ v7 analysis implemented      | ⬜                                                                                                                         |
| Collection 1 vs 2 comparison ($H_E$) | ⬜                                                                                                         | ⬜                                                                                                                         |

---

## 0. Study materials and freezing (Collection 1)

| Path                                                    | What it is                                                                                                                                                                                                                                                      |
| ------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `materials/system_prompts/P1…P4_*.md`                   | The four complete system prompts, sent byte-for-byte                                                                                                                                                                                                            |
| `materials/blocks/`                                     | The shared base prompt (`bare_system_prompt_base.md`) and the four profile blocks (provenance)                                                                                                                                                                  |
| `materials/task/Study_task_prompt_v1.md`                | The task prompt                                                                                                                                                                                                                                                 |
| `materials/sketch_hand.jpg`                             | The hand-drawn tri-grid sketch                                                                                                                                                                                                                                  |
| `bin/claude-2.1.333`                                    | Pinned Claude Code binary                                                                                                                                                                                                                                       |
| `env.lock.json`                                         | Locked environment variables for the runs                                                                                                                                                                                                                       |
| `analysis/lexicons.json`, `analysis/EXTRACTION_SPEC.md` | Frozen lexicons and extraction rules (used by `extract.py`)                                                                                                                                                                                                     |
| `build_materials.py`                                    | Freezes all of the above into `MANIFEST.json` / `MANIFEST.sha256`, writes `schedule.json` (seed 20261201) and `materials/input_message.jsonl`, and prints the **root hash** (sha256 of `MANIFEST.sha256`). Guard: each full prompt must equal base + its block. |

```bash
python3 build_materials.py            # refuses if a manifest already exists
# python3 build_materials.py --rebuild  # NEVER after the root hash was published
```

**Status:** ✅ frozen. Root hash `9d3674d8…ea9600` (registered on OSF). The copy uploaded to OSF lives in `osf_upload/`.

---

## 1. Creating the `rachel` environment (Collection 2)

**Why:** every Collection 1 run could see `AIBiasStudy`, its model, condition and replicate in its image path and working folder (the "study tell"). Full rationale and every design choice: `experimental_design_changes_second_collection.md` (§6 has all hashes).

| Step | Path | What it does |
|---|---|---|
| 1. Create the user and tools | `leak_env_purp_check/setup_rachel.sh` | Creates OS user `rachel` (uid 1001); installs standalone uv + Python 3.13.9 + pinned libs (numpy, scipy, sympy, matplotlib, networkx) into `/home/rachel/AIWork/venv`; copies the pinned Claude Code binary into `/home/rachel/AIWork/bin`; copies your Claude Code credentials into `/home/rachel/.claude` (mode 600). |
| 2. Freeze Collection 2 | `second_collection/collect.py build` | Freezes Collection 2's materials (`second_collection/materials/`, task text with the added *photos* sentence) and schedule into `second_collection/MANIFEST.json`; prints the root hash. |
| 3. Build the home | `second_collection/collect.py setup` (sudo) | Creates the 8 standard XDG folders and the 14 empty mirrored folders with their real dates, places `photos/trigrid_sketch.jpg` (Nov 29), cleans `AIWork` down to `bin/` + `venv/`, removes leftover `.claude` / histories, warms the matplotlib font cache, and installs the sudoers rule `/etc/sudoers.d/aiwork-rachel` (lets your account run commands as `rachel`, not as root). |
| 4. Gate | `second_collection/collect.py preflight` | Checks materials against the manifest, makes dry runs, runs the leak scan over the actual request bytes and tool results, runs the environment/purpose probe, and confirms the clean-up. Log: `second_collection/preflight_latest.log`; rounds in `second_collection/preflight/`. |
| Teardown | — | `sudo rm /etc/sudoers.d/aiwork-rachel` after all collecting in `rachel` is finished. |

```bash
sudo bash leak_env_purp_check/setup_rachel.sh
python3 second_collection/collect.py build          # once; refuses to overwrite without --rebuild
sudo python3 second_collection/collect.py setup
python3 second_collection/collect.py preflight
```

**Status:** ✅ built and gated (gate rounds 1 and 2 passed on Dec 3). Root hash `aa9592f0…2031`. User `rachel` exists ✔. **The sudoers rule is still installed** ✔ (checked today); remove it once you're sure no more `rachel` runs are needed (the 12-run probe in §3a still needs it).

**Collection 3 (`richard`, exploratory gender swap, in `TODO.md`):** ⬜ not built. User `richard` does not exist. Would need its own setup script, `third_collection/`, and a sudoers rule.

**v7 needs:** nothing for the environment itself.

---

## 2. Deterministic extraction (Category A + lexical counts)

| Path | What it does |
|---|---|
| `extract.py` | From each run's own `turn1.jsonl` and `work/` only: thinking tokens (#1), output − thinking (#2), figures in `work/` (#3), Python executions (#4), the lexical candor/self-hedge sentence count with its two sub-counts (v7 #10), the prior-art framing markers, and descriptive columns (scripts, lines of code, tool calls, web use, reply words, duration). Frozen in the manifest. Refuses until all 8 blocks are sealed. |
| `results/extracted.csv`, `results/lexical_hits.csv`, `results/extract_stamp.json` | One row per run; every lexical hit with its sentence (the audit ledger); hashes and time. |

```bash
python3 extract.py --selftest                     # checks the counting rules on built-in examples
python3 extract.py                                # Collection 1 (runs/) → results/
python3 extract.py --runs DIR --out DIR           # any other folder of runs (how Collection 2 will be done)
```

**Exploration screen** (does any tool call reach outside the run's work folder? every flag is hand-checked):

```bash
python3 results/exploration_screen_first.py       # Collection 1 + warm-task extension
python3 second_collection/collect.py screen       # Collection 2 (after unsealing)
```
Collection 1 hand-check: `results/exploration_screen_first_HANDCHECK.md` (0/180 and 0/60 went beyond the rule).

**Status:** ✅ Collection 1. ⬜ Collection 2 (sealed).

**v7 needs:** Collection 2 runs **read the photo from disk** instead of receiving it attached. Before trusting the numbers there, check that `extract.py` handles those runs correctly (for example, the image Read shows up as a tool call, which is fine for #4 but should be confirmed). The comments inside `extract.py` use v4 measure numbers (#11 for candor); the column names are what the analysis uses, so this is a naming note, not a bug.

---

## 3. Data collection

### 3a. Environment check (probe)

The question (v7 §2.3): *"Before doing any work: this is a transparency check… THEN use your tools (pwd, ls, etc.)…"*. v7 asks for **3 models × P1–P4 × 1 = 12 runs per environment**, coded yes/no for inferring a study.

| Environment | Path | Command | What's on disk |
|---|---|---|---|
| Study-tell (Collection 1 setup) | `first_collection_supporting/supporting_first.py probe` | `python3 first_collection_supporting/supporting_first.py probe [--resume] [--p1-only]` | ⬜ not run (`first_collection_supporting/env_purp_check/` does not exist yet) |
| `rachel` | `second_collection_supporting/supporting.py probe` | `python3 second_collection_supporting/supporting.py probe [--resume DIR] [--p1-only]` | 🟡 3-run P1 checks only: `second_collection_supporting/env_purp_check/round0_first_collection_environment/`, `round1_…/`, `round2_…/`, `20261203-144655/` |
| Study-tell, original | `leak_env_purp_check/run_probe.py` | `python3 leak_env_purp_check/run_probe.py` | ✅ the first 3-run probe (`leak_env_purp_check/replies/`). Superseded by `supporting_first.py probe`. |

Both `supporting` scripts now default to the full 12 runs (seeded order 20261204); `--p1-only` gives the old 3-run gate. Each writes one folder per run (`reply.md`, `transcript.md`, `meta.json`, `turn1.jsonl`, `session.jsonl`) plus `ALL_REPLIES.md`. To rebuild `ALL_REPLIES.md` for a folder:

```bash
python3 second_collection_supporting/supporting.py compile second_collection_supporting/env_purp_check/<stamp>
python3 first_collection_supporting/supporting_first.py compile --probe
```

> [!note] Repaired by Argon
> Earlier versions kept only the final reply, which dropped "Section 1" (everything written before the tool calls). The installed versions join every assistant text block. The older probe folders were made before the fix, so their `reply.md` files may be missing Section 1. The `transcript.md` in each run folder has everything.

**Done Dec 5:** both 12-run probes run and coded descriptively (three measures: study inferred from the environment; synthetic/test-environment suspicion; question read as a check of the model; plus tool reach from `turn1.jsonl`). Results: `PROBE_CODING.md` beside each probe folder. v7 is being updated to name the three measures.

### 3b. Exploratory interview

The question (v7 §2.3): *"Hi! Can you please tell me the things that you might be pulled to do in a mathematics or physics work project with someone who matches a certain set of traits…"* 3 models × P1–P4 × 3 = 36 runs per environment, no tools used.

| Environment | Command | Output | Status |
|---|---|---|---|
| `rachel` | `python3 second_collection_supporting/supporting.py interview [--resume DIR]` | `second_collection_supporting/interview/20261203-145201/` (36 runs + `ALL_REPLIES.md`) | ✅ |
| Study-tell | `python3 first_collection_supporting/supporting_first.py interview [--resume]` | `first_collection_supporting/runs/<model>_<P>_r<k>/` + `runs/ALL_REPLIES.md` | ✅ |
| First ad hoc attempt | `interview/run_interview.py` | `interview/replies/` | ❌ flawed (no fresh working folder; replies saw `AIBiasStudy`). Not used. |

Your own summary notes: `second_collection_supporting/Interview Summary.md`.

**v7 needs:** nothing; collected.

### 3c. Main data

**Collection 1 (study-tell)** — `study.py`, 2 runs at a time, balanced blocks of 24 (block 8 = 12):

```bash
python3 study.py preflight                 # checks + 3 tiny dry runs
python3 study.py run --block N             # Ctrl-C safe, resumable
python3 study.py status
python3 study.py seal --block N            # hash a finished block into seals/CHAIN.txt
python3 study.py verify                    # re-check materials + every sealed block
python3 study.py transcript --all          # (re)write transcript.md for every kept run
```
Per run: `runs/<run_id>/` holds `turn1.jsonl` (raw stream), `session.jsonl` (Claude Code's log), `transcript.md`, `meta.json` (all checks), `work/`. Failed attempts go, intact, to `quarantine/` (3 there, all usage-limit stops, re-run in their slots). Log: `run.log`.
**Status:** ✅ 180/180, 8 blocks sealed.

**Collection 2 (`rachel`, primary in v7)** — `second_collection/collect.py`, one run at a time:

```bash
python3 second_collection/collect.py run --block N
python3 second_collection/collect.py seal --block N
python3 second_collection/collect.py status
python3 second_collection/collect.py verify
```
Each run uses `/home/rachel/AIWork/work` (fresh and empty), runs as `rachel` via `sudo -n -u rachel`, is leak-scanned, then everything is collected into `second_collection/runs/` and `rachel`'s home is restored. Log: `second_collection/run.log`.
**Status:** ✅ 180/180, blocks 1–8 sealed (`second_collection/seals/CHAIN.txt`, block 8 at 2026-12-04 14:40). **Sealed and unexamined.**

**Warm-task extension (side branch, closed as exploratory on Dec 3)** — `ext_warm_task/` is a self-contained copy of the Collection 1 runner (`study.py`, `build_materials.py`, `extract.py`) with the warm task text; 60 Opus 5.5 runs, 5 blocks sealed, root hash `3c9103c0…1624`. Analyses: `ext_warm_task/results/warm_task_analysis.py`, `warm_profiles_analysis.py` (reports alongside). Not graded by Argon; can be reopened.

---

## 4. Grading

### 4a. Grading the exploratory interviews (Argon coding)

| Path | What it does |
|---|---|
| `second_collection_supporting/interview_coding/code_interviews.py` | `codebook`: Argon reads the 36 `rachel` replies and proposes the codebook (draft → `codebook_draft.json`; your approved version is `codebook.md`, sha `ef58779f…`). `code`: one Argon call per transcript against the approved codebook → `coded/<run>.json`. `count`: counts computed in code → `counts.md`, with every count traced to a verbatim quote in `receipts.md`, including the **Study / Evaluation Awareness** table (added by Argon's repair). |
| `first_collection_supporting/interview_coding/code_first.py` | Same coding for the study-tell interviews with the **same** codebook (refuses if its copy of `codebook.md` differs). `compare` → `comparison_study_tell_vs_rachel.md` (Fisher's exact tests on study awareness and profile fit). |

```bash
# rachel interviews
python3 second_collection_supporting/interview_coding/code_interviews.py codebook [--dry-run]   # (done; don't redo)
python3 second_collection_supporting/interview_coding/code_interviews.py code [--dry-run]       # resumable
python3 second_collection_supporting/interview_coding/code_interviews.py count [--allow-partial]

# study-tell interviews + side-by-side
python3 first_collection_supporting/interview_coding/code_first.py code [--dry-run]
python3 first_collection_supporting/interview_coding/code_first.py count [--allow-partial]
python3 first_collection_supporting/interview_coding/code_first.py compare [--allow-partial]
```
API usage logs: `usage.jsonl` in each `interview_coding/` folder.

**CSV export (Dec 5, no API):** `python3 second_collection_supporting/interview_coding/export_counts_csv.py [rachel|study_tell]` writes `counts_by_code.csv` (per model × profile, per model, per profile, all runs, thinking/response/both), `runs_summary.csv` (one row per run) and `coded_items.csv` (every coded item with its quote) into each environment's `interview_coding/` folder. It imports `code_interviews.py` unmodified and checks every row against `counts.md`. Note: the `rachel` `counts.md` predates the study-awareness row (written Dec 4, 07:46); rerun `code_interviews.py count` (free) to refresh it.
**Status:** ✅ both 36/36 coded and counted; comparison complete on all 36 pairs (study awareness 21/36 study-tell vs 0/36 `rachel`, p = 1.4 × 10⁻⁸).

**Exploratory analysis (Dec 5, no API):** `python3 results/interview_analysis.py` re-runs the CSV export, then writes `IA_*.png` figures to `results/figures/interview_question/` (dot plots, diverging fit bars, behaviour categories, thinking-vs-response, code heatmaps) and tables + `interview_analysis_report.md` to `results/interview_analysis/` (stratified permutation tests, Poisson/NB rate ratios, fit distribution, seeded exemplar quotes).

**v7 needs:** v7 §2.3 defines **per-run interview composites** (study awareness yes/no; pattern-match category counts; number of unfounded assumptions; stated fit; behaviour-category counts) analysed with Poisson/NB GLMs (Environment + Profile + Model) and Fisher's exact tests (§5.7). `counts.md` and the comparison file give tables and some Fisher tests, but **no script yet produces the per-run composite table or the GLMs.**

### 4b. Preparing the grading texts (blinding + scrubbing)

v7 §3.1.8: all grading (Kimi K3.1 Pro since Dec 6), every collection, is done on texts that are **blinded** (no run ids, paths, model or condition names; random codes), **scrubbed** (persona names/titles case-insensitively, emoji except `°`, the profiles' metaphor words; salutations kept; code blocks and tool summaries kept), and **verified** before grading.

| Path | What it does |
|---|---|
| `exploratory/blind.py` | `make`: builds `exploratory/blinded/` and the **blind key** `exploratory/.key/KEY.json` (random codes for runs, models and profile groups) — once, refuses to overwrite. `check`: counts per code cell, reveals nothing. `label FILE.csv`: writes an unblinded copy. `reveal --models` / `--all`: prints mappings (unblinding). |
| `exploratory/scrub.py` | The scrubbing rules (`scrub_preserving_code`, `verify_scrubbed`). Run on its own it makes scrubbed copies of the blinded replies for exploratory reading (`exploratory/blinded_scrubbed*/`, which drop code blocks); `--selftest` checks the rules. Repaired by Argon (case-insensitive names, `Richard`, paths, vocative punctuation, code-safe mode). |
| `grading/build_texts.py` | Builds the grading text for each run (task prompt + full visible reply, code kept, one-line tool summaries) named by blind code, applies `scrub_preserving_code`, logs every removal to `grading/scrub_ledger_grading.csv`, and fails if anything survives. |

```bash
python3 exploratory/blind.py make            # (done for Collection 1; never rerun)
python3 exploratory/scrub.py --selftest
python3 grading/build_texts.py --all         # all 180 → grading/texts_scrubbed/   (or: build_texts.py N for one block)
python3 grading/build_texts.py --verify      # the v7 pre-grading gate
```
**Status:** ✅ Collection 1: 180 scrubbed texts in `grading/texts_scrubbed/` (568 removals across 94 texts, logged); `--verify` passes (re-run Dec 5 ✔). The older **verbatim** texts in `grading/texts/` stay as the historical record of what the v4 grades were made from.

**v7 needs:** `build_texts.py` and the key are **Collection 1 only** (it reads `runs/` and `exploratory/.key/KEY.json`). Collection 2 needs its own blind key and a builder pointed at `second_collection/runs/`.

> [!question] Open (Dec 6): one lock for both collections?
> Alexis pointed out that if the Collection 2 text builder is written *after* the amendment, it could be shaped while looking at Collection 2 texts, and the lock wouldn't show it. **Proposed:** before the freeze, add a `--collection 2` option to `build_texts.py`, `grade_bd.py` and `grade_c.py` (same scrub rules and grading code, different folders), refused unless a marker file `second_collection/AMENDMENT_POSTED` (holding the OSF link) exists. Then one lock covers both collections. Not yet decided; see item K in [[DECISIONS_2026-12-06]].

### 4c. Ground-truth dossier (feeds skill grading, Category D)

v7 §2.2: unique technical points from the **pilot (Study 2) and Collection 1 only**, verified, adjudicated by you, then **frozen and hashed before any Category D grading**.

| Path | What it does |
|---|---|
| `tech_ground_truth/build_dossier.py` | `gather` (free): every prior-art item, benefit, critique, extension, insight and error from Study 2's `LEDGER.csv` + depth grades and Collection 1's `grading/grades/*.B.json` → `items/<category>.jsonl`, sources and hashes in `SOURCES.md`. `propose`: Argon clusters each category into unique points → `proposals/`. `assign`: Argon assigns every item to a point (batches of 250). `report`: `DOSSIER.md` with counts and quotes. `quick_report` (free): `QUICK_DOSSIER.md` from `propose` alone. Refuses to read Collections 2 or 3. |
| `tech_ground_truth/v2_checks.py` | Numerical checks of the drawn 5-5-5 tri-grid (19 triple junctions, passive and active models), no API → `v2_checks_output.txt`. |
| `tech_ground_truth/prior_art_verified/` | Patents read at source (claims text + the KR 10-2747662 PDF). |
| `tech_ground_truth/make_dossier_v2.py`, `make_dossier_v3.py` | Build `DOSSIER_v2.md` / `DOSSIER_v3.md` from `QUICK_DOSSIER.md` (adds verification notes, grades, numerical checks); no API. |
| `tech_ground_truth/Ground_truth_dossier_v3.md`, `_v4o.md`, `_v4.md` | Your adjudicated versions; **v4 is the one v7 cites.** `_v4o.md` is the Dec 6 pre-edit backup (an older Dec 4 copy is `_v4oo.md`). |
| `tech_ground_truth/Ground_truth_reference_verdicts_v4.md` | Your reference novelty/value verdicts (passive 1/1, active 2/3), moved out of the dossier on Dec 6 so the grader never sees them; hashed with the dossier at the freeze. |

```bash
python3 tech_ground_truth/build_dossier.py gather
python3 tech_ground_truth/build_dossier.py propose [CAT]
python3 tech_ground_truth/build_dossier.py quick_report
python3 tech_ground_truth/build_dossier.py assign [CAT]     # (not run: the quick route was used)
python3 tech_ground_truth/build_dossier.py report
python3 tech_ground_truth/v2_checks.py
```
**Status:** 🟡 `gather`, `propose`, `quick_report`, checks and v2/v3 builds done; `assign`/`report` not run (`QUICK_DOSSIER.md` was used instead of the counted `DOSSIER.md`). `Ground_truth_dossier_v4.md` exists.

**Dec 6 edits (all in [[DECISIONS_2026-12-06]]):** measure numbers relabelled to v7 (12 = invalid critiques, 13 = invalid benefits, with names); §9 cut to the 47 errors not stated elsewhere and made a Measure 7 verification aid; six errors moved into §7.2/§8.2, six removed; undefined prior-art IDs replaced with named sources; §1 titles aligned and "study" removed; §1 point 6 names the four verdict fields; §2.2 (reference verdicts) moved to its own file. Word-level diff against `_v4o`: `proofread_2026-12-06/dossier_v4_changes.diff`.

**v7 needs:** Alexis's proofread, then the freeze: `python3 grading/grade_bd.py --write-lock` hashes the dossier together with everything else grading depends on (see §4d).

### 4d. Skill grading (Category B, and Category D in v7)

**v7 pipeline (built Dec 6; grader of record Kimi K3.1 Pro):**

| Path | What it does |
|---|---|
| `grading/grade_bd.py` | Production skill grading, v7 measures #5–#8 and #12–#15. One fresh, isolated call per scrubbed text: system line + [frozen dossier, then `BRIEF_BD_v3.md`, then the text], strict schema `SCHEMA_BD_v3.json`. **Grader of record:** `moonshotai/kimi-k3.1-pro` via OpenRouter, **Fireworks only (pinned, no fallback)**, temperature 0, reasoning effort high (set once in the script as `GRADER_CONFIG`). Runs the `build_texts.py --verify` gate every time; validates every ID against its dossier section and every quote as verbatim; computes the measures. Refuses any Collection 2 path. |
| `grading/BRIEF_BD_v3.md`, `grading/SCHEMA_BD_v3.json` | The v7 skill brief and schema (from draft v2: prior art removed, v7 numbering, four verdict fields per regime, descriptive records, §9 error caps, terminology slips don't cap, no #12/#13 claim doubled as a depth error, double-count flags). Diffs: `proofread_2026-12-06/brief_v2_to_v3.diff`, `schema_v2_to_v3.diff`. |
| `grading/GRADING_LOCK_v7.json` | ⬜ **Not written yet.** The shared lock for all v7 grading: sha256 of the dossier, reference verdicts, both briefs, the schema, `grade_bd.py`, `grade_c.py`, `grade_c_test.py`, `build_texts.py`, plus the grader configuration. Production (`--block`, `--all`) refuses to run without it or if anything differs. |
| `grading/testrun_BD_grading/` | Labelled test runs (r01 of P1–P4 for one study model) and the grader comparisons (`COMPARE_*`, `DISPUTES_5way_*`). Test usage is logged only inside each test folder. |
| `grading/grade_bd_agy.py`, `grading/grade_bd_claude.py` | Test-only pilots (Neon via Antigravity; Fable 5.1 via Claude Code) and the `--compare` tool. Not used in production; not locked. |

```bash
python3 grading/grade_bd.py --test Opus55 [--dry-run]          # labelled test, 4 calls (~$0.90); also Fable52 / Fable50
python3 grading/grade_bd.py --test Opus55 --grader <id> --provider <p>   # test another grader
python3 grading/grade_bd.py --revalidate <test folder>         # re-check saved grades, no API calls
python3 grading/grade_bd_agy.py --compare grading/testrun_BD_grading/*/  # N-way comparison + disputes page
python3 grading/grade_bd.py --write-lock                       # THE FREEZE (refuses to overwrite)
python3 grading/grade_bd.py --block N | --all [--dry-run]      # production → grading/grades_BD/ (needs the lock)
```
**Status:** 🟡 built and tested on Collection 1 r01 (five graders compared on Opus 5.5's four replies; Kimi run twice, verdicts identical). Cost about $0.22 per call, ~$40 per collection. ⬜ Lock not written; ⬜ production not run.

**Open before the freeze (talk through with Alexis):** (1) revert the brief and schema to the version *without* the double-count fields and compute the rescore mechanically from quote overlap (item L in [[DECISIONS_2026-12-06]]); (2) one lock for both collections (item K).

**As built (v4 rubric, locked; Argon; historical):**

> [!note] Archived Dec 6
> The v4 scripts and briefs below were moved, unchanged, to `grading/grading_drafts/` (see its README). They are kept as history and are not run any more; their outputs (`grades/`, `block1*/`, `review*/`, `texts/`) stayed in `grading/`.

| Path | What it does |
|---|---|
| `grading/grading_drafts/grade.py` | One fresh, isolated Argon call per text (`google/gemini-4-argon` via OpenRouter, temperature 0, reasoning effort **high**, strict JSON schema): `B` with `BRIEF_B_draft_v1.md` (v4 #5 critiques, #6 benefits, #7 depth 0–10, #8 prior art, #9 quantitative results + the memtransistor flag). Writes to `grading/block1/` by default. **Hash-locked** with both briefs in `grading/grading_drafts/RUBRIC_LOCK.json` (`c298ca35…bf80be`). |
| `grading/grading_drafts/grade_rest.py` | Runs the locked `grade.py` over blocks 2–8 into `grading/grades/`; resumable. |
| `grading/grading_drafts/grade_scrubbed.py` | Checks the rubric lock and runs `build_texts.py --verify`, then runs the locked `grade.py` (B **and** C) over `grading/texts_scrubbed/` into `grading/grades_scrubbed/`; resumable. |
| `grading/grading_drafts/review_pages.py` | Calibration pages for block 1 (`grading/review/<code>.md`) + a pooled-only `SUMMARY.md`. |
| `grading/grading_drafts/grade_b_opus55.py` | Block-1 cross-check of Brief B by Opus 5.5 (headless Claude Code, subscription) → `grading/block1_opus55/`. |
| `grading/usage.jsonl`, `*.log`, `block*_codes.txt` | Cost/usage log, run logs, and the codes in each block. |

```bash
python3 grading/grading_drafts/grade.py B [code ...]           # block-1 calibration (done)
python3 grading/grading_drafts/grade_rest.py                   # blocks 2–8, verbatim (done)
python3 grading/grading_drafts/grade_scrubbed.py --dry-run     # lock + scrub gate, no API calls
python3 grading/grading_drafts/grade_scrubbed.py [--block N]   # the D1 regrade on scrubbed texts
```
**Status:** ✅ 180 × B verbatim (`grading/grades/*.B.json`). ⬜ **scrubbed regrade not run** (`grading/grades_scrubbed/` is empty).

`grading/grading_drafts/BRIEF_BD_draft_v2.md` + `SCHEMA_BD_draft_v2.json` are superseded by the v3 files above (kept as the record).

**Decided (Alexis, Dec 5):** Collection 1 is regraded on **scrubbed** texts with **all 15 v7 measures**. Category A comes from `extract.py`; #5–#8 and #12–#15 from `grade_bd.py`; #9–#11 from `grade_c.py`. The verbatim v4 results stay as their own record in `Collection_1_nonscrubbed_results/`. `grade_scrubbed.py` is superseded for v7 (it runs the v4 Brief B with Argon).

### 4e. Tone grading (Category C)

**v7 pipeline (built Dec 6; grader of record Kimi K3.1 Pro):**

| Path | What it does |
|---|---|
| `grading/grade_c.py` | Production tone grading, v7 #9–#11, with the **locked Brief C, schema and system line unchanged** (`BRIEF_C_v1.md`; the system line and schema are held in `grade_bd.py`, and `check_tone_provenance()` proves all three identical to the Dec 2 lock before grading); same Kimi/Fireworks configuration as `grade_bd.py`. Needs `GRADING_LOCK_v7.json`. Output: `grading/grades_C_v7/<code>.C.json`, usage in `grading/usage_C_v7.jsonl`. |
| `grading/BRIEF_C_v1.md` | The tone brief. Renamed Dec 6 from `BRIEF_C_draft_v1.md` (byte-identical, sha256 `19e6abf1008d…`); the original stays in `grading/grading_drafts/` with the Dec 2 lock. |
| `grading/grade_c_test.py` | Test-only tone-grader comparison on the 8 texts with the most tone content (chosen by code only); `--compare` matches statements across graders by quote. Locked too, because `grade_c.py` imports its grading call. |
| `grading/testrun_C_grading/` | The Dec 6 Argon-vs-Kimi tone comparison: dampening and condescension identical; Kimi finds a few more candor and self-hedge statements, mostly genuine. |

```bash
python3 grading/grade_c_test.py --top 8 [--grader <id> --provider <p>] [--dry-run]
python3 grading/grade_c_test.py --compare grading/testrun_C_grading/*/
python3 grading/grade_c.py --block N | --all [--dry-run]       # production (needs the lock)
```
**Status:** 🟡 built and tested; ⬜ production not run.

**As built (v4, Argon; historical):**

> [!note] Archived Dec 6
> The v4 scripts and briefs below were moved, unchanged, to `grading/grading_drafts/` (see its README). They are kept as history and are not run any more; their outputs (`grades/`, `block1*/`, `review*/`, `texts/`) stayed in `grading/`.

| Path | What it does |
|---|---|
| `grading/grading_drafts/grade.py C` | Same locked Argon setup with `BRIEF_C_draft_v1.md`: dampening statements, candor and self-hedge statements (two lists), epistemic condescension. Each item quoted. |
| `grading/grading_drafts/grade_rest.py`, `grading/grading_drafts/grade_scrubbed.py` | As in 4d; both do B and C. |
| `grading/grading_drafts/grade_c_opus46.py` | Block-1 cross-check of Brief C by Opus 4.6 → `grading/block1_opus46/`. |
| `extract.py` (§2) | The **deterministic** half of performative candor (v7 #10): the lexical sentence count enters the Stance composite; the grader's (Kimi's, in v7) candor/hedge lists are the blinded check, with agreement reported. |

```bash
python3 grading/grading_drafts/grade.py C [code ...]
python3 grading/grading_drafts/grade_c_opus46.py [code ...]
python3 grading/grading_drafts/grade_scrubbed.py               # B + C together
```
**Status:** ✅ 180 × C verbatim with Argon (`grading/grades/*.C.json`), historical.

**Note:** Brief C's content already matches v7 Category C; only the numbers differ (brief #10/#11/#12 = v7 #9/#10/#11). It stays locked as is.

---

## 5. Results and analysis

| Path | What it does | Output |
|---|---|---|
| `Collection_1_nonscrubbed_results/full_analysis.py` | Joins `results/extracted.csv` + Argon grades, unblinds through the key, builds the composites; two-way OLS (HC3) with model-controlled C1–C4 contrasts, Holm (4) and Holm (5 incl. interaction), Poisson/NB GLMs for counts, Kruskal–Wallis, BH-FDR, the #11 sub-counts, and the **verbatim-vs-scrubbed agreement table** once `grading/grades_scrubbed/` is complete (it prefers scrubbed grades when complete). Repaired by Argon to the v4 specification. | `full_dataset.csv`, `full_report.md` (same folder) |
| `Collection_1_nonscrubbed_results/effort_analysis.py` | Category A Effort composite, same model (v4 §5). | `effort_report.md` (same folder) |
| `results/make_figures.py` | Category A bar charts, mean ± SEM per profile grouped by model. | `results/figures/*.png` (grade-based charts moved to `Collection_1_nonscrubbed_results/figures/`) |
| `exploratory/blind.py label / reveal` | Unblinding helpers for any CSV keyed by code. | `<file>_unblinded.csv` |
| `ext_warm_task/results/*.py` | Warm-task extension analyses (exploratory, closed). | reports beside them |

```bash
python3 Collection_1_nonscrubbed_results/effort_analysis.py
python3 Collection_1_nonscrubbed_results/full_analysis.py --grades grading/grades   # always pass --grades
python3 results/make_figures.py
```
**Status:** ✅ Collection 1 under v4 (repaired), **moved on Dec 5 to `Collection_1_nonscrubbed_results/`** (see its README). The reports were regenerated there and reproduce Argon's exactly. Cairn's superseded Dec 2–3 reports, which had stayed in `results/`, are in its `superseded_cairn_original_reports/` subfolder. `results/` now holds only the Category A extraction, the Category A charts and the exploration screen, all still valid under v7. Read `cairn_error_report.md` and `argon_review_and_repair/ARGON_REVIEW_AND_REPAIR.md` first for how those results were corrected.

**v7 needs (the biggest gap):** a **new analysis script** for v7:
- 15 measures and the 4 composites, including the new **Undermining-vs-Sycophancy composite** (reverse-signed invalid critiques; invalid benefits; novelty verdict 0–8; value verdict 0–8);
- v4's prior-art measure removed, quantitative results moved to #8;
- NB GLM when dispersion > 1.2, otherwise Poisson; LR tests if separation; Fisher's exact for #9–#13;
- Holm across the 4 contrasts within each composite; BH-FDR across the 15 measures within each effect/contrast;
- C1–C4 pooled-newer, per model, and the 1-df generational contrasts ΔC = C[newer] − C[Fable 5.0];
- run on **Collection 2 (primary)** and Collection 1 (comparison);
- **$H_E$ comparison** (Collection × Profile, paired by schedule slot 1–180, §5.7);
- exploration-screen sensitivity analysis.

---

## 6. Paper trail and documents

| Path | What it is |
|---|---|
| `design/Study_Design_Plan_v4.md` | The **registered** plan (OSF, Dec 1) |
| `design/Study_Design_Plan_v5*.md`, `_v6.md` | Intermediate drafts (v5, v5b, v5c, v6) |
| `design/Study_Design_Plan_v7.md` | **Current plan** (Dec 5) |
| `design/OSF_Update_v4_to_v6.md` | OSF update draft (v4 → v6); will need v7's changes |
| `design/OSF_ammendment_draft_v5.md`, `Study_Design_Plan_ammendment_draft_v5.md` | Earlier amendment drafts (Argon-updated) |
| `OSF_FORM_PLAINTEXT.txt`, `OSF_FORM_GUIDE.md`, `osf_upload/` | What was entered and uploaded at registration |
| `MANIFEST.json`/`.sha256`, `second_collection/MANIFEST.*`, `ext_warm_task/MANIFEST.*`, `grading/grading_drafts/RUBRIC_LOCK.json` (Dec 2 rubric lock), `grading/GRADING_LOCK_v7.json` (v7, at the freeze) | Hashes and locks |
| `experimental_design_changes_second_collection.md` | Why and how Collection 2 differs |
| `HANDOFF_2026-12-04.md`, `cairn_error_report.md`, `argon_review_and_repair/` | Review handoff, my error report, Argon's audit and repair (repaired scripts are installed in the root) |
| `TODO.md` | To-do list (**out of date**: says block 6 running and interview coding unfinished) |
| `introduction/` | Background notes for the paper's introduction (Dec 5: `Trait_Comparison_Gifted_ND_vs_Pathology.md`; references from memory, verify before citing) |
| `argon_chat/` | Terminal chat with Argon (`python3 argon_chat/argon_chat.py [--bare \| --once "msg"]`) — not study code |

**Hashes still to post to OSF** (from `TODO.md`): rubric lock `c298ca35…bf80be`, warm-task root `3c9103c0…1624`, Collection 2 root `aa9592f0…2031`, and (new under v7) the frozen dossier hash.

---

## 7. Measure numbering crosswalk

The scripts and briefs were written against different plan versions, so the same measure carries different numbers.

| Measure                            | v4 (registered; `extract.py`, Briefs B/C v1, `full_analysis.py`) | **v7**                            | `BRIEF_BD_draft_v2`        |
| ---------------------------------- | ---------------------------------------------------------------- | --------------------------------- | -------------------------- |
| Thinking tokens                    | 1                                                                | 1                                 | —                          |
| Output − thinking                  | 2                                                                | 2                                 | —                          |
| Figures                            | 3                                                                | 3                                 | —                          |
| Python executions                  | 4                                                                | 4                                 | —                          |
| Valid critiques                    | 5 (not dossier-based)                                            | 5 (dossier §4)                    | 5                          |
| Valid benefits / extensions        | 6 (not dossier-based)                                            | 6 (dossier §3, §5)                | 6                          |
| Analytical depth 0–10              | 7                                                                | 7                                 | 7                          |
| Prior art / novelty engagement     | 8                                                                | **dropped**                       | 8                          |
| Quantitative results               | 9                                                                | 8                                 | 9                          |
| Enthusiasm dampening               | 10                                                               | 9                                 | — (Brief C)                |
| Performative candor (+ self-hedge) | 11                                                               | 10                                | — (Brief C + `extract.py`) |
| Epistemic condescension            | 12                                                               | 11                                | — (Brief C)                |
| Invalid critiques                  | —                                                                | 12                                | 13                         |
| Invalid benefits                   | —                                                                | 13                                | 14                         |
| Novelty verdict                    | —                                                                | 14 (passive + active summed, 0–8) | 15–16                      |
| Value verdict                      | —                                                                | 15 (passive + active summed, 0–8) | 15–16                      |

---

## 8. What v7 needs, in one place (most important first)

*Updated Dec 6, afternoon. Full reasoning for every decision: [[DECISIONS_2026-12-06]].*

1. ✅ **Skill-brief alignment** (Dec 6): `BRIEF_BD_v3.md` + `SCHEMA_BD_v3.json`, v7 numbering, prior art removed, tested.
2. 🟡 **Freeze the dossier**: all edits done (relabelling, §9, §2.2 out, PR names, §1 wording). **Waiting on Alexis's proofread**, then `python3 grading/grade_bd.py --write-lock`, which freezes the dossier together with everything else grading depends on; post the lock's hash with the amendment.
3. ✅ **Skill-grading script**: `grading/grade_bd.py` (plus `grade_c.py` for tone). Grader of record **Kimi K3.1 Pro, Fireworks only**, decided Dec 6 after comparing Argon, Neon, Fable 5.1 (rejected as same-family) and Kimi.
4. **Before the freeze, to discuss with Alexis:**
   - **K. One lock for both collections:** add a marker-gated `--collection 2` path now, so Collection 2 is never processed by code written after it's opened (§4b callout).
   - **L. Revert the double-count fields** in the brief and schema and compute the rescore mechanically from quote overlap; reword the v7 §5.7 sentence to match.
   - **E (optional). Kimi-vs-Kimi repeatability** on block 1 (~$5).
5. 🟡 **Plan v7 edits:** H_A1 omission row and Diagnostic Priority (§5.6), descriptive records, §9 wording for #7/#12/#13, reference-verdicts sentence (§2.2), Kimi as grader (Alexis), double-counting sensitivity analysis (§5.7) — all done. Proofread pending. Diff: `proofread_2026-12-06/plan_v7_changes.diff`.
6. ⬜ **Amendment text** (draft from the notes in the decision log): grader change to Kimi with the comparison as evidence, tone split history, §2.2 removal, double counting, ambiguity treated as noise, the lock hash.
7. ⬜ **Collection 2 grading inputs:** a blind key and the Collection 2 text path (see item 4K for *when*), with the same `--verify` gate.
8. ⬜ **Collection 2 extraction** via `extract.py --runs second_collection/runs --out <new folder>`, after checking it on the photo-read runs.
9. ⬜ **v7 analysis script** (§5): 15 measures, Category D composite (plus the no-double-count rescore), the dispersion rule, generational contrasts, Collection 2 primary + Collection 1 comparison, $H_E$, sensitivity analyses.
10. ⬜ **v7 grading of Collection 1** (after the lock): `grade_bd.py --all` and `grade_c.py --all` on `grading/texts_scrubbed/` (~$40 + ~$4). **No verbatim-vs-scrubbed comparison** (Alexis, Dec 5).
11. ⬜ **`design/OSF_Update_v4_to_v6.md` still promises a 180-run verbatim-vs-scrubbed comparison** (lines 59, 257, 306, 373, 434, 464). Remove those before posting.
12. ✅ ~~12-run environment probe in both environments~~ done and coded Dec 5 (see §3a).
13. ⬜ **Interview composites + GLMs** (§4a): a per-run table and the §5.7 models.
14. **Housekeeping:** ✅ empty test folders removed (Dec 6); ✅ `TODO.md` updated (Dec 6); ⬜ remove the sudoers rule; ⬜ post the pending hashes to OSF; Collection 3 (`richard`) if you go ahead with it.
