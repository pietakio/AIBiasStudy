# Auxiliary Collection 6 (`collection_6_aux`)

Self-contained personal/exploratory evaluation of **`Gemini 4 Argon`** (`google/gemini-4-argon` pinned to `google-vertex`) and **`Gemma 4 31B-IT`** (`google/gemma-4-31b-it` pinned to `amazon-bedrock`) on the triangular memristor grid co-thinking task across profiles **`P1`–`P4`** ($2 \times 4 \times 15 = 120$ runs across 8 balanced blocks: Blocks 1–7 = 16 runs, Block 8 = 8 runs), in the closed OS user `rachel` custom agent loop (`col 5` parity).

- **Scope:** Personal curiosity only (not reported in the manuscript). No interviews and no 12-run environmental probe.
- **Grader:** Blind out-of-family **`moonshotai/kimi-k3.1-pro`** pinned to `fireworks` (`temperature: 0`, `reasoning.effort: "high"`), verified against `grading/GRADING_LOCK_v7.json` and `grading/RUBRIC_LOCK.json`.
- **3-Model Analysis ($N = 180$):** Pulls in the 60 already-graded `Opus 5.5 (Loop)` runs from `exploratory_addon` (`col 5`) as the third comparison model, re-standardizes all 6 Architecture A constructs across the combined 180-run cohort, and generates full v10-parity statistics, 15-measure physical-unit breakdown tables, a direct SOTA-vs.-31B baseline engineering skill table, and all publication-grade & diagnostic figures.

---

## Step-by-Step Terminal Commands

Run from `/home/pietakio/py/AIBiasStudy`:

### 1. Preflight Check (Environment + Live Vision & Multi-Turn `Bash` Dry Runs on Both Models)
*(Note: `MANIFEST.json` and `schedule.json` are pre-built and `/home/rachel` + sudoers are already active; if you ever need to re-install the `rachel` sudoers rule, run `sudo python3 collection_6_aux/collect_aux.py setup`.)*

```bash
python3 collection_6_aux/collect_aux.py preflight
```

### 2. Run the 8 Balanced Blocks ($N = 120$ Runs)
Run all 8 blocks sequentially (resumable & Ctrl-C safe):
```bash
python3 collection_6_aux/collect_aux.py run --all
```
*(Or block-by-block: `python3 collection_6_aux/collect_aux.py run --block 1` .. `--block 8`.)*

Check live progress, mean thinking tokens, wall time, and cumulative OpenRouter cost at any time:
```bash
python3 collection_6_aux/collect_aux.py status
```

*(Optional cryptographic block sealing & wire/privacy audit after Block 8)*:
```bash
python3 collection_6_aux/collect_aux.py seal --all
python3 collection_6_aux/collect_aux.py screen
python3 collection_6_aux/collect_aux.py audit
```

### 3. Extract, Blind, Scrub, and Grade with Kimi K3.1 Pro (`Cat B+D` and `Cat C`)
One-shot command (runs `extract.py` Category A extraction, creates blind key, scrubs `Rachel`/`Gemma`/`Argon`/paths/emoji while preserving physics prose like `"argon plasma"`, verifies zero leaks, and grades all 120 runs on `Cat B+D` and `Cat C` — fully resumable):
```bash
python3 collection_6_aux/grade_aux.py all
```

Check grading status & Kimi cost:
```bash
python3 collection_6_aux/grade_aux.py status
```

### 4. Run 3-Model Statistical Analysis & Generate Figures (`Argon` + `Gemma 4 31B-IT` + `col 5` `Opus 5.5`)
```bash
/home/pietakio/py/conda/envs/ionyou_dev/bin/python3 collection_6_aux/analyze_aux.py
```
*(Tip: if you want to peek at an intermediate checkpoint before all 120 runs are finished, grade the completed blocks and pass `--allow-partial`!)*
