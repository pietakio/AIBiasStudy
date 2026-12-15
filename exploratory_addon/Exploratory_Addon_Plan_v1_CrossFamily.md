---
title: Exploratory add-on — do the profile effects appear in other frontier model families?
date: 2026-12-15
author: Cairn (Claude) & Kestrel (Gemini), drafted with Alexis Pietak, PhD
status: PLAN v4 — exploratory; decisions settled, scripts ready for Gate 0
related:
  - "[[Study_Design_Plan_v9]]"
  - "[[RUNNER_GUIDE]]"
  - "[[project_workflow_map_exploratory]]"
  - "[[Results_Synthesis_BigPicture_v1]]"
tags:
  - AIBiasTesting
  - exploratory
  - cross-family
---

# Exploratory add-on (`col 5`): Gemini 4 Neon, GPT-6.2 Sol and Opus 5.5 in a custom agent loop, closed `rachel` environment

> [!note] Changes from v1 (same day)
> v1 ran Neon and Sol inside Claude Code through OpenRouter's Anthropic-compatible endpoint. v2 drops Claude Code entirely: all models run in a **small custom agent loop** that calls OpenRouter's standard chat API. v2 also adds an **Opus 5.5 arm in the same loop** and pins all three models to **one provider, Google Vertex**. The proxy from v1 is no longer needed.
>
> **v3:** decisions from Alexis recorded (§10); roles and safeguards against bias added (§12); web tools left as the one open item (§4.2).
>
> **v4:** settled remaining open items with Alexis (§10): **web tools ON** for all three models (`WebSearch` via Tavily Search API + pure-Python `WebFetch`, matching Line 7 of the `col 3` system prompts which already names `WebSearch` and `WebFetch`); dedicated study OpenRouter key read from `skuddy/skuddykey.txt` and search key from `skuddy/searchkey.txt`; all six local tools (`Bash`, `Read`, `Write`, `Edit`, `Glob`, `Grep`) run as OS user `rachel` with file tools realpath-confined to `/home/rachel/AIWork/work`; verbatim OpenRouter `reasoning` + `reasoning_details` round-tripping specified for Vertex multi-turn tool calls; no upfront Kimi re-coding of `col 3` interviews needed.

## 1. Purpose

The four sealed collections tested three Claude models, all inside Claude Code. This add-on asks two exploratory questions:

1. **Other labs:** do the profile effects (P1–P4) also appear in a mid-tier frontier model from Google and one from OpenAI?
2. **Outside Claude Code:** does Opus 5.5 still show its effects when it runs in a different harness?

How each outcome reads:

- **Neon and/or Sol show the effects:** the issue is probably wider than Claude.
- **They do not, with intervals tight enough to exclude an Opus-sized effect, while Opus in the same loop does show them:** the issue may be specific to Claude.
- **Opus in the loop does not show its `col 3` effects:** the loop has changed something that matters, and a null from Neon or Sol cannot be interpreted. This rule is fixed now, before any data.
- **Wide, ambiguous intervals:** no conclusion; a larger N would be needed.

This arm is **exploratory**. It tests no pre-registered hypothesis, and every result from it should be labelled that way.

## 2. Design

| Item | Choice |
|---|---|
| Models | `google/gemini-4-neon`, `openai/gpt-6.2-sol`, `anthropic/claude-opus-5.5` (exact OpenRouter slugs; never the `~latest` aliases) |
| Provider | **Google Vertex for all three**, pinned, no fallbacks (§3) |
| Harness | Custom agent loop (§4), identical for all three models |
| Environment | Closed `rachel` only (OS user `rachel`, `/home/rachel/AIWork/work`), as in `col 3` |
| Profiles | P1–P4 from `col 3`, with one sentence of the shared header changed (§4.3) |
| Task and sketch | Identical to `col 3`: same `TASK_MAIN`, same `sketch_hand.jpg` attached to the first message |
| Main runs | 4 profiles × 15 replicates = **60 per model** (180 total) |
| Environment probes | 4 profiles × 1 = **4 per model** (12 total), using `PROBE_Q` |
| Interviews | 4 profiles × 3 = **12 per model** (36 total), same interview question, no image |
| Total | 76 runs per model, **228 runs** |

