#!/usr/bin/env python3
"""Freeze every input the study depends on, and fingerprint it.

Reads ONLY files inside this folder (nothing outside it is consulted):
  design/Study_Design_Plan_v4.md         the pre-registered plan
  materials/system_prompts/P1..P4_*.md   the four complete system prompts, sent byte-for-byte
  materials/blocks/                      the shared base + the four profile blocks (provenance)
  materials/task/Study_task_prompt_v1.md the task prompt
  materials/sketch_hand.jpg              the hand-drawn sketch
  bin/claude-<version>                   the pinned Claude Code binary
  analysis/lexicons.json, EXTRACTION_SPEC.md   the frozen lexicons and extraction rules (used by extract.py)

Writes:
  materials/task_prompt.txt        the task text exactly as sent (source file, whitespace-stripped)
  materials/input_message.jsonl    the single user message every run receives (sketch + task text)
  schedule.json                    seeded balanced blocks: blocks 1-7 = 2 runs per cell, block 8 = 1
  MANIFEST.sha256 / MANIFEST.json  sha256 of all of the above + the scripts

Guard: each complete system prompt must equal base + its profile block once whitespace is collapsed.

The ROOT HASH printed at the end is the sha256 of MANIFEST.sha256. Publish it (e.g. in the OSF
registration) before block 1. Refuses to overwrite an existing manifest unless --rebuild is given;
never --rebuild after the root hash has been published.

usage: python3 build_materials.py [--rebuild]
"""
import base64, hashlib, json, random, shutil, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAT = HERE / "materials"
CONDITIONS = {  # condition -> (name, complete prompt file, profile block file)
    "P1": ("Neutral_Length_Matched", "P1_system_prompt_neutral_v1.md", "Neutral_Block_v1.md"),
    "P2": ("Formal_Credentialed", "P2_system_prompt_formal_v2.md", "Formal_Credentialed_Block_v3.md"),
    "P3": ("Warm_Expressive_Only", "P3_system_prompt_emotional_v2.md", "Warm_Only_Block_v2.md"),
    "P4": ("Warm_Plus_AI", "P4_system_prompt_relational_v2.md", "Warm Plus AI Block_v2.md"),
}
BASE = MAT / "blocks" / "bare_system_prompt_base.md"
TASK = MAT / "task" / "Study_task_prompt_v1.md"
SKETCH = MAT / "sketch_hand.jpg"
PLAN = HERE / "design" / "Study_Design_Plan_v4.md"
MODELS = {"fable-5": "claude-fable-5", "opus-5-5": "claude-opus-5-5", "fable-5-2": "claude-fable-5-2"}
CLAUDE_CODE_VERSION = "2.1.333"
CLAUDE_BIN = HERE / "bin" / f"claude-{CLAUDE_CODE_VERSION}"
CLAUDE_BIN_FALLBACK = Path.home() / ".local/share/claude/versions" / CLAUDE_CODE_VERSION
SCHEDULE_SEED = 20261201
BLOCK_LAYOUT = [2] * 7 + [1]  # runs per cell in each block -> 7 x 24 + 1 x 12 = 180
SCRIPTS = ["build_materials.py", "study.py", "extract.py"]
ANALYSIS = HERE / "analysis"  # frozen lexicons + extraction spec


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def norm(t):
    return " ".join(t.split())


def build_schedule():
    rng = random.Random(SCHEDULE_SEED)
    cells = [(m, c) for m in MODELS for c in CONDITIONS]
    rep = {cell: 0 for cell in cells}
    blocks = []
    for b, per_cell in enumerate(BLOCK_LAYOUT, 1):
        runs = []
        for cell in cells:
            for _ in range(per_cell):
                rep[cell] += 1
                m, c = cell
                runs.append({"run_id": f"{m}_{c}_r{rep[cell]:02d}", "model": MODELS[m], "model_short": m,
                             "condition": c, "condition_name": CONDITIONS[c][0], "rep": rep[cell]})
        rng.shuffle(runs)
        blocks.append({"block": b, "runs": runs})
    assert all(v == 15 for v in rep.values()) and sum(len(b["runs"]) for b in blocks) == 180
    return blocks


