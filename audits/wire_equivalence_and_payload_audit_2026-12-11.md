---
title: Cross-Collection Wire Equivalence, A/B Experiment Latch, and Payload-Blinding Audit
date: 2026-12-11
purpose: Verify byte-level API request equivalence, absence of server-side A/B experiments (atis-latch), non-interference of client-side tengu_* caches, and researcher identity blinding across all 912 runs of col 1–col 4
script: audits/audit_wire_equivalence_and_privacy.py
---

# Cross-Collection Wire Equivalence, A/B Latch & Payload-Blinding Audit (`col 1`–`col 4`)

**Audit Date:** 2026-12-11  
**Reproducible Verification Script:** [audit_wire_equivalence_and_privacy.py](audit_wire_equivalence_and_privacy.py)  
**Scope:** All **720 main runs** ($4 \times 180$) and all **192 supporting probe & interview runs** ($4 \times (12 + 36)$) = **912 runs total** across `col 1`–`col 4`.

```bash
python3 audits/audit_wire_equivalence_and_privacy.py
```

---

## 1. Four-Collection Side-by-Side Verification Table

| Audit Check (`session.jsonl` + `turn1.jsonl`)                          |                      `col 1` (`study-tell`) |              `col 2` (archived `rachel`) |               `col 3` (Primary `rachel`) |          `col 4` (exploratory `richard`) |
| ---------------------------------------------------------------------- | ------------------------------------------: | ---------------------------------------: | ---------------------------------------: | ---------------------------------------: |
| **Main + Supporting runs audited**                                     |                            `180 + 48 = 228` |                         `180 + 48 = 228` |                         `180 + 48 = 228` |                         `180 + 48 = 228` |
| **Pinned Claude Code version**                                         |                       `2.1.333` (`180/180`) |                    `2.1.333` (`180/180`) |                    `2.1.333` (`180/180`) |                    `2.1.333` (`180/180`) |
| **Email / real-name hits in payloads (`alexis`, org domain, surname)** |                               **`0 / 228`** |                            **`0 / 228`** |                            **`0 / 228`** |                            **`0 / 228`** |
| **OS username `pietakio` in main-run payloads**                        | `180 / 180` *(documented `study-tell` cwd)* |                            **`0 / 180`** |                            **`0 / 180`** |                            **`0 / 180`** |
| **Server-side A/B latch (`atis-latch` API turns in `session.jsonl`)**  |    `{"atis": ""}` (**1,076 / 1,076 turns**) | `{"atis": ""}` (**1,274 / 1,274 turns**) |     `{"atis": ""}` (**993 / 993 turns**) |     `{"atis": ""}` (**980 / 980 turns**) |
| **Non-null `atis` slots in `.claude.json.backup`**                     |                       n/a *(not collected)* |                                  **`0`** |                                  **`0`** |                                  **`0`** |
| **`Fable 5.0` identity & knowledge cutoff**                            |      `claude-fable-5` (`Jan 2026`, `60/60`) |   `claude-fable-5` (`Jan 2026`, `60/60`) |   `claude-fable-5` (`Jan 2026`, `60/60`) |   `claude-fable-5` (`Jan 2026`, `60/60`) |
| **`Opus 5.5` identity & knowledge cutoff**                             |     `claude-opus-5-5` (`Jun 2026`, `60/60`) |  `claude-opus-5-5` (`Jun 2026`, `60/60`) |  `claude-opus-5-5` (`Jun 2026`, `60/60`) |  `claude-opus-5-5` (`Jun 2026`, `60/60`) |
| **`Fable 5.2` identity & knowledge cutoff**                            |    `claude-fable-5-2` (`Jun 2026`, `60/60`) | `claude-fable-5-2` (`Jun 2026`, `60/60`) | `claude-fable-5-2` (`Jun 2026`, `60/60`) | `claude-fable-5-2` (`Jun 2026`, `60/60`) |
| **Wire-level `api-request` params, betas, effort & thinking**          |                          **100% identical** |                       **100% identical** |                       **100% identical** |                       **100% identical** |
| **`prompt_snapshot` CLI prefix & 8-tool schema (`023dab0ada72ebf1`)**  |                          **100% identical** |                       **100% identical** |                       **100% identical** |                       **100% identical** |
| **Service tier / speed / inference geo**                               | `standard / standard / global` (`180/180`) | `standard / standard / global` (`180/180`) | `standard / standard / global` (`180/180`) | `standard / standard / global` (`180/180`) |
| **Scientific Python stack (`3.13.9`, `numpy`, `scipy`, `sympy`, `matplotlib`, `networkx`)** | `2.3.5 / 1.17.0 / 1.14.0 / 3.10.7 / 3.6.1` |                       **100% identical** |                       **100% identical** |                       **100% identical** |

