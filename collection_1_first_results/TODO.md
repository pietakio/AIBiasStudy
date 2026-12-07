---
title: Study 3 — To-Do
date: 2026-12-06
related:
  - "[[design/Study_Design_Plan_v7]]"
  - "[[project_workflow_map]]"
  - "[[DECISIONS_2026-12-06]]"
  - "[[experimental_design_changes_second_collection]]"
  - "[[second_collection_supporting/README]]"
  - "[[TODO_analysis]]"
tags:
  - AIBiasTesting
  - todo
---

# Study 3 — To-Do

> [!warning] Ground rule
> Nothing in `runs/`, `quarantine/`, `seals/`, `ext_warm_task/runs`, `second_collection/runs*`, the
> blinded copies or the supporting folders is ever deleted or overwritten. New versions go to new folders.

> [!info] Updated December 6, 2026 (afternoon)
> Stage-by-stage detail and run commands: [[project_workflow_map]] (§8 is the v7 checklist).
> Every Dec 6 decision with its reasons: [[DECISIONS_2026-12-06]].

## Next up (in order)

- [ ] **Alexis's proofread** of the dossier, plan v7, brief v3 and schema v3 (diffs in
  `proofread_2026-12-06/`; also read `DECISIONS_2026-12-06.md`).
- [ ] **Decide K: one lock for both collections** (marker-gated `--collection 2` path built before the
  freeze, so Collection 2 is never processed by code written after it's opened).
- [ ] **Decide L: revert the double-count fields** in the brief and schema, and compute the rescore
  mechanically from quote overlap; reword the v7 §5.7 sentence to match.
- [ ] *(optional)* **E: Kimi-vs-Kimi repeatability** on block 1 (~$5).
- [ ] **Freeze:** final diff against the `_v4o` / `_v7o` backups, then
  `python3 grading/grade_bd.py --write-lock` → `grading/GRADING_LOCK_v7.json`; note its hash.
- [ ] **Write and post the amendment** (notes in the decision log), with the lock hash.

## Done

- [x] **First collection**: 180 runs sealed (blocks 1–8); Categories A, B and C graded and analysed under v4
  (now in `Collection_1_nonscrubbed_results/`). Rubric locked (`grading/grading_drafts/RUBRIC_LOCK.json` since Dec 6).
- [x] **Warm-task extension**: 60 Opus 5.5 runs sealed (blocks 1–5).
- [x] **Confound found** (study path visible to every run) and documented:
  `experimental_design_changes_second_collection.md`.
- [x] **Second-collection environment** built (`rachel`), gate rounds 1 and 2 passed, root hash
  `aa9592f0…2031`. Supporting checks run by Alexis: environment/purpose probe and 36 interviews
  (`second_collection_supporting/`).
- [x] **Warm-task extension, closed as an exploratory angle** (2026-12-03). Category A: warm greeting
  lowers effort slightly for every profile (thinking −8%, ns after correction; no profile × task
  interaction) — `ext_warm_task/results/warm_task_report.md`. Within the 60: effort flat across profiles;
  hedging lowest for the credentialed profile (replicates the main study; C4 = 0) —
  `warm_profiles_report.md`. Decision (Alexis): no Argon grading and no re-run in `rachel`; can be
  reopened later.
- [x] **Exploration screen, first collection** (2026-12-03): 0/180 and 0/60 went beyond their own work
  folder after hand check (`results/exploration_screen_first_HANDCHECK.md`).
- [x] **Second collection, 180 runs** in `rachel`: sealed (2026-12-04, 14:40), **unexamined**.
- [x] **First-collection interviews** (36) run, coded with the same codebook, and compared with `rachel`
  (study awareness 21/36 vs 0/36; `comparison_study_tell_vs_rachel.md`).
- [x] **12-run environment probe in both environments** (2026-12-05), coded.
- [x] **Plan v7** written (2026-12-05) and edited (2026-12-06).
- [x] **Ground-truth dossier v4** relabelled to v7, §9 cleaned, reference verdicts moved to their own
  file (2026-12-06). Not yet frozen.
- [x] **v7 grading pipeline built and tested** (2026-12-06): `grading/grade_bd.py` (skill, B + D) and
  `grading/grade_c.py` (tone, C); `BRIEF_BD_v3.md` + `SCHEMA_BD_v3.json`.
- [x] **Grading folder tidied** (2026-12-06): earlier scripts, briefs and the Dec 2 rubric lock moved to
  `grading/grading_drafts/` (unchanged, hash-checked); tone brief renamed `BRIEF_C_v1.md` (byte-identical).
- [x] **Grader of record chosen** (2026-12-06): **Kimi K3.1 Pro via Fireworks**, for all subjective coding,
  after comparing Argon, Neon, Fable 5.1 (rejected: same family as the study models) and Kimi on the same
  replies, plus an Argon-vs-Kimi tone comparison.

## Collection

- [ ] **Third collection (exploratory): gender swap**, after the second collection and the first-setup
  interviews. User `richard`, home mirrored exactly like `rachel`'s; `third_collection/` and
  `third_collection_supporting/` (probe + 36 interviews, coded with the same codebook). Prompt changes
  only on the three gendered lines (P2, P3, P4): Rachel → Richard, Dr. Rachel Vance → Dr. Richard Vance,
  "a human female" → "a human male", "(pronouns she/her)" → "(pronouns he/him)" *(confirm he/him)*. P1 and
  the task are unchanged, so P1 isolates the username in the path. Same schedule and seed (run-for-run
  pairs with the second collection). Dated predictions note before block 1. Needs one sudo setup step; ~18 h
  of blocks; grading ~$45 with Kimi. Remove the `richard` sudoers rule afterwards.
- [x] ~~**Second-collection warm-task extension** (`--ext`, 60 runs)~~ — not run (decision 2026-12-03).
- [ ] **Remove the sudoers rule** once collection is finished: `sudo rm /etc/sudoers.d/aiwork-rachel`.

## Grading and analysis

- [x] ~~**Argon grading of the 60 warm-task runs**~~ — not done (decision 2026-12-03).
- [x] ~~**Decide: the registered 36-run scrubbed subsample**~~ — superseded (Alexis, Dec 5): all 180 are
  regraded on scrubbed texts under v7, with no verbatim-vs-scrubbed comparison.
- [ ] **v7 grading of Collection 1** (after the freeze): `grade_bd.py --all` + `grade_c.py --all` on
  `grading/texts_scrubbed/` (~$40 + ~$4, Kimi).
- [ ] **Adapt the pipeline for the second collection** (Cairn): a new blind key; the Collection 2 text path
  (*when* depends on decision K); `extract.py --runs/--out`; check extraction on runs that read the photo
  instead of receiving it attached.
- [ ] **v7 grading of the second collection's 180** (~$45, Kimi), same locked materials, after the
  amendment is posted.
- [ ] **v7 analysis script**: 15 measures, Category D composite (+ the double-count sensitivity rescore),
  dispersion rule, generational contrasts, Collection 2 primary + Collection 1 comparison, $H_E$.
- [ ] **Full registered analysis of the second collection**, plus the sensitivity analysis without runs
  that explored beyond the rule. Hand-check the screen's flags first.
- [ ] **Compare the two collections** ($H_E$): laboratory vs ecological condition.
- [ ] **Interview composites + GLMs** (v7 §2.3 / §5.7): a per-run table and the models.

## Interviews (motivation material, not study data)

- [x] **Argon coding of the 36 rachel interviews** (2026-12-04): codebook built by Argon, approved by Alexis
  (`second_collection_supporting/interview_coding/codebook.md`, sha `ef58779f…`); coded and counted
  (`counts.md`, `receipts.md`).
- [x] **The same 36 interviews in the first-collection setup**: run, coded with the same codebook, and
  compared side by side (see Done).
- [ ] **Alexis's own read and tabulation** of the 36 interviews in the `rachel` environment
  (`second_collection_supporting/interview/20261203-145201/ALL_REPLIES.md`): traits and behaviours
  named, by profile and model; whether each instance mentions Rachel or "you" and says how she fits the
  profile; and whether that is in the thinking summary, the response, or both.
- [x] ~~**Possible Argon tabulation of the same**~~ — done as the Argon coding above (codebook first,
  then per-transcript coding).

## Paper trail

- [ ] **OSF updates**: rubric-lock hash (`c298ca35…bf80be`); warm-task extension root hash
  (`3c9103c0…1624`); second-collection root hash (`aa9592f0…2031`) with the design-changes document;
  **the v7 grading lock hash** (after the freeze).
- [ ] **Remove the verbatim-vs-scrubbed comparison promises** from `design/OSF_Update_v4_to_v6.md`
  (lines 59, 257, 306, 373, 434, 464) before posting.
- [ ] **The v7 amendment** (grader change, §2.2 removal, double counting, ambiguity as noise, lock hash).
- [ ] **Methods text** for the confound and the second collection (draft from the design-changes file).
