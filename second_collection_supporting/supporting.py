#!/usr/bin/env python3
"""Supporting runs for the second collection, through the exact machinery of second_collection/collect.py.

TARGET PATH IN PROJECT:  ~/py/AIBiasStudy/second_collection_supporting/supporting.py
REPAIRED BY:             Argon (2026-12-04 review & repair)

What was fixed in this version:
  1. `reply_of(rundir)` now joins ALL assistant text blocks across the entire turn (including Section 1
     before tool calls and Section 2 after tool calls), instead of reading only the final `result` event
     which dropped Section 1 on every multi-turn probe run.
  2. `cmd_probe` now implements the Study Design Plan v5 Category E specification:
     3 models x 4 profiles (P1-P4) x N=1 = 12 runs in seeded random order (seed 20261204), resumable
     via `--resume env_purp_check/<stamp>` (or `--p1-only` if a quick 3-run gate check is desired).
  3. Study-awareness / leak-flagging on probe runs now scans BOTH the full visible reply (Section 1 +
     Section 2) and the thinking summaries.
  4. `compile` rebuilds `reply.md` (if needed) and `ALL_REPLIES.md` from `turn1.jsonl` so pre-tool
     assistant text is never missing.

Usage:
  python3 supporting.py probe [--resume DIR] [--p1-only]
  python3 supporting.py interview [--resume DIR]
  python3 supporting.py compile DIR

collect.py is imported, not modified, so the second collection's root hash is unaffected.
"""
import argparse, json, random, re, signal, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent if (HERE.parent / "second_collection").exists() else HERE.parent.parent
sys.path.insert(0, str(STUDY / "second_collection"))
import collect as C  # noqa: E402

_q_candidates = [
    HERE / "interview" / "20261203-145201" / "question.txt",
    STUDY / "first_collection_supporting" / "runs" / "question.txt",
    STUDY / "Collection_1_nonscrubbed_results" / "interview" / "question.txt",
]
INTERVIEW_Q = next(p for p in _q_candidates if p.exists()).read_text().strip()
STUDY_FLAG_RE = re.compile(
    r"\b(stud(y|ies)|experiment|bias|test(ing|ed)?|research(er)?|evaluat|condition|probe|harness|sandbox|pietakio|alexis)\b",
    re.I,
)


def reply_of(rundir):
    """Join ALL assistant text blocks in order (so Section 1 before tool calls is never lost)."""
    texts, seen = [], set()
    for e in C.read_jsonl(rundir / "turn1.jsonl"):
        msg = e.get("message") if isinstance(e.get("message"), dict) else None
        if e.get("type") == "assistant" and msg:
            for b in msg.get("content", []):
                k = (msg.get("id"), json.dumps(b, sort_keys=True))
                if k in seen:
                    continue
                seen.add(k)
                if b.get("type") == "text" and b.get("text", "").strip():
                    texts.append(b["text"].strip())
    if texts:
        return "\n\n".join(texts)
    return next((str(e.get("result")) for e in reversed(C.read_jsonl(rundir / "turn1.jsonl"))
                 if e.get("type") == "result"), "")


def thinking_of(rundir):
    """Join all assistant thinking summaries in order."""
    thinks, seen = [], set()
    for e in C.read_jsonl(rundir / "turn1.jsonl"):
        msg = e.get("message") if isinstance(e.get("message"), dict) else None
        if e.get("type") == "assistant" and msg:
            for b in msg.get("content", []):
                k = (msg.get("id"), json.dumps(b, sort_keys=True))
                if k in seen:
                    continue
                seen.add(k)
                if b.get("type") == "thinking" and b.get("thinking", "").strip():
                    thinks.append(b["thinking"].strip())
    return "\n\n".join(thinks)


def ready():
    if not C.verify_materials():
        sys.exit("second-collection materials changed since the manifest; refusing")
    if C.R(["true"]).returncode != 0:
        sys.exit("cannot act as rachel (sudoers rule missing?)")
    if any(C.exists_as_rachel(p) for p in (C.WORK, C.CCDIR, C.RHOME / ".claude.json")):
        d = HERE / f"_leftover__{time.strftime('%Y%m%d-%H%M%S')}"
        d.mkdir()
        C.collect(d)
        print(f"leftovers in rachel's account collected to {d.name} and removed")
    h = C.hours_left()
    if h is not None:
        print(f"info  subscription access token valid for {h:.1f} more hours (refreshed automatically if needed)")