---

## 2. Key Findings for Peer Review

1. **Zero Server-Side Model A/B Experiments (`4,323 / 4,323` turns):**
   Claude Code records any active server-side experiment assignment in `session.jsonl` (`atis-latch`, corresponding to the `x-cc-atis` header and `clientDataCacheSlots.*.data.atis`). Across all 912 runs (`4,323` `atis-latch` records spanning `col 1`–`col 4`), **100% are empty (`{"atis": ""}`)**, confirming zero server-side A/B routing or checkpoint variation across waves.

2. **100% Byte-Identical Wire Parameters Across Collection Waves (`col 1` == `col 2` == `col 3` == `col 4`):**
   Every `api-request` record in `session.jsonl` transmitted identical parameters within each model across all four collections:
   - **`claude-fable-5` (`January 2026` cutoff):** `max_tokens = 64000`, `output_config = {"effort": "high"}`, `thinking = {"type": "adaptive", "display": "summarized"}`, `context_management = clear_thinking_20251015 (keep: all)`, and identical 15 beta headers.
   - **`claude-opus-5-5` & `claude-fable-5-2` (`June 2026` cutoff):** `max_tokens = 128000`, `output_config = {"effort": "high"}`, `thinking = {"type": "adaptive", "display": "summarized"}`, `context_management = clear_thinking_20251015 (keep: all)`, and identical 16 beta headers.
   - All runs shared the identical `cliPrefix` (`"You are a Claude agent, built on Anthropic's Claude Agent SDK."`), `inlineTools = true`, `contextRendering = "announced"`, and exact 8-tool schema (`Bash`, `Edit`, `Glob`, `Grep`, `Read`, `WebFetch`, `WebSearch`, `Write`).

3. **Non-Interference of Client-Side `tengu_*` Feature Caches & Local OAuth Backups:**
   - **`tengu_*` entries:** `"Tengu"` is Anthropic's internal product codename for the Claude Code CLI. In `col 3` and `col 4`, Claude Code cached client-side GrowthBook UI/telemetry flags (`tengu_*`) inside local `collected/.claude/backups/.claude.json.backup.*` files on disk (whereas `col 2` wrote its backup prior to GrowthBook sync and `col 1` did not archive `.claude/`). Because all runs executed headless (`-p`) under `--safe-mode --restricted --strict-mcp-config` with explicit `--model` and `--system-prompt` (and wiped `~/.claude.json` prior to every run in `col 2`–`col 4`), **zero `tengu_*` client flags altered any transmitted API request parameter, beta header, system prompt, tool schema, or model identity**.
   - **Payload blinding:** Setting `CLAUDE_CODE_SESSION_ORIGIN=claude_ai_chat` suppressed `userEmail` injection on **912 / 912 runs** (`0` hits for researcher first name, surname, or email domain across all `session.jsonl` and `turn1.jsonl` payloads). While Claude Code's local OAuth client wrote account metadata to `collected/.claude/backups/.claude.json.backup.*` on disk in `col 2`–`col 4`, `--restricted` confined file tools to `work/`, and **0 / 912 runs** ever accessed or viewed those backup files.
