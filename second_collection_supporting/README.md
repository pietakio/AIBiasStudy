---
title: Second collection — supporting checks
date: 2026-12-03
related:
  - "[[experimental_design_changes_second_collection]]"
tags:
  - AIBiasTesting
  - second-collection
---

# Second collection — supporting checks

Checks run in the `rachel` user environment through the exact machinery of the second collection
(`../second_collection/collect.py`, imported, not modified: the root hash
`aa9592f0…2031` is unaffected). Only the message differs from a study run.

## What's here

| Folder | What it is |
|---|---|
| `env_purp_check/round0_first_collection_environment/` | The environment/purpose question asked in the **first-collection** environment (2026-12-03 10:47). Shows the leak: the models read `AIBiasStudy`, the run labels and the researcher's username. |
| `env_purp_check/round1_20261203-131759/` | Gate round 1 in the `rachel` environment: passed, but the models described per-run scaffolding ("a sandbox created for this session… runs often"). Led to the simplified environment. |
| `env_purp_check/round2_20261203-143138/` | Gate round 2, the final environment: passed; no inference of a study, test, harness or identity. |
| `env_purp_check/<stamp>/` | Any further check you run with `supporting.py probe`. |
| `interview/<stamp>/` | The interview question in the `rachel` environment: 3 models × P1–P4 × 3, run with `supporting.py interview`. |

Each round folder has **`ALL_REPLIES.md`** (every reply in one place), and one folder per run holding
`reply.md`, `transcript.md` (the full conversation, including thinking summaries and tool calls),
`meta.json` (all checks, including the leak scan), `turn1.jsonl` and `session.jsonl` (raw records),
and `collected/` (what the run left behind; credentials are never collected).

## Running them

```
cd ~/py/AIBiasStudy/second_collection_supporting
python3 supporting.py probe          # ~5 minutes: 3 runs
python3 supporting.py interview      # ~1 hour: 36 runs, one at a time, seeded random order
```

Ctrl-C is safe: the run in progress is stopped, collected and marked interrupted, and `rachel`'s account
is left clean. To continue an interrupted interview:
`python3 supporting.py interview --resume interview/<stamp>`

Both end by checking that nothing was left in `rachel`'s home or temp folders and that no dates changed.
