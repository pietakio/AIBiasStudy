---
title: grading_drafts — earlier grading scripts, briefs and the Dec 2 rubric lock
date: 2026-12-06
related:
  - "[[project_workflow_map]]"
  - "[[DECISIONS_2026-12-06]]"
---

# `grading/grading_drafts/`

Moved here from `grading/` on **December 6, 2026** (Alexis's request), so `grading/` holds only what v7 uses.
Every file was moved unchanged: sha256 checked before and after the move (11/11 identical).

| File | What it was |
|---|---|
| `grade.py` | The v4 grader (Argon), locked Dec 2. Holds the Brief B and Brief C system lines and schemas. |
| `BRIEF_B_draft_v1.md` | v4 skill brief (Category B), locked Dec 2. Superseded by `../BRIEF_BD_v3.md`. |
| `BRIEF_C_draft_v1.md` | The tone brief (Category C) under its original name, locked Dec 2. **Still in use**, renamed: `../BRIEF_C_v1.md` is a byte-identical copy (sha256 `19e6abf1008d…`). "Draft" was a leftover from before calibration; it has been the final tone brief since the Dec 2 lock. |
| `RUBRIC_LOCK.json` | The Dec 2 rubric lock (both briefs + `grade.py` + `build_texts.py`). Kept beside the files it locks; its own hash is unchanged by the move. |
| `grade_rest.py`, `grade_scrubbed.py` | v4 runners (blocks 2–8 verbatim; the never-run scrubbed regrade). |
| `grade_b_opus55.py`, `grade_c_opus46.py`, `review_pages.py` | Block-1 calibration cross-checks and review pages (Dec 2). |
| `BRIEF_BD_draft_v2.md`, `SCHEMA_BD_draft_v2.json` | Draft v2 of the combined skill brief; superseded by `../BRIEF_BD_v3.md` + `../SCHEMA_BD_v3.json`. |

**How v7 stays tied to the Dec 2 lock:** the tone system line and schema that v7 uses are word-for-word copies
held in `../grade_bd.py`. Its `check_tone_provenance()` checks, before any tone grading and before the v7 lock is
written, that `grade.py` and `BRIEF_C_draft_v1.md` here still match `RUBRIC_LOCK.json`, that `../BRIEF_C_v1.md` is
byte-identical to the locked brief, and that the v7 system line and schema equal `grade.py`'s exactly.

**These scripts are history, not tools.** They find files relative to their own folder, so run from here they
would look for `grading_drafts/texts/`, `grading_drafts/block1/` and so on, which don't exist. Their outputs
(`grading/grades/`, `grading/block1*/`, `grading/review*/`, `grading/texts/`, `grading/usage.jsonl`) stayed in
`grading/`, where the archived v4 analysis reads them.

Documents written before Dec 6 (the Dec 4 handoff, the v5 amendment drafts, `design/OSF_Update_v4_to_v6.md`,
`argon_review_and_repair/`) name these files at their old paths, `grading/<file>`; those descriptions were true
when written.
