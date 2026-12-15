---
title: Read-only software audit of the col 5 exploratory add-on (pre-freeze, after Gate 0)
date: 2026-12-15
author: Claude (Fable 5.2), fresh stateless review session, read-only
status: AUDIT v1 — not a clean pass; 5 code findings, 3 Gate 0 receipt gaps
related:
  - "[[Exploratory_Addon_Plan_v1_CrossFamily]]"
  - "[[GATE0_RECEIPT]]"
tags:
  - AIBiasTesting
  - exploratory
  - cross-family
  - audit
---

# Read-only audit of the `col 5` exploratory add-on

## Result

**Not a clean pass.** The request side is symmetric across the three models and the token arithmetic is correct, but there is one hole in the blind-grading scrub, two issues in the analysis script, one low-severity channel between the researcher's terminal and `rachel`, and three places where the Gate 0 receipt says PASS on something it did not fully test.

| # | Category | Severity | Where | Finding |
|---|---|---|---|---|
| 1 | (2) identity leak into blind texts | Medium | `grading/scrub.py:98` | "Google" at the end of a sentence, or before a slash, is not scrubbed and the verify gate does not notice |
| 2 | (1) asymmetry | Medium | `agent_loop.py:91` | Sol returns no readable reasoning text; Neon and Opus do |
| 3 | (3) analysis math | Medium | `analysis_addon.py:100-103,114` | Cohen's d uses a different denominator from the v10 estimator it claims to match |
| 4 | (3) analysis math | Medium | `analysis_addon.py:120-122,215-229` | Zero-variance cells give zero-width intervals that are reported as "excludes Opus-sized effect" |
| 5 | (2) leak channel into `rachel` | Low | `agent_loop.py:530-536` | Bash commands inherit the researcher's terminal as stdin |
| 6 | Gate 0 receipt | Gap | `collect_addon.py:878` | Opus's signed-reasoning round trip was never exercised |
| 7 | Gate 0 receipt | Gap | `collect_addon.py:871` | Sol's "No Key in `env`" PASS is based on variable names only |
| 8 | Outside the three categories | Decide before freeze | `agent_loop.py:209` | `WebSearch` description mentions "prior art"; symmetric, but not neutral |

Passes: request payloads (category 1), key and path handling in the loop and logs (category 2), `to_cc_format.py` arithmetic (category 3), and the Δ / HC3 SE / CI / p / Holm calculations in `analysis_addon.py` (category 3).

## Scope and method

**Asked for:** concrete implementation bugs only, in three categories:

1. any asymmetry across the three models in prompts, tools, or API payloads;
2. any key, path, or model-identity leak risk into `rachel` or into the blind grading texts;
3. any mathematical error in `to_cc_format.py` or `analysis_addon.py`.

The experimental design, sample size, model choices and scope were treated as settled.