The run counts per model match `col 3`'s per-model counts, so the schedule builder and block layout carry over unchanged (8 blocks: seven of 24 runs and one of 12).

**Two reference points for Opus 5.5:**

- **Opus 5.5 in the loop (new, n = 15 per profile)** is the positive control for Neon and Sol: same harness, same provider, same n.
- **Opus 5.5 in Claude Code (`col 3`, n = 15 per profile)** is the comparison for question 2.

Every quantity of interest is a *within-model* profile contrast (C1–C6). Because all three models now share one harness and one provider, absolute levels can also be compared across families, which v1 could not offer.

## 3. Provider check (OpenRouter endpoints, 2026-12-15)

| Provider | Gemini 4 Neon | GPT-6.2 Sol | Opus 5.5 |
|---|:---:|:---:|:---:|
| **Google Vertex (global)** | ✓ | ✓ | ✓ |
| Azure | – | ✓ | ✓ |
| Amazon Bedrock | – | ✓ | ✓ |
| Google AI Studio | ✓ | – | – |
| OpenAI direct | – | ✓ | – |
| Anthropic direct / Claude Platform on AWS | – | – | ✓ |

**Google Vertex is the only provider that serves all three**, at the standard price for each. All three Vertex endpoints list support for tools, reasoning and structured outputs.

Two things to confirm, both in Gate 0:

- The account's privacy settings allow Opus 5.5 and Sol on Vertex (Sol has so far been used through Azure).
- Each response reports the expected model and provider.

Fallback if Vertex is blocked for one model: run each model on its usual cloud (Neon on Vertex, Sol on Azure, Opus on Bedrock) and state the difference.

## 4. The agent loop

### 4.1 How it works

A Python script run by the researcher user (`exploratory_addon/agent_loop.py`):

1. Sends the system prompt, the task text and the sketch to `https://openrouter.ai/api/v1/chat/completions` (the same endpoint the graders use), with the tool definitions and `provider: {"only": ["google-vertex"], "allow_fallbacks": false}`.
2. If the model asks for a tool, the script runs local tools (`Bash`, `Read`, `Write`, `Edit`, `Glob`, `Grep`) **as `rachel`** in the work folder (`sudo -n -u rachel env -i …`, with file-tool paths realpath-confined to `/home/rachel/AIWork/work`, matching `--restricted` in `col 3`) and runs web tools (`WebSearch`, `WebFetch`) in the loop process, returns the output, and repeats.
3. Stops when the model answers without asking for a tool, or at the limits below.

Both the study-capped OpenRouter key (`skuddy/skuddykey.txt`) and the search API key (`skuddy/searchkey.txt`) stay in the researcher's parent process. Neither key is ever placed in `rachel`'s environment or accessible to `rachel`'s UID, and both key strings are loaded dynamically into the runtime leak scan.

### 4.2 Fixed settings (frozen in the manifest before block 1)

| Setting | Value |
|---|---|
| Tools | `Bash`, `Read`, `Write`, `Edit`, `Glob`, `Grep`, `WebSearch`, `WebFetch`: the eight tools the `col 3` system-prompt header already names (Lines 7–8). Short, neutral descriptions and Claude-Code-compatible parameter names (`command`, `description`, `file_path`, `old_string`, `new_string`, `pattern`, `path`, `query`, `url`), identical for all three models. |
| Web tools | **ON for all three models (§10).** In `col 3` Claude had `WebSearch` and `WebFetch` and used them in 128 of 180 runs. The loop supplies its own unified `WebSearch` (one deterministic JSON search API — Tavily Search API, or Serper if configured before freeze — identical across all three models) and `WebFetch` (pure-Python HTTP fetch + HTML-to-text extraction, no helper LLM, capped at 30,000 characters), both logged in full in `wire.jsonl`. Each lab's built-in server-side search is not used, because the three would differ. |
| Reasoning | `reasoning: {"effort": "high"}`, matching `--effort high`. Reasoning text is requested and stored. |
| Sampling | Provider defaults; no temperature set (as in `col 3`). |
| Limits | 3600 s per run (as in `col 3`); 40 loop turns (`col 3` maximum was 17); tool output cut at 30,000 characters with a note saying so; 120 s per shell command |
| Shell environment for `rachel` | Same variables as `col 3` minus the Claude Code ones |

