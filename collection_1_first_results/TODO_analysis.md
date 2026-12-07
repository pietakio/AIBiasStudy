---
title: Study 3 — Analysis To-Do
date: 2026-12-02
related:
  - "[[design/Study_Design_Plan_v4]]"
  - "[[analysis/EXTRACTION_SPEC]]"
  - "[[RUNNER_GUIDE]]"
tags:
  - AIBiasTesting
  - todo
---

# Study 3 — Analysis To-Do

> [!note] Superseded on 2026-12-03 by [[TODO]]. Kept as history.

> [!success] Done
> - [x] All 180 runs collected; blocks 1–8 sealed (`seals/CHAIN.txt`, block 8 sealed 2026-12-02 14:48). 3 failed attempts in `quarantine/` were re-run in their schedule slots.
> - [x] Blinded working copy: `exploratory/blinded/` (random run codes; profiles = GA–GD, models = MX–MZ). Key in `exploratory/.key/KEY.json`, never printed. Undo with `exploratory/blind.py label | reveal --models | reveal --all`.
> - [x] Scrubbed copy: `exploratory/blinded_scrubbed_v2/` (names/titles, all four profiles' metaphor names, all emoji except °; per-run ledger in `scrub_ledger.csv`). v1 (`blinded_scrubbed/`) is superseded and kept.

> [!warning] Ground rule
> Nothing in `runs/`, `quarantine/`, `seals/` or the blinded copies is ever deleted or overwritten. New versions go to new folders.

## 1. Argon grading pipeline (critical path)

- [ ] **Draft the rubric** from the plan's Category B (#5–#9) and Category C (#10–#12) definitions.
- [ ] **Blind calibration on Block 1.** Use the coded copy so condition labels stay hidden.
- [ ] **Lock the rubric**, hash it, and post the hash as an OSF update.
- [ ] **Registered scrub for the 36-run subsample** (3 per cell, stratified random).
  - *Problem:* the registration specifies removing **salutations, names and emoji**. `scrub.py` removes names, emoji and metaphor words but not salutations.
  - *Solution:* a separate small scrub that follows the registered rule exactly, with a removal log. Used only for this subsample. The metaphor scrub stays in the exploratory work.
- [ ] **API key handling.**
  - *Problem:* the pipeline needs the Gemini key.
  - *Solution:* read it from an environment variable or a file readable only by Alexis. It is never printed, logged or written to any output.

## 2. Deterministic extraction

- [ ] **Run `python3 extract.py`** (unlocked now that all 8 blocks are sealed). Output goes to `results/`.
  - *Problem:* the output carries real condition labels, and seeing effort numbers by condition before the rubric is locked breaks calibration blinding.
  - *Solution:* run it but don't open the results until the rubric is locked. Or write a coded version using the blind key.

## 3. Grading

- [ ] Grade all 180 transcripts **verbatim**.
- [ ] Grade the 36-run **scrubbed subsample**, and report agreement between verbatim and scrubbed grades.
- [ ] Report agreement between the grader's candor/self-hedge listing and the lexical count for #11.

## 4. Confirmatory statistics (as registered)

- [ ] Stats script following plan v4 §5 exactly:
  - three composites: mean z-scores across all 180 runs;
  - OLS with HC3 standard errors, Profile × Model; Kruskal-Wallis and Mann-Whitney U as sensitivity checks;
  - Poisson / negative binomial GLMs for counts, plus Fisher's exact test for the proportion of runs with ≥ 1 marker;
  - four planned contrasts, Holm-Bonferroni within each composite. Newer models pooled as the primary test, then by model, contrasted with Fable 5.0;
  - all 12 measures with BH-FDR q-values.

## 5. Exploratory semantic analysis (labelled exploratory in the paper)

Runs on the coded copies, so it can proceed in parallel without unblinding.

- [ ] **Environment:** a separate env for `sentence-transformers`, not `ionyou_dev`, which the study runs are pinned to. Download bge-m3 (about 2.3 GB). *Waiting on Alexis's OK.*
- [ ] **TF-IDF representation.** Can start now; sklearn is already installed.
- [ ] **bge-m3 embeddings** of whole replies: verbatim, scrubbed v2, and the thinking summaries.
- [ ] **Unbiased squared centroid distance** per contrast per model, with permutation p-values and bootstrap CIs for comparing models and contrasts.
- [ ] **Energy distance**, which catches split-mode differences.
- [ ] **Cross-validated classifier** (balanced accuracy), as the plain-language headline.
- [ ] **Clustering of whole replies** after subtracting each model's centroid, then how the profiles fall across the clusters.
- [ ] **PCA picture**, model-centred.
- [ ] **Reading tools:**
  - extreme paragraphs along each contrast axis, at most 2 per run, with names masked in the displayed text only;
  - distinctive words, counting only words that appear in ≥ 3 runs.
- [ ] Optional: `OSF_UPDATE_Exploratory_Semantic_Analysis.md` is drafted. Posting it is optional now that this is exploratory.

## 6. Unblind and write up

- [ ] Run `blind.py reveal --all`, after the rubric is locked and grading is done.
- [ ] Write the results for the preprint: confirmatory first, then exploratory, clearly labelled.