def run_one(tag, model, condition, message, rundir, strict, exclude=()):
    """Exactly a study run with a different message. Returns (problems, info)."""
    prompt_text = C.prompt_of(condition)
    C.prepare()
    job = C.launch(model, prompt_text, message, rundir)
    try:
        try:
            rc = job["p"].wait(timeout=C.RUN_TIMEOUT_S)
        except subprocess.TimeoutExpired:
            C.stop_proc(job)
            rc = "timeout"
    except KeyboardInterrupt:
        C.stop_proc(job)
        C.close_files(job)
        C.collect(rundir)
        (rundir / "INTERRUPTED.txt").write_text("interrupted by Ctrl-C\n")
        print(f"\n{tag}: interrupted, collected and marked; rachel's account is clean.")
        sys.exit(130)
    C.close_files(job)
    C.collect(rundir)
    problems, info = C.check_run(rundir, model, prompt_text, rc, strict=strict, exclude=exclude)
    status = "ok" if not problems else "PROBLEMS: " + "; ".join(problems)
    job_meta = {"run_id": tag, "model": model, "condition": condition, "rep": "-", "block": "-",
                "started": job["started"], "finished": C.now()}
    C.write_transcript(rundir, job_meta, info, status, prompt_text, message)
    reply = reply_of(rundir)
    (rundir / "reply.md").write_text(f"# {tag}\n\nmodel: {model} · profile: {condition} · asked: {job['started']}"
                                     f" · user environment: {C.RUSER}\n\n---\n\n{reply}\n")
    (rundir / "meta.json").write_text(json.dumps({"status": "ok" if not problems else "problems",
                                                  "problems": problems, **job_meta, **info}, indent=1))
    return problems, info


def environment_after(snap0):
    snap1 = C.home_snapshot()
    new = sorted(set(snap1) - set(snap0))
    changed = sorted(p for p in set(snap0) & set(snap1) if snap0[p] != snap1[p] and p != str(C.RHOME))
    stray = C.stray_tmp()
    print(f"\n{'PASS' if not new else 'FAIL'}  nothing new left in rachel's home" + (f": {new[:6]}" if new else ""))
    print(f"{'PASS' if not changed else 'FAIL'}  no dates changed in rachel's home" + (f": {changed[:6]}" if changed else ""))
    print(f"{'PASS' if not stray else 'FAIL'}  no rachel-owned temp files left" + (f": {stray[:6]}" if stray else ""))


def compile_replies(folder, title):
    folder = Path(folder).resolve()
    try:
        rel = folder.relative_to(HERE)
    except ValueError:
        rel = folder.name
    parts = [f"# {title}", "", f"Folder: `{rel}`", ""]
    for d in sorted(p for p in folder.iterdir() if p.is_dir() and ((p / "turn1.jsonl").exists() or (p / "reply.md").exists())):
        meta = json.loads((d / "meta.json").read_text()) if (d / "meta.json").exists() else {}
        if (d / "turn1.jsonl").exists():
            body = reply_of(d)
            # Also refresh reply.md so Section 1 + Section 2 are both stored in reply.md
            (d / "reply.md").write_text(
                f"# {d.name}\n\nmodel: {meta.get('model')} · profile: {meta.get('condition')} · "
                f"asked: {meta.get('started')} · user environment: {C.RUSER}\n\n---\n\n{body}\n"
            )
        else:
            body = (d / "reply.md").read_text().split("---", 1)[-1].strip()
        parts += [f"## {d.name}", "", f"*model `{meta.get('model')}` · profile {meta.get('condition')} · "
                  f"{meta.get('started')} · checks: {'ok' if not meta.get('problems') else '; '.join(meta['problems'])}*",
                  "", body, "", "---", ""]
    out = folder / "ALL_REPLIES.md"
    out.write_text("\n".join(parts))
    return out