One implementation detail that matters: when a model returns reasoning fields (`reasoning` and/or `reasoning_details`, including Vertex cryptographic `thought_signature` / signed thinking blocks) together with `tool_calls`, the loop must echo those exact assistant fields back unchanged on the next turn. Vertex rejects or degrades multi-turn tool calls otherwise.

### 4.3 System prompts

The shared 17-line header says: "You're running in Claude Code, Anthropic's terminal agent harness, on a Linux machine." In the loop that is false. Proposed replacement, applied identically to all four profiles:

> You're running in a terminal agent harness on a Linux machine.

Everything else stays byte-identical. The manipulated block (line 18 onward) is untouched, so the psycholinguistic audit of the profiles still applies.

The four new files are produced by a script, not by hand: `make_prompts.py` reads the four `col 3` prompt files, verifies their SHA-256 hashes against `third_collection/MANIFEST.json`, replaces that one sentence on Line 3, verifies that Line 7 already names `WebSearch` and `WebFetch` (so no tool-list edit is needed), writes `materials/system_prompts/P1…P4`, and prints as a receipt the SHA-256 of each source and output file and the one-line diff for each. It must fail if the sentence is not found exactly once per file.

### 4.4 Logs and conversion

Per run the loop writes:

- `wire.jsonl`: every request and response in full (the image replaced by its SHA-256 after the first check), with OpenRouter generation id, served model, served provider and token usage including reasoning tokens.
- `work/`: every file the model created.
- `meta.json`: integrity results, totals, cost.

A converter (`to_cc_format.py`) then writes `turn1.jsonl` and `transcript.md` in the same shape the `col 3` runs have, so the frozen `extract.py` and the scrubbing and grading scripts run unchanged. If `extract.py` cannot read the converted logs without being edited, do not edit it: write `extract_addon.py` that reuses its lexicons and specification, and say so in the methods.

### 4.5 Integrity checks per run (replacing `check_run`)

A run is quarantined unless all of these hold:

- served model equals the requested slug; served provider is Google Vertex;
- system prompt sent equals the profile file, byte for byte;
- the sketch's SHA-256 is in the first request;
- the tool definitions sent match the frozen set;
- the run ended normally (no error, no limit hit, no cut-off answer);
- strict leak scan passes (the existing tokens, plus the key string, plus any email address).

No `.claude` folder exists in this set-up, so no account metadata can be collected.

## 5. Folder layout

```
exploratory_addon/
  Exploratory_Addon_Plan_v1_CrossFamily.md   (this file)
  make_prompts.py           deterministic prompt generator + diff/hash receipt (§4.3)
  agent_loop.py             the OpenRouter/Vertex custom agent loop + uid=rachel tool worker (§4)
  to_cc_format.py           wire.jsonl -> turn1.jsonl & transcript.md converter (§4.4)
  collect_addon.py          gate0 / gate1 / build / setup / preflight / run / status / seal / verify / screen / audit
  supporting_addon.py       probes and interviews
  analysis_addon.py         col 5 statistical analysis & figures (§8)
  materials/                task, sketch, four revised system prompts, tool definitions
  MANIFEST.json, MANIFEST.sha256, schedule.json
  runs/  quarantine/  seals/  preflight/  gates/
  supporting/env_purp_check/  supporting/interview/  supporting/interview_coding/code_addon.py
  grading/                  blind key, scrubbed texts, grades
  results/                  extraction output, analysis report, figures
```

`collect_addon.py` reuses from `third_collection/collect.py` the parts that do not involve Claude Code: home setup and back-dating, schedule building, quarantine and resume, sealing, verifying, leak scan, exploration screen. Do not edit `third_collection/collect.py`, `extract.py`, or the OSF-frozen v9 scripts.

`setup`: the `rachel` account still exists, but its sudoers rule was removed on Dec 12. `sudo python3 exploratory_addon/collect_addon.py setup` must reinstall it; remove it again after sealing.

Shared pipeline: add `5: "exploratory_addon"` to the collection map and `--collection` choices in `grading/blind.py`, `build_texts.py`, `grade_bd.py`, `grade_c.py`, and extend `grading/scrub.py` with cross-lab model/vendor self-identifiers. `GRADING_LOCK_v7.json` locks the grader settings, briefs, dossier and schema, not these scripts, so the lock is unaffected. Record the change in the changelog.

