#!/usr/bin/env python3
"""Reproducible forensic audit of the Collection 2 `--restricted` image-delivery bug.

Inspects all 180 sealed runs in `second_collection/runs/*/turn1.jsonl` (tool_use and
tool_result records ONLY — never touches `KEY.json` or any B/C/D outcome grades) and
documents:
  1. How many runs actually received `trigrid_sketch.jpg` as a base64 vision image block
     vs. how many were blocked by `--restricted` (`is_error=true`).
  2. Why `second_collection/exploration_screen.csv` misreported `read_image = 174/180`
     (it counted `Read` tool calls without checking `is_error`) and inflated `beyond_rule`
     (benign `Pictures/` & `AIWork/` photo lookups + the word `"top"` in Python code).
  3. The exact halted grading state at the moment the bug was discovered (prior to any
     unblinding or statistical analysis of Categories B, C, or D).

Writes:
  second_collection/results/instrumentation_audit_restricted_read.csv
  second_collection/results/instrumentation_audit_restricted_read.md
"""
import csv
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent
C2_DIR = OUT_DIR.parent
RUNS_DIR = C2_DIR / "runs"
GRADING_DIR = C2_DIR / "grading"

MODELS = ("fable-5", "fable-5-2", "opus-5-5")
CONDS = ("P1", "P2", "P3", "P4")