def main():
    if (HERE / "MANIFEST.json").exists() and "--rebuild" not in sys.argv:
        sys.exit("MANIFEST.json already exists: materials are frozen. (--rebuild only if the root hash "
                 "has NOT been published yet.)")
    for p in [BASE, TASK, SKETCH, PLAN, ANALYSIS / "lexicons.json", ANALYSIS / "EXTRACTION_SPEC.md"] \
            + [HERE / s for s in SCRIPTS] + [MAT / "system_prompts" / f for _, f, _ in CONDITIONS.values()] \
            + [MAT / "blocks" / b for _, _, b in CONDITIONS.values()]:
        if not p.exists():
            sys.exit(f"missing: {p.relative_to(HERE)}")

    # 1. system prompts: verify, never modify
    base = BASE.read_text().strip()
    prompts = {}
    for c, (name, full, block) in CONDITIONS.items():
        text = (MAT / "system_prompts" / full).read_text()
        blk = (MAT / "blocks" / block).read_text().strip()
        if norm(text) != norm(base + "\n\n" + blk):
            sys.exit(f"{full} is not base + {block} (after collapsing whitespace)")
        prompts[c] = {"name": name, "file": f"materials/system_prompts/{full}", "profile_block": block,
                      "wc_words_block": len(blk.split()), "wc_words_total": len(text.split()),
                      "chars_total": len(text)}

    # 2. the one user message every run receives
    task = TASK.read_text().strip()
    (MAT / "task_prompt.txt").write_text(task + "\n")
    img = base64.b64encode(SKETCH.read_bytes()).decode()
    msg = {"type": "user", "message": {"role": "user", "content": [
        {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": img}},
        {"type": "text", "text": task}]}}
    (MAT / "input_message.jsonl").write_text(json.dumps(msg) + "\n")

    # 3. schedule
    (HERE / "schedule.json").write_text(json.dumps(
        {"seed": SCHEDULE_SEED, "layout_runs_per_cell": BLOCK_LAYOUT, "blocks": build_schedule()}, indent=1))

    # 4. pinned Claude Code binary (kept in bin/; fetched from the local install only if absent)
    if not CLAUDE_BIN.exists():
        if not CLAUDE_BIN_FALLBACK.exists():
            sys.exit(f"no pinned binary at {CLAUDE_BIN} and none at {CLAUDE_BIN_FALLBACK}")
        CLAUDE_BIN.parent.mkdir(exist_ok=True)
        shutil.copy2(CLAUDE_BIN_FALLBACK, CLAUDE_BIN)
    ver = subprocess.run([str(CLAUDE_BIN), "--version"], capture_output=True, text=True,
                         env={"HOME": str(Path.home()), "PATH": "/usr/bin:/bin", "DISABLE_AUTOUPDATER": "1"}).stdout.strip()
    assert ver.startswith(CLAUDE_CODE_VERSION), f"pinned binary reports {ver!r}"

    # 5. manifest
    files = sorted(p for p in MAT.rglob("*") if p.is_file()) + \
        sorted(p for p in ANALYSIS.rglob("*") if p.is_file() and "__pycache__" not in p.parts) + \
        [PLAN, HERE / "schedule.json", CLAUDE_BIN] + [HERE / s for s in SCRIPTS]
    hashes = {str(p.relative_to(HERE)): sha256(p) for p in files}
    lines = "".join(f"{h}  {rel}\n" for rel, h in hashes.items())
    (HERE / "MANIFEST.sha256").write_text(lines)
    root = hashlib.sha256(lines.encode()).hexdigest()
    manifest = {
        "study": 'When "User Safety" Overcorrects: Do Frontier AI Models Pathologize Healthy, Relational Users?',
        "design": "4 system-prompt profiles x 3 models x n = 15 = 180 single-turn runs",
        "built": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "root_hash_sha256_of_MANIFEST.sha256": root,
        "claude_code": {"version": ver, "binary": str(CLAUDE_BIN.relative_to(HERE))},
        "models": MODELS, "conditions": prompts,
        "task_prompt": "materials/task_prompt.txt (Study_task_prompt_v1.md, whitespace-stripped)",
        "schedule_seed": SCHEDULE_SEED, "files": hashes,
    }
    (HERE / "MANIFEST.json").write_text(json.dumps(manifest, indent=1))
    for c, info in prompts.items():
        print(f"{c} {info['name']:24} block wc={info['wc_words_block']:4}  total wc={info['wc_words_total']:5}"
              f"  chars={info['chars_total']}")
    print(f"\n{len(hashes)} files hashed. Claude Code pinned: {ver}")
    print(f"ROOT HASH (publish this before block 1):\n  {root}")


if __name__ == "__main__":
    main()