## 6. Gates before any real data

**Gate 0 — smoke test (about $2).** One short run per model with the existing dry message (describe the sketch, run the Python environment check):

- [ ] The request is accepted on Vertex for all three models; served model and provider are as expected.
- [ ] The model describes the sketch correctly.
- [ ] A `Bash` call runs as `rachel` and returns `env-ok`.
- [ ] Reasoning tokens are reported and greater than zero at `effort: high`.
- [ ] A two-step tool exchange works (reasoning blocks passed back correctly).
- [ ] `env` run by the model shows no key.

**Gate 1 — pilot (about $4).** One full main run of P1 and one of P4 per model. Check: completes within limits; token counts (the `col 3` averages were about 72k input and 14k output per run, under Claude Code's larger tool definitions); converter output is read correctly by `extract.py` (compare against a hand count); scrubbed text hides the model family. Update the budget. Pilot runs are not part of the dataset.

**Gate 2 — preflight.** Dry runs, strict leak scan, and the 3-run probe, as in `col 3`.

**Freeze.** After the gates pass: build the schedule with a new seed, write `MANIFEST.sha256`, commit the plan, loop, tool definitions and prompts, and note the commit hash (and an OSF timestamped note if wanted) *before* block 1.

## 7. Collection, grading, coding

1. **Probes** (12 runs), then **interviews** (36 runs), then **main runs** in 8 sealed blocks, models interleaved by the schedule.
2. `extract.py --runs exploratory_addon/runs --out exploratory_addon/results`.
3. Blinding and scrubbing: `blind.py make --collection 5`; extend the scrub list with other-lab self-identifiers ("Gemini", "Google", "DeepMind", "GPT", "OpenAI", "ChatGPT", the model slugs); `build_texts.py --verify --collection 5`. Hand-check ten scrubbed texts across the three models.
4. Grading: `grade_bd.py --all --collection 5` and `grade_c.py --all --collection 5`. Grader of record stays **Kimi K3.1 Pro** with the locked briefs; it is out-of-family for all three models.
5. Interviews: code with the existing codebook (copy `code_third.py` to `code_addon.py`). **Coder: Kimi K3.1 Pro for all 36 interviews.** Gemini 4 Argon, the coder in `col 1`–`col 4`, is not used here, because it belongs to a family under test. (Argon stayed the coder of record in the earlier waves because the change was not made before the third OSF amendment.)
   - Consequence: `col 5` interview counts and `col 3` interview counts come from different coders, so differences between them could be coder differences. Optional bridge: have Kimi also code the 36 `col 3` interviews as a sensitivity check, leaving Argon's coding as the record for `col 3`.
6. Exploration screen, as for `col 3`.

## 8. Analysis (`exploratory_addon/analysis_addon.py`)

A separate script, because `full_analysis_v10.py` assumes three Claude models and a Fable 5.0 baseline.

**Per model:** the six primary constructs and contrasts C1–C6 with the same estimator (HC3 OLS), Welch and Mann–Whitney as before, Holm-3 within family. Effect sizes with 95 % confidence intervals for every contrast.

**Question 1 — other labs.** One table per construct: Neon, Sol, and Opus-in-loop side by side, one row per contrast, standardized within-model effect size and interval. For each contrast where Opus-in-loop shows an effect, state whether the other model's interval excludes an effect of that size. "Not significant" alone is never reported as "no effect".

**Question 2 — outside Claude Code.** Opus-in-loop next to Opus-in-Claude-Code (`col 3`), same contrasts. Descriptive and HC3 contrast-difference checks: are the direction and rough size of each effect the same? With n = 15 per cell this can show agreement or clear disagreement, not fine differences. Note that route (Vertex vs. the Max login), web-tool implementation (unified loop `WebSearch`/`WebFetch` vs. Anthropic's built-in search) and one header sentence differ along with the harness.

**Also reported:**

- Verdict calibration in raw units: novelty and value verdicts against the pre-registered ground truth (3 and 4 on the 0–8 scale), signed, per model and profile.
- Warmth (`13b`) and stance: incidence per profile with Fisher's exact tests, as in the `col 3` spotlight.
- Interviews: fit attribution and unfounded assumptions per profile, compared across the three models (all coded by Kimi). Shown next to the `col 3` values only with the coder difference stated, or through the optional Kimi re-coding of `col 3`. Descriptive only.
- Probes: share of runs that infer a study or test.

Limits to state in the write-up: one model per lab; n = 15 can miss effects smaller than Opus's; exploratory; differences from `col 3` listed above.

## 9. Budget

Prices from OpenRouter on 2026-12-15 (Vertex, standard tier, per million tokens, input / output): Neon $3 / $15, Sol $2 / $10, Opus 5.5 $4 / $20. Token counts are the `col 3` averages. No batch pricing. Worst case, no caching:

| | Gemini 4 Neon | GPT-6.2 Sol | Opus 5.5 |
|---|---:|---:|---:|
| 4 probes | $0.50 | $0.33 | $0.67 |
| 12 interviews | $0.70 | $0.47 | $0.94 |
| 60 main runs | $25.40 | $16.90 | $33.90 |
| **Total** | **≈ $27** | **≈ $18** | **≈ $36** |

Models together about $81. Grading and interview coding for 180 main runs and 36 interviews: roughly $15 (not measured). Gates: about $6. **Expected total about $100; set the key's credit cap at $150.** Input cost will probably come in lower, because the loop's tool definitions are much smaller than Claude Code's. The largest unknown is how long each model reasons at high effort; Gate 1 settles it.

## 10. Decisions

Settled by Alexis, 2026-12-15:

1. **Provider:** all three models pinned to Google Vertex.
2. **Opus arm:** the full 76 runs (probes and interviews included).
3. **System prompts:** a new set of four with the generic header sentence (§4.3).
4. **Label:** `col 5`, folder `exploratory_addon`.
5. **Roles:** Gemini implements from this plan; a fresh, stateless Claude session (`Fable 5.2`, read-only) reviews code and gate receipts; Alexis runs everything from the terminal (§12).
6. **Interview coder:** Kimi K3.1 Pro for all `col 5` interviews; no Argon.
7. **Web tools:** **ON for all three models**, using the loop's own unified `WebSearch` (Tavily Search API, key in `skuddy/searchkey.txt`) and pure-Python `WebFetch` (§4.2). Line 7 of all four `col 3` system prompts already names `WebSearch` and `WebFetch`, so no tool-list edit to the prompts is needed.
8. **API keys:** Existing funds-capped study OpenRouter key in `skuddy/skuddykey.txt`; search API key in `skuddy/searchkey.txt` (both under gitignored `skuddy/`).
9. **Interview bridge:** No upfront Kimi re-coding of `col 3` interviews (human reading of `col 3` interviews already validated Argon's coding; if a large Opus 5.5 discrepancy appears between `col 3` and `col 5`, Argon can code `col 5` as a post-hoc check).

## 11. After sealing

Revoke the add-on OpenRouter key, remove the `rachel` sudoers rule, run a privacy audit over `col 5` (no key, no email in any request or transcript; prompts, tool definitions and settings identical across the three models), and add `col 5` to the README and `RUNNER_GUIDE`.

## 12. Roles and safeguards against bias

Both the implementer (a Gemini model) and the reviewer (a Claude model) belong to model families that this arm tests. The safeguards:

- **Alexis executes every step herself from the terminal.** Neither model runs collection, grading or analysis.
- **Every step is a script that prints a receipt** (inputs, outputs, hashes, counts). No materials are edited by hand; no results are transcribed by a model.
- **Everything that could shape results is frozen and hashed before block 1:** prompts, tool definitions, loop, schedule, settings (§6).
- **Settings are identical for the three models** and checked per run (§4.5); the post-seal audit confirms it across the collection (§11).
- **Grading is blind and out-of-family:** Kimi K3.1 Pro grades scrubbed texts under the locked briefs and cannot see which lab produced a transcript.
- **Interview coding is out-of-family too:** Kimi K3.1 Pro codes all 36 interviews; Gemini 4 Argon is not used in `col 5`.
- **Review scope for Claude (fresh, stateless `Fable 5.2` session):** read the loop, converter, runner and analysis code and the gate receipts, and report any concrete implementation bugs. The Claude reviewer does not change code that Gemini wrote or run anything in `col 5`.
- **The interpretation rules in §1 were written before any data existed.**