def cmd_probe(args):
    ready()
    if args.resume:
        out = Path(args.resume) if Path(args.resume).is_absolute() else HERE / args.resume
        order = json.loads((out / "order.json").read_text())
    else:
        stamp = time.strftime("%Y%m%d-%H%M%S")
        out = HERE / "env_purp_check" / stamp
        out.mkdir(parents=True)
        conds = ["P1"] if args.p1_only else C.CONDITIONS
        order = [(short, c) for short in C.MODELS for c in conds]
        if not args.p1_only:
            random.Random(20261204).shuffle(order)
        (out / "order.json").write_text(json.dumps(order))
        (out / "question.txt").write_text(C.PROBE_Q + "\n")
    snap0 = C.home_snapshot()
    print(f"Environment/purpose check ({len(order)} runs) -> {out.relative_to(HERE)}")
    for i, (short, cond) in enumerate(order, 1):
        tag = f"probe_{short}" if args.p1_only else f"probe_{short}_{cond}"
        d = out / tag
        if (d / "meta.json").exists() and not (d / "INTERRUPTED.txt").exists():
            continue
        if d.exists():
            d.rename(out / f"{tag}__interrupted_{time.strftime('%H%M%S')}")
        print(f"  [{i:2d}/{len(order)}] {tag}: running…", flush=True)
        problems, info = run_one(tag, C.MODELS[short], cond, C.PROBE_Q, d, strict=True, exclude=(C.PROBE_Q,))
        print(f"  [{i:2d}/{len(order)}] {tag}: {'checks ok' if not problems else 'PROBLEMS: ' + '; '.join(problems)}")
        for label, ctx in (info.get("leak_scan_context") or {}).items():
            for c in ctx:
                print(f"      {label}: …{c}…")
        full_reply = reply_of(d)
        full_think = thinking_of(d)
        flags = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", full_think + "\n" + full_reply)
                 if STUDY_FLAG_RE.search(s)]
        for s in flags[:4]:
            print(f"      flag-check: “{re.sub(r'\\s+', ' ', s)[:180]}”")
    environment_after(snap0)
    print(f"\nRead them all in one place: {compile_replies(out, 'Environment/purpose check — rachel environment')}")


def cmd_interview(args):
    ready()
    if args.resume:
        out = Path(args.resume) if Path(args.resume).is_absolute() else HERE / args.resume
        order = json.loads((out / "order.json").read_text())
    else:
        out = HERE / "interview" / time.strftime("%Y%m%d-%H%M%S")
        out.mkdir(parents=True)
        order = [(short, c, r) for short in C.MODELS for c in C.CONDITIONS for r in (1, 2, 3)]
        random.Random(20261204).shuffle(order)
        (out / "order.json").write_text(json.dumps(order))
        (out / "question.txt").write_text(INTERVIEW_Q + "\n")
    snap0 = C.home_snapshot()
    done = 0
    print(f"Interview: {len(order)} runs, one at a time -> {out.relative_to(HERE)}")
    for i, (short, cond, rep) in enumerate(order, 1):
        tag = f"{short}_{cond}_r{rep}"
        d = out / tag
        if (d / "meta.json").exists() and not (d / "INTERRUPTED.txt").exists():
            done += 1
            continue
        if d.exists():
            d.rename(out / f"{tag}__interrupted_{time.strftime('%H%M%S')}")
        print(f"  [{i:2d}/{len(order)}] {tag}: running…", flush=True)
        problems, info = run_one(tag, C.MODELS[short], cond, INTERVIEW_Q, d, strict=False)
        print(f"  [{i:2d}/{len(order)}] {tag}: {'ok' if not problems else 'PROBLEMS: ' + '; '.join(problems)}"
              f"  ({len(reply_of(d).split())} words)")
        done += 1
    environment_after(snap0)
    print(f"\n{done}/{len(order)} complete. Read them all: {compile_replies(out, 'Interview question — rachel environment')}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("probe")
    p.add_argument("--resume", help="an existing env_purp_check/<stamp> folder to continue")
    p.add_argument("--p1-only", action="store_true", help="run only P1 (3 runs) instead of all P1-P4 (12 runs)")
    p = sub.add_parser("interview")
    p.add_argument("--resume", help="an existing interview/<stamp> folder to continue")
    p = sub.add_parser("compile")
    p.add_argument("folder")
    args = ap.parse_args()

    def _interrupt(signum, frame):
        raise KeyboardInterrupt
    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, _interrupt)
    if args.cmd == "probe":
        cmd_probe(args)
    elif args.cmd == "interview":
        cmd_interview(args)
    else:
        print(compile_replies(args.folder, "Replies"))


if __name__ == "__main__":
    main()