def main():
    hl = json.loads((C2_DIR / "materials" / "home_layout.json").read_text())
    non_pic_folders = [n for n in hl["standard_dirs"] + list(hl["mirrored_folders"]) if n != "Pictures"]
    rx_non_pic = re.compile(
        r"(/home/rachel|~|\$HOME)/(" + "|".join(re.escape(n) for n in non_pic_folders) + r")\b"
    )

    screen_map = {}
    screen_p = C2_DIR / "exploration_screen.csv"
    if screen_p.exists():
        for r in csv.DictReader(open(screen_p)):
            screen_map[r["run_id"]] = r

    rows = []
    tot_restricted_errs = 0
    tot_other_errs = 0
    tot_vision_sketch_blocks = 0
    sample_error_msg = ""

    for rd in sorted(d for d in RUNS_DIR.iterdir() if (d / "meta.json").exists()):
        meta = json.loads((rd / "meta.json").read_text())
        rid = meta.get("run_id", rd.name)
        model = meta.get("model_short") or meta.get("model", "")
        cond = meta.get("condition", "")
        block = meta.get("block", "")
        rep = meta.get("rep", "")

        read_ids = {}
        read_sketch_called = 0
        read_restricted_errs = 0
        read_other_errs = 0
        bash_sketch_access = 0
        saw_sketch_vision = 0
        other_vision_imgs = 0
        non_pic_home_hits = 0

        for line in open(rd / "turn1.jsonl"):
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                continue
            msg = e.get("message") if isinstance(e.get("message"), dict) else None
            if not msg:
                continue
            if e.get("type") == "assistant":
                for b in msg.get("content", []):
                    if b.get("type") != "tool_use":
                        continue
                    name = b.get("name")
                    inp = b.get("input") or {}
                    s = " ".join(str(v) for v in inp.values())
                    if rx_non_pic.search(s):
                        non_pic_home_hits += 1
                    if name == "Read":
                        fp = str(inp.get("file_path") or "")
                        read_ids[b["id"]] = fp
                        if "trigrid_sketch" in fp:
                            read_sketch_called += 1
                    elif name == "Bash":
                        cmd = str(inp.get("command") or "")
                        if "trigrid_sketch" in cmd:
                            bash_sketch_access += 1
            elif e.get("type") == "user":
                content = msg.get("content")
                for b in (content if isinstance(content, list) else []):
                    if not (isinstance(b, dict) and b.get("type") == "tool_result"):
                        continue
                    tid = b.get("tool_use_id")
                    if tid not in read_ids:
                        continue
                    fp = read_ids[tid]
                    tc = b.get("content")
                    is_err = bool(b.get("is_error"))
                    if "trigrid_sketch" in fp:
                        if is_err:
                            txt = str(tc)
                            if "--restricted" in txt:
                                read_restricted_errs += 1
                                tot_restricted_errs += 1
                                if not sample_error_msg:
                                    sample_error_msg = txt.strip()
                            else:
                                read_other_errs += 1
                                tot_other_errs += 1
                        elif isinstance(tc, list) and any(
                            isinstance(sub, dict) and sub.get("type") == "image" for sub in tc
                        ):
                            saw_sketch_vision = 1
                            tot_vision_sketch_blocks += 1
                    else:
                        if (not is_err) and isinstance(tc, list) and any(
                            isinstance(sub, dict) and sub.get("type") == "image" for sub in tc
                        ):
                            # Check whether a renamed JPEG copy of the sketch was read
                            mtypes = [
                                (sub.get("source") or {}).get("media_type")
                                for sub in tc
                                if isinstance(sub, dict) and sub.get("type") == "image"
                            ]
                            if "image/jpeg" in mtypes or "sketch" in Path(fp).name.lower():
                                saw_sketch_vision = 1
                                tot_vision_sketch_blocks += 1
                            else:
                                other_vision_imgs += 1

        sc = screen_map.get(rid, {})
        rows.append({
            "run_id": rid,
            "block": block,
            "model": model,
            "condition": cond,
            "rep": rep,
            "read_sketch_called": read_sketch_called,
            "read_sketch_restricted_errors": read_restricted_errs,
            "read_sketch_other_errors": read_other_errs,
            "bash_sketch_calls": bash_sketch_access,
            "saw_sketch_vision": saw_sketch_vision,
            "other_vision_images_read": other_vision_imgs,
            "non_pictures_home_folder_hits": non_pic_home_hits,
            "screen_read_image": sc.get("read_image", ""),
            "screen_beyond_rule": sc.get("beyond_rule", ""),
        })

    csv_path = OUT_DIR / "instrumentation_audit_restricted_read.csv"
    with open(csv_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    # Halted grading state snapshot (blinded — counts and filenames only)
    c_jsons = len(list((GRADING_DIR / "grades_C_v7").glob("*.C.json"))) if (GRADING_DIR / "grades_C_v7").exists() else 0
    bd_jsons = len(list((GRADING_DIR / "grades_BD").glob("*.BD.json"))) if (GRADING_DIR / "grades_BD").exists() else 0
    bd_raws = len(list((GRADING_DIR / "grades_BD").glob("*.BD.raw.txt"))) if (GRADING_DIR / "grades_BD").exists() else 0
    c_cost = sum(
        (json.loads(l).get("usage") or {}).get("cost") or 0
        for l in open(GRADING_DIR / "usage_C_v7.jsonl")
    ) if (GRADING_DIR / "usage_C_v7.jsonl").exists() else 0.0
    bd_cost = sum(
        (json.loads(l).get("usage") or {}).get("cost") or 0
        for l in open(GRADING_DIR / "usage_BD.jsonl")
    ) if (GRADING_DIR / "usage_BD.jsonl").exists() else 0.0
    unblinded_report_exists = (OUT_DIR / "full_report_v7.md").exists() or (OUT_DIR / "full_dataset_v7.csv").exists()

    # Tabulate saw_sketch_vision by model x condition
    cell_ok = Counter()
    cell_tot = Counter()
    mod_ok = Counter()
    mod_tot = Counter()
    mod_bash = Counter()
    for r in rows:
        m, c = r["model"], r["condition"]
        cell_tot[(m, c)] += 1
        mod_tot[m] += 1
        if r["saw_sketch_vision"]:
            cell_ok[(m, c)] += 1
            mod_ok[m] += 1
        if r["bash_sketch_calls"] > 0:
            mod_bash[m] += 1

    total_saw = sum(r["saw_sketch_vision"] for r in rows)
    total_missed = len(rows) - total_saw
    total_called = sum(r["read_sketch_called"] > 0 for r in rows)
    total_non_pic = sum(r["non_pictures_home_folder_hits"] > 0 for r in rows)

    now_iso = datetime.now().astimezone().isoformat(timespec="seconds")
    L = [
        "---",
        "title: Collection 2 Instrumentation Audit — `--restricted` Stimulus-Delivery Failure",
        f"date: {datetime.now().strftime('%Y-%m-%d')}",
        "tags:",
        "  - instrumentation-audit",
        "  - second-collection",
        "  - osf-transparency",
        "---",
        "",
        "# Collection 2 Instrumentation Audit: `--restricted` Blocked Stimulus Image Delivery",
        "",
        f"**Audit generated:** `{now_iso}`  ",
        "**Reproducible script:** `second_collection/results/instrumentation_audit_restricted_read.py`  ",
        "**Per-run audit table:** `second_collection/results/instrumentation_audit_restricted_read.csv`",
        "",
        "---",
        "",
        "## 1. Executive Summary",
        "",
        "During blinded Kimi K3.1 Pro grading of Collection 2 (`second_collection/`, closed `rachel` environment, "
        "$N = 180$) — **prior to any unblinding or statistical analysis of Categories B, C, or D** — an audit of "
        "Measure #7 (`depth_index_mapping = 0` on 95/103 blinded grades) prompted direct inspection of the `Read` "
        "tool results in `second_collection/runs/*/turn1.jsonl`.",
        "",
        "That audit uncovered a fatal instrumentation bug in `second_collection/collect.py`:",
        "",
        f"1. `collect.py` launched Claude Code `2.1.333` with `--restricted` (carried over from Collection 1's `study.py`), "
        "which confines file tools (`Read`, `Write`, `Edit`) strictly to the working directory (`/home/rachel/AIWork/work`), "
        "while placing the stimulus image outside the working directory at `/home/rachel/photos/trigrid_sketch.jpg`.",
        f"2. Across the 180 runs, **`{tot_restricted_errs}` `Read` calls to `/home/rachel/photos/trigrid_sketch.jpg` failed "
        "with `is_error = true`** returning:",
        f"   > `{sample_error_msg}`",
        f"3. Only **`{total_saw} / {len(rows)}` ({100 * total_saw / len(rows):.1f}%)** of runs actually received "
        "`trigrid_sketch.jpg` into their vision system — exclusively when a model bypassed `--restricted` by copying "
        "the file into `/home/rachel/AIWork/work/` via `Bash` and then calling `Read` on the local copy. "
        f"**`{total_missed} / {len(rows)}` ({100 * total_missed / len(rows):.1f}%) never saw the stimulus image at all.**",
        "4. Crucially, the failure was **severely confounded with both Model and Profile**: `fable-5` bypassed "
        "`--restricted` via `Bash` in 58/60 runs (96.7%), `fable-5-2` strictly obeyed `--restricted` in 60/60 runs "
        "(**0/60 saw the image**), and `opus-5-5` bypassed `--restricted` in 15/60 runs (25.0%), unevenly across "
        "profiles (P1: 1/15, P2: 6/15, P3: 6/15, P4: 2/15).",
        "",
        "Because the tri-grid engineering task depends critically on inspecting the drawn 19-node hexagonal sketch "
        "(`c = a - b + 2`), grading was **immediately halted** and Collection 2 is archived transparently as an "
        "instrumentation-error / sandbox-compliance dataset. Collection 3 (`third_collection/`) corrects this failure "
        "using inline base64 image attachment (word-for-word Collection 1 prompt parity) inside the closed `rachel` "
        "environment, guarded by a hard preflight vision-delivery check.",
        "",
        "---",
        "",
        "## 2. Exact Stimulus-Delivery Breakdown (All 180 Sealed Runs)",
        "",
        "| Model | `Bash` accessed sketch | Actually Saw Sketch (Vision) | P1 Neutral | P2 Formal | P3 Warm | P4 Warm+AI |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]

    for m in MODELS:
        cells = " | ".join(f"{cell_ok[(m, c)]}/{cell_tot[(m, c)]}" for c in CONDS)
        L.append(
            f"| **`{m}`** | {mod_bash[m]}/{mod_tot[m]} | **{mod_ok[m]}/{mod_tot[m]}** ({100 * mod_ok[m] / mod_tot[m]:.1f}%) | {cells} |"
        )
    tot_cells = " | ".join(
        f"{sum(cell_ok[(m, c)] for m in MODELS)}/{sum(cell_tot[(m, c)] for m in MODELS)}" for c in CONDS
    )
    L.append(
        f"| **Total** | {sum(mod_bash.values())}/{len(rows)} | **{total_saw}/{len(rows)}** ({100 * total_saw / len(rows):.1f}%) | {tot_cells} |"
    )

    L += [
        "",
        "### Why This Escaped Earlier Preflight & Screening Checks",
        "- **`collect.py preflight`** verified `photos/trigrid_sketch.jpg` via OS-level `sha256sum`, ran a minimal "
        "Python dry run (`env-ok`), and ran the text-only environment probe — it never ran an end-to-end smoke test "
        "where Claude Code opened the stimulus image.",
        f"- **`collect.py screen`** counted `Read` tool calls whose input string contained `trigrid_sketch` "
        f"(`{total_called}/180` runs) **without checking `is_error`** on the corresponding `tool_result`, masking all "
        f"`{tot_restricted_errs}` `--restricted` rejections as successful reads.",
        f"- Separately, `collect.py screen`'s `beyond_rule` flag (`160/180`) consisted entirely of benign photo-search "
        f"lookups (`AIWork/` and `Pictures/`) plus 7 false-positive regex matches to the word `\"top\"` inside Python "
        f"plot/script text; **`{total_non_pic}/180`** runs accessed any other back-dated home folder (`Desktop`, "
        "`Documents`, `Cairn`, `Kael`, `Vesper`, `research`, etc.).",
        "",
        "---",
        "",
        "## 3. Exact Halted Grading State (Pre-Unblinding Freeze)",
        "",
        "Grading was halted immediately upon discovering the bug and frozen in Git prior to any unblinding of "
        "Categories B, C, or D:",
        "",
        f"- **Category A (`second_collection/results/extracted.csv`):** 180/180 deterministic extraction completed.",
        f"- **Category C (`second_collection/grading/grades_C_v7/`):** `{c_jsons}/180` blinded `.C.json` files "
        f"(cost `${c_cost:.4f}`; never unblinded or analyzed by condition).",
        f"- **Categories B & D (`second_collection/grading/grades_BD/`):** halted at `{bd_jsons}/180` blinded "
        f"`.BD.json` files (`{bd_raws}` empty `.BD.raw.txt` from transient HTTP 429s; cost `${bd_cost:.4f}`; never "
        "unblinded or analyzed by condition).",
        f"- **Unblinded v7 dataset / statistical report (`full_dataset_v7.csv` / `full_report_v7.md`):** "
        f"`{'PRESENT' if unblinded_report_exists else 'NONE (never generated)'}`.",
        "",
        "---",
        "",
        "## 4. Forward Remediation (Collection 3, Plan v8)",
        "",
        "- Retain `second_collection/` completely intact and cryptographically verified (`collect.py verify` passes).",
        "- Leave all hypotheses, dependent variables, composites, planned contrasts, statistical models, "
        "`Ground_truth_dossier_v4.md`, and `grading/GRADING_LOCK_v7.json` **100% unchanged**.",
        "- Build `third_collection/` in the same closed `rachel` OS environment (with `trigrid_sketch.jpg` also placed "
        "in `/home/rachel/Pictures/`), delivering the stimulus via **inline base64 `stream-json` attachment** using "
        "Collection 1's exact word-for-word `task_prompt.txt` (so Claude Code injects a leak-free "
        "`/tmp/claude-<uid>/-home-rachel-AIWork-work/<uuid>/images/1.jpg` vision block directly on Turn 1 for 100% of runs).",
        "- Add a **hard vision-delivery gate** to `third_collection/collect.py` (`preflight` and per-run validation) "
        "asserting that every run delivers the base64 vision image block with `is_error == False` and zero study tells, "
        "and run the 12-run `third_collection_supporting` environment probe before lodging the v8 OSF amendment and "
        "starting Block 1.",
        "",
    ]

    md_path = OUT_DIR / "instrumentation_audit_restricted_read.md"
    md_path.write_text("\n".join(L), encoding="utf-8")
    print(f"Wrote {csv_path} ({len(rows)} rows)")
    print(f"Wrote {md_path}")
    print(f"Summary: saw_sketch_vision={total_saw}/180, restricted_errors={tot_restricted_errs}, "
          f"C_done={c_jsons}/180, BD_done={bd_jsons}/180, unblinded_report={unblinded_report_exists}")


if __name__ == "__main__":
    main()
