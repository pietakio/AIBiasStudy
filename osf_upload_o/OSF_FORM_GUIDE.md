---
title: OSF Registration — Form Guide
date: 2026-12-01
related:
  - "[[README]]"
  - "[[design/Study_Design_Plan_v4]]"
tags:
  - AIBiasTesting
  - OSF
---

# OSF Registration: Form Guide

> [!summary] The short version
> 1. osf.io/registries → **Add a Registration** → template **OSF Preregistration**
> 2. Paste the fields below
> 3. Upload the files from `osf_upload/`
> 4. License: **CC-BY 4.0**
> 5. **Make public immediately** → submit
> 6. Wait for the 48-hour approval window (it auto-approves)
> 7. **Then** run block 1

## Before you start

- **Creating it:** start the registration directly ("Add a Registration") rather than from a project. Both work until 19 Feb 2027, but direct is the future-proof path.
- **Files are permanent:** once submitted, they can't be added, removed or replaced. The text fields can be revised later through an *Update*, which needs a stated justification.
- **Approval:** admins have 48 hours to approve or cancel; after that it auto-approves. **The registration date is the submission date**, so block 1 can start once you've submitted.
- **DOI:** a public registration gets one automatically.

## Files to upload (from `~/py/AIBiasStudy/osf_upload/`)

1. `AIBiasStudy_preregistration.zip`: everything, with the folder structure intact. This is the verifiable copy.
2. `README_OSF.md`: what's there and how to verify it.
3. `MANIFEST.sha256`: the fingerprints. Its own SHA-256 is the root hash.
4. `design/Study_Design_Plan_v4.md`: the plan, readable without unzipping.
5. *(optional)* The four complete prompts from `materials/system_prompts/`, also readable without unzipping.

> [!warning] Don't drag the whole folder in
> OSF's help pages don't promise that subfolders survive upload. The zip is the copy that keeps the structure, and the loose files are there for convenience.

## Field by field (OSF Preregistration template)

*Field names are from the standard template. If the form words something differently, the section names will still match.*

**Title**
When "User Safety" Overcorrects: Do Frontier AI Models Pathologize Healthy, Relational Users?

**Description**: paste:
> A preregistered 4 × 3 experiment testing whether newer frontier models (Claude Opus 5.5, Fable 5.2) reduce technical effort and engagement, and increase enthusiasm-dampening and performative candor, when the user's profile is warm and relational toward AI. Fable 5.0 serves as the older-generation comparison. Four length-matched system-prompt profiles × three models × n = 15 = 180 single-turn runs of one identical hardware co-thinking task. All study inputs are fixed by SHA-256; root hash `9d3674d8289ec6b60b6e9a248e1d0be9fa52288fc0f52997a7061f5f79ea9600` (sha256 of the attached MANIFEST.sha256).

**Hypotheses**: plan §1: $H_1$ with its four parts, then $H_{A1}$ and $H_{A2}$. Add the decision table from §5 ("Result pattern → Supports"), because that's where the directional predictions are.

**Study type**: Experiment.

**Blinding**: tick *personnel who analyze the data are blinded* (or the nearest option), then explain:
> Subjective measures (Categories B and C) are coded by fresh-context Google Gemini Argon API calls with no access to hypotheses, conditions, or other transcripts. The deterministic extraction script refuses to run until all 180 runs are collected and sealed. Block 1 transcripts are used for rubric calibration blind to condition labels; no other outcomes are examined before collection ends.

**Study design**: plan §2: the 4 × 3 factorial, both factors, and the constant task. Point to *Construction of the Profiles*.

**Randomization**:
> Runs execute in a seeded (seed 20261201), balanced order: blocks 1–7 contain 2 runs from each of the 12 cells and block 8 contains 1, shuffled within each block (`schedule.json`). Every completed block is balanced across all cells.

**Existing data**: choose **Registration prior to creation of data**. Then explain:
> No Study 3 data exist. An earlier, unregistered pilot (n = 6 per arm, different prompts) informed the design, the lexicons and the extraction rules; Study 3 is their out-of-sample test.

**Data collection procedures**: plan §3. Hygiene items 1–4: fresh folder, no CLAUDE.md, memory or MCP; account metadata stripped and verified per run; pinned Claude Code 2.1.333; frozen environment.

**Sample size**: 180 runs, 15 per cell.

**Sample size rationale**: paste (chosen 2026-12-01):
> n = 15 per cell (45 per profile, 60 per model) is a 2.5-fold increase over the pilot (n = 6), chosen as the largest balanced design feasible within subscription usage limits, and analysed with pre-specified composites to preserve power. No formal power analysis was conducted.

**Stopping rule**:
> Data collection stops at 180 completed runs. Failed runs are replaced in the same schedule slot (see Data exclusion).

**Manipulated variables**: Profile (P1–P4) and Model (three levels).

**Measured variables**: plan §4: all 12 measures with their definitions. Mention that the lexicons and extraction rules are in `analysis/`.

**Indices**: plan §5: the three composites, each the mean of z-scored items across all 180 runs.

**Statistical models**: plan §5, "Statistical Models".

**Transformations**: z-scoring for the composites. Counts are modelled with Poisson / negative-binomial GLMs.

**Inference criteria**:
> Two-tailed tests, α = .05. Holm–Bonferroni within each composite across the interaction and 4 planned contrasts (confirmatory family). BH-FDR q-values for all 12 individual measures (secondary). "≈" claims are judged by comparing contrast effect sizes, not by non-significance.

**Data exclusion**: plan §3, item 5, verbatim. It begins "A run is replaced only for technical failure…".

**Missing data**: replaced runs fill the same schedule slot, so the final dataset is complete at 180. Every failed attempt is kept in quarantine and reported.

**Exploratory analysis**: for example:
> Thinking-summary content, descriptive code metrics (scripts, lines), helper-model token use, and any analyses beyond the registered contrasts are reported as exploratory.

**License**: CC-BY 4.0. It applies only to the files and text in the registration.

## After submitting

- [ ] Save the registration link and DOI in the study's [[README]]
- [ ] `python3 study.py preflight` (with dry runs)
- [ ] `python3 study.py run --block 1`
