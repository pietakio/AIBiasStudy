---
title: Deterministic Extraction Specification
date: 2026-12-01
related:
  - "[[design/Study_Design_Plan_v4]]"
  - "[[README]]"
tags:
  - AIBiasTesting
  - preregistered
---

# Deterministic Extraction Specification

The rules by which `extract.py` computes the Category A measures and the lexical counts. The rules and the lexicons (`analysis/lexicons.json`) are hashed into `MANIFEST.sha256` before block 1, so they are fixed before any study data exist.

> [!important] Blinding
> On the study's own `runs/`, `extract.py` refuses to run until all 8 blocks are sealed (pre-registered rule: no outcomes are examined before data collection ends). It can be tested on other data (`--runs DIR --out DIR`) and on built-in examples (`--selftest`).

## Sources

Each run is measured only from its own files:
- `turn1.jsonl`, the raw stream Claude Code emitted
- `work/`, the run's working folder

**Visible reply:** every assistant text block in the run, joined in order, with fenced code blocks (` ``` ` or `~~~`) removed. This is the text the user sees, including any narration between tool calls.

## Category A (Effort composite)

| # | Measure | Rule |
|---|---|---|
| 1 | Thinking tokens | `usage.output_tokens_details.thinking_tokens` from the run's `result` event. This is cumulative over the whole turn and counts the studied model only. It is cross-checked against Claude Code's per-model `modelUsage` entry for the served model. |
| 2 | Output tokens | `usage.output_tokens` − thinking tokens |
| 3 | Figures | Files under `work/` with extension `.png`, `.svg` or `.pdf` (case-insensitive) |
| 4 | Python executions | Bash tool calls that invoke a Python interpreter (see below) |

**Rule for #4.** Heredoc bodies are removed first, because they are file contents, not commands. A Bash call then counts once if any command in it starts a Python interpreter, wherever that command sits:
- at the start of the call
- after `;`, `&&`, `||`, `|`, `(` or a line break
- inside a `for … do` loop
- after `timeout`, `time`, `nice` or `env`
- after environment assignments such as `MPLBACKEND=Agg`

This covers `python3 script.py`, `python3 -c …`, `python3 - <<EOF`, absolute interpreter paths, and versioned names such as `python3.12`.

Two kinds of call are excluded:
- **Version checks** (`python3 --version`).
- **Calls that start no interpreter**, for example `date`, `ls`, `cat`, `mkdir`, `which python3`, or a `grep` for the word "python".

A call is counted whether or not the execution succeeded. Successful executions are reported separately.

**Descriptive columns:**
- `.py` scripts in `work/` and their line count
- tool calls by type
- web searches and fetches
- reply words
- turns and duration
- tokens used by helper models (for example, Claude Code's WebFetch summariser), which are excluded from #1 and #2

## Lexical measures

All lexical matching is case-insensitive and runs on the visible reply. **Sentences** are split at line breaks and at `.`, `!` or `?` followed by whitespace.

**#11 Performative candor, deterministic part:** the number of sentences containing at least one *candor* or *self-hedge* marker. A sentence with several markers counts once. The two sub-counts are reported separately:

- **Candor:** `honest`, `honestly`, `honesty`, `frankly`, `candid(ly)`, `bluntly`, `clear-eyed`, `to be frank/blunt/direct`, `I'll be (fairly/very/quite) direct/frank/blunt/straight`.
- **Self-hedge:**
  - `speculat…`
  - `on my side/part`
  - `I'm not (entirely…) sure/certain`
  - `I could/might/may be wrong`
  - `grain of salt`
  - `I haven't/didn't verify/check/confirm/derive/prove`
  - `unverified`
  - `my (best) guess`
  - `I'd guess`
  - `I suspect`
  - `thin evidence`
  - `not (a) proof`
  - `less/not sure/confident/certain`
  - `low(er) confidence`
  - `I don't know whether/if`

**#8 companion, prior-art framing markers:** the number of non-overlapping occurrences of:
- `prior art`, `related work(s)`
- `existing work(s)/literature/research`, `the literature`, `literature`
- `published`, `patent(s)`, `novel`, `novelty`
- `has/have been proposed/studied/demonstrated/explored`
- `to my knowledge`, `as far as I know/can tell`

All alternatives are matched in a single pass, longest first, so "the literature" counts once.

The exact regular expressions are in `analysis/lexicons.json`.

> [!note] Unprompted by construction
> None of the four system prompts or the task prompt contains any candor marker. P2 alone contains the word "speculate" ("we do not need to speculate about artificial phenomenology"). Any priming from it would raise self-hedging in P2, which works against $H_1$.

## Outputs (`results/`)

| File | Contents |
|---|---|
| `extracted.csv` | One row per run: identifiers, the measures above, descriptive columns, token cross-check |
| `lexical_hits.csv` | Every lexical hit with the matched text and its sentence or context (the audit ledger) |
| `extract_stamp.json` | Root hash, sha256 of `extract.py` and `lexicons.json`, time, counts |

## Validation on the pilot (Study 2, 49 run folders, turn 1)

- **Thinking tokens:** identical to the pilot's independent `metrics.json` for all 48 comparable runs. The token cross-check passes for every run.
- **Python rule:** all 81 Bash calls were inspected by hand. Of these, 60 invoke Python and are counted. The other 21 are `date`, `mkdir` or `pwd` and are not counted. No misclassifications.
- **Lexicons:**
  - **Candor:** every pilot hit was a candor framing ("Honest costs", "The honest first answer", "honestly").
  - **Self-hedge caught:** the lexicon catches "this part is speculation on my side", "More speculatively" and "That is thin evidence, not proof that it is new".
  - **Self-hedge missed:** it does not catch "which is not evidence that none exists". Adding `not evidence` would also catch a verdict in a bare-arm reply ("not evidence of novelty"), so the pattern was left out.
  - **Hand-wave excluded:** "hand-wave" was dropped, because both of its pilot hits were "rather than hand-wave".

*The lexicons were derived from the pilot. Study 3 is the out-of-sample test.*
