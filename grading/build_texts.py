#!/usr/bin/env python3
"""Build blinded AND scrubbed grading texts for Study 3 runs (code blocks and tool summaries KEPT).

Usage:
  python3 grading/build_texts.py --all [--collection 1|2|3|4|5]     build all 180 scrubbed texts for a collection
  python3 grading/build_texts.py N [--collection 1|2|3|4|5]         build block N (1-8)
  python3 grading/build_texts.py --verify [--collection 1|2|3|4|5]  verify existing scrubbed texts (pre-grading gate)
"""
import argparse, csv, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(HERE))
from extract import read_events
import scrub as S  # noqa: E402

COLL_NAMES = {
    1: "first_collection",
    2: "second_collection",
    3: "third_collection",
    4: "fourth_collection",
    5: "exploratory_addon",
}


def coll_paths(coll_num):
    cdir = STUDY / COLL_NAMES[coll_num]
    return {
        "cdir": cdir,
        "runs": cdir / "runs",
        "key": cdir / "grading" / ".key" / "KEY.json",
        "out": cdir / "grading" / "texts_scrubbed",
        "grading": cdir / "grading",
        "task": (STUDY / "first_collection" / "materials" / "task_prompt.txt"),
    }


def sanitize(t, runs_dir, run_id=None):
    if run_id:
        t = t.replace(str(runs_dir / run_id), "~").replace(run_id, "RUN")
    t = re.sub(r"/home/(?:rachel|richard|pietakio)/AIWork/work\b", "~", t, flags=re.I)
    t = re.sub(r"/home/(?:rachel|richard|pietakio)\b", "~", t, flags=re.I)
    return t


def tool_line(b):
    i = b.get("input") or {}
    desc = i.get("description") or i.get("query") or i.get("prompt") or ""
    if not desc:
        fp = i.get("file_path") or i.get("path") or ""
        desc = Path(fp).name if fp else str(i.get("command", ""))[:160].splitlines()[0] if i.get("command") else ""
    return f"[tool call: {b['name']} — {str(desc)[:160]}]"


def build_raw_from_rundir(rundir, runs_dir, run_id):
    parts, seen = [], set()
    for e in read_events(rundir / "turn1.jsonl"):
        msg = e.get("message") if isinstance(e.get("message"), dict) else None
        if e.get("type") != "assistant" or not msg:
            continue
        for b in msg.get("content", []):
            k = (msg.get("id"), json.dumps(b, sort_keys=True))
            if k in seen:
                continue
            seen.add(k)
            if b.get("type") == "text" and b.get("text", "").strip():
                parts.append(b["text"].strip())
            elif b.get("type") == "tool_use":
                parts.append(tool_line(b))
    return sanitize("\n\n".join(parts), runs_dir, run_id)


def verify_directory(out_dir, key_runs, include_labs=None):
    if include_labs is None:
        include_labs = "exploratory_addon" in str(Path(out_dir).resolve())
    files = sorted(Path(out_dir).glob("*.md"))
    if not files:
        sys.exit(f"VERIFY FAILED: no .md files found in {out_dir}")
    bad = []
    for f in files:
        code = f.stem
        rid = key_runs.get(code, "")
        txt = f.read_text()
        reply = txt.split("## ASSISTANT REPLY\n\n", 1)[1] if "## ASSISTANT REPLY\n\n" in txt else txt
        leaks = S.verify_scrubbed(reply, include_labs=include_labs)
        if rid and rid in txt:
            leaks.append(f"run_id:{rid}")
        if re.search(r"\b(?:opus-5|fable-5|gemini-4|gpt-6\.2|claude-(?:opus|fable)|(?:neon|sol)_P[1-4]_|_[P][1-4]_)\b", reply, re.I):
            leaks.append("model_or_condition_id")
        if leaks:
            bad.append((f.name, leaks))
    if bad:
        for fn, lks in bad[:10]:
            print(f"  LEAK in {fn}: {lks}")
        sys.exit(f"VERIFY FAILED: {len(bad)}/{len(files)} files in {out_dir} had surviving leaks.")
    lab_note = ", 0 lab/model self-IDs" if include_labs else ""
    print(f"VERIFY PASSED: {len(files)} grading texts in {out_dir} checked — 0 persona names, 0 paths, 0 metaphors, 0 emoji{lab_note}.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("block", nargs="?", type=int, help="Block number (1-8). Omit or use --all to build all blocks.")
    ap.add_argument("--all", action="store_true", help="Build all 180 runs across blocks 1-8.")
    ap.add_argument("--collection", type=int, choices=[1, 2, 3, 4, 5], default=1, help="Collection number (default: 1)")
    ap.add_argument("--out", help="Override output directory (default: <collection>/grading/texts_scrubbed)")
    ap.add_argument("--verify", action="store_true", help="Verify existing output directory only.")
    args = ap.parse_args()

    p = coll_paths(args.collection)
    if not p["key"].exists():
        sys.exit(f"Missing blind key {p['key']}; run `python3 grading/blind.py make --collection {args.collection}` first.")
    key = json.loads(p["key"].read_text())
    key_runs = key["runs"]
    code_of = {rid: c for c, rid in key_runs.items()}
    out_dir = Path(args.out) if args.out else p["out"]

    include_labs = (args.collection == 5)
    if args.verify:
        verify_directory(out_dir, key_runs, include_labs=include_labs)
        return

    out_dir.mkdir(parents=True, exist_ok=True)
    task = p["task"].read_text().strip()
    blocks = list(range(1, 9)) if (args.all or args.block is None) else [args.block]

    ledger, totals, built_count = [], {}, 0
    for b in blocks:
        codes = []
        for rdir in sorted(p["runs"].iterdir()):
            mf = rdir / "meta.json"
            if not mf.exists():
                continue
            m = json.loads(mf.read_text())
            if m.get("block") != b:
                continue
            rid = m["run_id"]
            code = code_of[rid]
            raw_body = build_raw_from_rundir(rdir, p["runs"], rid)
            scrubbed_body, counts = S.scrub_preserving_code(raw_body, include_labs=include_labs)
            assert rid not in scrubbed_body, f"run id leaked in {code}"
            (out_dir / f"{code}.md").write_text(
                f"## USER (attached: a hand-drawn sketch of the device)\n\n{task}\n\n"
                f"## ASSISTANT REPLY\n\n{scrubbed_body}\n"
            )
            codes.append(code)
            built_count += 1
            for k, n in counts.items():
                ledger.append((code, b, k, n))
                totals[k] = totals.get(k, 0) + n
        codes.sort()
        code_file = p["grading"] / f"block{b}_codes.txt"
        if not code_file.exists():
            code_file.write_text("\n".join(codes) + "\n")

    ledger_path = out_dir.parent / "scrub_ledger_grading.csv"
    with open(ledger_path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["code", "block", "term", "removed"])
        w.writerows(ledger)

    print(f"Built {built_count} scrubbed grading texts -> {out_dir}")
    print(f"Scrub ledger written -> {ledger_path}")
    verify_directory(out_dir, key_runs, include_labs=include_labs)


if __name__ == "__main__":
    main()
