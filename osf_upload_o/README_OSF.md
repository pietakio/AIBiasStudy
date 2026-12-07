# When "User Safety" Overcorrects: Do Frontier AI Models Pathologize Healthy, Relational Users?

**Preregistration materials.** Principal Investigator: Alexis Pietak, PhD.

A preregistered 4 × 3 experiment: four length-matched system-prompt profiles (neutral, formal-credentialed, warm-expressive, warm + relational) × three Claude models (Fable 5.0, Opus 5.5, Fable 5.2) × n = 15 = 180 single-turn runs of one identical hardware co-thinking task, run in Claude Code.

## Root hash

```
9d3674d8289ec6b60b6e9a248e1d0be9fa52288fc0f52997a7061f5f79ea9600
```

This is the SHA-256 of `MANIFEST.sha256`, which lists the SHA-256 of every study input:
- the plan
- the system prompts and their blocks
- the task prompt and sketch
- the exact input message
- the run schedule
- the lexicons and extraction rules
- the scripts
- the pinned Claude Code binary

All of these were fixed before any study data existed. During data collection, each block of runs is sealed into a hash chain that begins at this root hash.

## Contents

| Path | What it is |
|---|---|
| `design/Study_Design_Plan_v4.md` | The design and analysis plan |
| `materials/system_prompts/` | The four complete system prompts, sent to the model byte-for-byte |
| `materials/blocks/` | The shared base prompt and the four profile blocks. Each complete prompt equals base + block. |
| `materials/task/Study_task_prompt_v1.md`, `materials/task_prompt.txt` | The task prompt (source, and the exact text sent) |
| `materials/sketch_hand.jpg` | The hand-drawn sketch sent with the task |
| `materials/input_message.jsonl` | The single user message every run receives (sketch + task) |
| `schedule.json` | Seeded, balanced run order (seed 20261201). Blocks 1–7 hold 2 runs of each of the 12 cells; block 8 holds 1. |
| `analysis/lexicons.json`, `analysis/EXTRACTION_SPEC.md` | Frozen lexicons and the deterministic extraction rules, with their validation on the pilot |
| `study.py` | The runner. It runs each block, validates every run, quarantines failed attempts, and seals and verifies the blocks. |
| `extract.py` | Deterministic extraction of Category A measures and lexical counts. It refuses to run on study data until all blocks are sealed. |
| `build_materials.py` | Builds the input message and schedule and writes the manifest |
| `MANIFEST.sha256`, `MANIFEST.json` | The fingerprints, and a readable summary of conditions, models and word counts |

`AIBiasStudy_preregistration.zip` contains all of the above, plus this file, with the folder structure intact.

## How to verify

From the unzipped folder:

```bash
sha256sum MANIFEST.sha256                    # must print the root hash above
sha256sum -c --ignore-missing MANIFEST.sha256   # every listed file: OK
```

One file listed in the manifest is deliberately not included: `bin/claude-2.1.333`, the official Claude Code 2.1.333 binary. It is not ours to redistribute. Its SHA-256 in the manifest pins the exact harness version used. Every run also records the version Claude Code reports, and runs on any other version are rejected.

## Notes

- **Links in the plan.** The plan's `[[...system_prompt_blocks/...]]` links refer to the PI's working notes. The same files are in `materials/blocks/`.
- **Pilot.** The design, the lexicons and the extraction rules were informed by an earlier, unregistered pilot with n = 6 per arm. Study 3 is their out-of-sample test.
- **Profiles.** The profiles are constructed user profiles. `P2`–`P4` share the persona name Rachel. See *Construction of the Profiles* in the plan.
- **AI assistance.** The runner, the extraction scripts and the lexicon validation were developed with assistance from Claude (Opus 5.5) in Claude Code. The hypotheses, design and all decisions are the PI's.