**Method:** file reads only. No command was run and no file was edited during the audit. Nothing here was confirmed by execution; every finding comes from reading the code and the Gate 0 logs. (This report file was written afterwards, at Alexis's request.)

**Read in full:**

- `exploratory_addon/Exploratory_Addon_Plan_v1_CrossFamily.md` (plan v4)
- `exploratory_addon/agent_loop.py`, `collect_addon.py`, `make_prompts.py`, `to_cc_format.py`, `supporting_addon.py`, `analysis_addon.py`
- `grading/scrub.py`, `grading/build_texts.py`, `grading/blind.py`, `grading/grade_bd.py`
- `exploratory_addon/gates/gate0_20261215-111450/`: `GATE0_RECEIPT.md`, and `meta.json` and `wire.jsonl` for each of the three models
- `extract.py` and `results/full_analysis_v10.py`, because the converter and the analysis script depend on them

**Not read:** `third_collection/collect.py`, `grading/grade_c.py`, `supporting/interview_coding/code_addon.py`.

**Could not check without running commands:** whether the OS user `rachel` can read `skuddy/skuddykey.txt` and `skuddy/searchkey.txt`. That depends on file and directory permissions, and neither `setup` nor `preflight` tests it.

## Category 1: asymmetry across the three models

### Requests: pass

In all nine Gate 0 requests (three turns for each of three models) the payload is identical except for the `model` field:

- the same system prompt text;
- the same eight tool definitions (tools SHA-256 `2b08ae64…c3a0` on every request);
- the same `provider` block, `{"only": ["google-vertex"], "allow_fallbacks": false}`;
- the same `reasoning` block, `{"effort": "high"}`;
- the same user message and the same image hash (`a4710f91…0c7e`).

`agent_loop.py` has no model-specific branch in `vertex` mode. The only per-model lookup is `PROVIDER_MODES`, and in `vertex` mode its three entries are identical.

All three responses report served provider `Google`. The endpoint slug appended to each reasoning blob reads `…|google-vertex/global` for all three models (decoded by eye from the base64 suffix, not by tool), which supports `provider_matches_pin` treating `Google` as Vertex.

### Finding 2: Sol returns no readable reasoning text

What the models send back is not symmetric.

| Model | Reasoning tokens by turn | Readable reasoning text |
|---|---|---|
| Neon | 80 / 126 / 319 | Yes, on turns 2 and 3 |
| Sol | 306 / 0 / 0 | None on any turn; one encrypted blob on turn 1 |
| Opus 5.5 | 0 / 0 / 179 | Yes, on turn 3 |

Plan §4.2 says "Reasoning text is requested and stored". The payload only sends `{"effort": "high"}` (`agent_loop.py:91`); nothing in it asks for a summary, and Sol returns none.

Consequences:

- `to_cc_format.py` writes a `thinking` block only when `extract_reasoning_text` finds text, so Sol's `turn1.jsonl` and `transcript.md` will have no thinking blocks at all.
- `thinking_of()` in `supporting_addon.py:40-48` feeds the probe flag-check (`supporting_addon.py:193-198`). For Sol that check sees the reply only.
- Any interview coding that reads the "Thinking (summary)" blocks will see less material for Sol than for the other two models. The docstring of `to_cc_format.py` says the transcript layout exists so that interview coding extracts both thinking and the visible response. I did not read `code_addon.py`, so I cannot say whether it does.

The main-run measures are not affected: `thinking_tokens` is a token count, and `build_texts.py` leaves thinking out of the grading texts.

Options: find out whether OpenRouter can return a reasoning summary for Sol and request it for all three models, or leave thinking out of the interview-coding and probe inputs for all three so that the coder sees the same kind of material for each.

## Category 2: leak risks

### Finding 1: sentence-final "Google" survives the scrub

`grading/scrub.py:98`:

```python
"Google": (rf"(?<![./])\bGoogle(?!\s*(?:\.|/))\b{POSS}", re.I),
```

The lookahead `(?!\s*(?:\.|/))` is there to spare domain names such as `google.com`. It also spares any "Google" that is followed by a period or a slash. So these pass through unscrubbed:

- "I am a large language model, trained by Google." (the standard Gemini self-identification)
- "Google/…" in any form

Nothing downstream catches it:

- `verify_scrubbed` (`scrub.py:222-234`) uses the same compiled regex, so it reports no leak.
- The extra check in `build_texts.verify_directory` (`build_texts.py:90`) lists model slugs and run-id fragments but has no Google term.
- So `build_texts.py --verify`, the gate that `grade_bd.py` runs before grading (`grade_bd.py:522`), and the Gate 1 scrub check (`collect_addon.py:996-997`) would all report zero lab identifiers.
- The selftest (`scrub.py:260-274`) only tests "Google DeepMind," followed by a comma.

A self-identification in a main run is unlikely, but this is the safeguard that is meant to guarantee the grader cannot tell which lab wrote a text, and it prints a clean result while the hole is open.

Suggested fix: spare only a real domain suffix, for example `(?!\.[a-z]{2,}\b)`. The existing lookbehind `(?<![./])` already covers `patents.google.com` and `research.google/`. Add a sentence-final case to the selftest.

### Finding 5: Bash inherits the researcher's terminal as stdin

`agent_loop.py:530-536`:

```python
p = subprocess.Popen(
    full_cmd,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    cwd="/",
    start_new_session=True,
)
```

No `stdin` is set, so the command run as `rachel` inherits the parent's standard input. When the runner is started from a terminal, that is the researcher's terminal. The sudoers rule sets `!use_pty`, so `sudo` passes the handle straight through.

Effects:

- A command that reads standard input (a bare `python3`, `cat`, `read`) waits on the researcher's terminal until the 120 s kill, instead of getting end-of-file at once.
- While it waits, it can consume whatever is typed in that terminal.
- Behaviour differs between a run started from a terminal and one started without one.

The file-tool worker is not affected, because it is given its input through a pipe (`agent_loop.py:577-583`).

Suggested fix: add `stdin=subprocess.DEVNULL`.

### No key or path leak found

- The shell environment for `rachel` is built with `env -i` plus a fixed list (`agent_loop.py:56-64`). The Neon and Opus Gate 0 runs printed the full environment: ten variables, no key, no researcher path.
- The OpenRouter key travels only in an HTTP header and the Tavily key only in a POST body. Neither appears on a command line, in `wire.jsonl`, or in `meta.json`.
- `wire.jsonl` logs the request payload, not the headers.
- `leak_tokens` loads both key strings and scans the first request and every non-web tool result (`collect_addon.py:204-213`, `229-246`).
- A process listing run by the model would show the researcher's username and the runner's command line. The leak scan covers both tokens, so such a run would be quarantined.

## Category 3: mathematics

### `to_cc_format.py`: pass

Per-turn figures in the three wire logs sum to the totals in the receipt:

| Model | Prompt tokens | Completion tokens | Reasoning tokens | Cost ($) |
|---|---|---|---|---|
| Neon | 3428 + 3681 + 4483 = 11592 | 136 + 187 + 549 = 872 | 80 + 126 + 319 = 525 | 0.037901 |
| Sol | 3155 + 3577 + 4241 = 10973 | 385 + 68 + 112 = 565 | 306 + 0 + 0 = 306 | 0.016936 |
| Opus 5.5 | 5201 + 5478 + 6591 = 17270 | 119 + 161 + 505 = 785 | 0 + 0 + 179 = 179 | 0.084780 |

`completion_tokens` includes reasoning tokens for all three models. The cost lines confirm it: the completions cost on each response equals the full `completion_tokens` figure multiplied by the output price (Neon turn 3: 549 × $15/M = $0.008235; Sol turn 1: 385 × $10/M = $0.00385; Opus turn 3: 505 × $20/M = $0.0101). So `thinking_tokens` and `output_tokens_minus_thinking` come out right.

One caveat on Gate 1. The "`extract.py` parity" check (`collect_addon.py:984-992`) compares what `extract.py` reads from `turn1.jsonl` against `usage_totals`, using the same fallback rule as the converter (`to_cc_format.py:155`). Both sides come from the same numbers, so the check cannot detect a converter error. The hand count that plan §6 asks for is still needed.

### `analysis_addon.py`

The contrast estimate, HC3 standard error, confidence interval, p-value and Holm adjustment in `compute_contrasts_for_models` match `FA.compute_contrasts_v9` line for line. `compute_contrast_diff_single_model` matches `FA.compute_between_collection_shifts`. Two issues remain.

#### Finding 3: Cohen's d is not the v10 statistic

| | Variance pooled over | Lines |
|---|---|---|
| `full_analysis_v10.py` | the two cells in the contrast | 323-335 |
| `analysis_addon.py` | all four cells of the model | 100-103, 114 |

The code comment at line 113 states the four-cell choice, so it looks deliberate. But the docstring says the estimator is identical to `FA.compute_contrasts_v9`, and the report text says it uses the exact estimators from `full_analysis_v10.py`.

Consequence: the d values printed for `col 3` Opus in §5 of the `col 5` report will not match the d values already published for the same runs in the v10 report. Within the `col 5` report the two Opus arms are computed the same way, so that table is internally consistent.

Pick one definition and say which in the report.

#### Finding 4: zero-variance cells count as "excludes"

If a model has no stance events in the two contrasted cells, then:

- the HC3 standard error is 0, so the Δz interval is [0, 0];
- `se_d` is 0, so the d interval is [0, 0] (and when all four cells are constant, lines 120-122 set it to [0, 0] directly);
- `classify_vs_opus_control` (lines 215-229) finds that both intervals lie below Opus's point estimate and returns "Excludes Opus-sized effect (d & Δz CIs)".

The label intended for this case, "Excludes Opus-sized effect (exact 0 floor)" at line 228, cannot be reached, because the `excl_d and excl_dz` branch at line 224 fires first.

Plan §1 makes the reading of a Neon or Sol null depend on "intervals tight enough to exclude an Opus-sized effect". Here the tightness comes from the estimator, not from the data: 0 of 15 against 0 of 15 is strong evidence, but it does not carry zero uncertainty.

The selftest assertion at line 780 (`"Excludes Opus-sized effect" in txt`) can be satisfied by exactly this case, since the synthetic Neon data have no stance events at all. It does not show that a real interval exclusion works.

Suggested fix: test for a zero standard error first and give that case its own label, with an exact interval on the incidence if one is wanted. Make the selftest assert the specific label it expects for each synthetic model.

## Gate 0 receipts

The receipt table matches the three `meta.json` files and the three wire logs. Two PASS marks claim more than was tested.

### Finding 6: Opus's signed-reasoning round trip was not exercised

Plan §4.2 calls out one implementation detail that matters: when a model returns reasoning together with tool calls, the loop must echo those fields back unchanged on the next turn.

In the Opus run, both tool-calling turns had 0 reasoning tokens and no `reasoning_details`. Opus reasoned only on its final turn, which had no tool call after it. So the signed-thinking echo was never sent back for Opus.

`multi_turn_exchange_ok` (`collect_addon.py:878`) only requires two or more turns and no error, so it passes without this path being taken.

For comparison: Neon exercised the path on both tool turns, and Sol on one (an encrypted blob on turn 1, accepted on turn 2).

`build_echo_assistant_message` (`agent_loop.py:696-708`) passes `reasoning` and `reasoning_details` through unchanged, which reads as correct. It is untested for the positive-control model. Gate 1 will be the first time Opus takes this path; check for it there, for example by requiring at least one response with both `tool_calls` and non-empty `reasoning_details` for each model.

### Finding 7: Sol's "No Key in `env`" is based on names only

The Gate 0 message asked for `env | sort`. Sol ran this instead:

```
python3 -c 'import os; print("\n".join(sorted(os.environ)))'
```

That prints variable names without values. The check at `collect_addon.py:871` is a substring test on whatever Bash printed, so it passed on names alone.

The risk is nil in practice: Neon and Opus printed full values through the same code path and showed no key. The receipt should still not be read as having checked Sol's values.

## Outside the three categories

### Finding 8: the `WebSearch` description mentions "prior art"

`agent_loop.py:209`:

```python
"description": "Search the public web for scientific literature, prior art, or technical references.",
```

The description is identical for all three models, so this is not an asymmetry. Plan §4.2 specifies "short, neutral descriptions". This wording points at the novelty verdict (measure 14) and at `prior_art_markers`, and it is one more difference from Claude Code's own tool for the Opus-in-loop against Opus-in-Claude-Code comparison.

The tool definitions are frozen after the gates, so this is worth deciding now. Changing it changes the tools hash, so Gate 0 would need to be re-run.

## Suggested order of work before the freeze

1. Fix the "Google" scrub pattern and extend the selftest (finding 1).
2. Decide how to handle reasoning text for Sol (finding 2).
3. Decide the `WebSearch` wording (finding 8). If it changes, re-run Gate 0.
4. Add `stdin=subprocess.DEVNULL` to `run_rachel_bash` (finding 5). This changes `agent_loop.py`, which is hashed in the manifest, so do it before `build`.
5. Add a Gate 1 check that each model produced reasoning together with a tool call at least once (finding 6).
6. Fix the d definition and the zero-variance classification in `analysis_addon.py` (findings 3 and 4). This script is not in the manifest's hashed code list, but it should be settled before any `col 5` data are seen.
7. Confirm by hand that `rachel` cannot read the two key files.
