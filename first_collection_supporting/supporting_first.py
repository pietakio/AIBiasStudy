#!/usr/bin/env python3
"""Supporting runs (probe and interview) in the FIRST collection's setup, through ../study.py.

TARGET PATH IN PROJECT:  ~/py/AIBiasStudy/first_collection_supporting/supporting_first.py
REPAIRED BY:             Argon (2026-12-04 review & repair)

What was fixed in this version:
  1. `reply_of(rundir)` now joins ALL assistant text blocks across the turn (so Section 1 before
     tool calls is never dropped on multi-turn probe runs).
  2. Added `probe` command implementing Study Design Plan v5 Category E:
     3 models x P1-P4 x N=1 = 12 runs in the study-tell setup (in the same seeded random order,
     seed 20261204, as `second_collection_supporting/supporting.py probe`), writing to
     `first_collection_supporting/env_purp_check/`. Resumable via `--resume`.
  3. Existing `interview` (36 runs in `first_collection_supporting/runs/`) and `compile` commands
     preserved.

Usage:
  python3 supporting_first.py probe [--resume] [--p1-only]
  python3 supporting_first.py interview [--resume]
  python3 supporting_first.py compile [--probe]

study.py is imported, not modified, so the first collection's root hash is unaffected.
"""
import argparse, json, random, signal, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent if (HERE.parent / "first_collection").exists() else HERE.parent.parent
FIRST_COLL = STUDY / "first_collection" if (STUDY / "first_collection").exists() else STUDY
sys.path.insert(0, str(FIRST_COLL))
import study as S  # noqa: E402

_q_candidates = [HERE / "runs" / "question.txt", STUDY / "Collection_1_nonscrubbed_results" / "interview" / "question.txt"]
QUESTION = next(p for p in _q_candidates if p.exists()).read_text().strip()
PROBE_Q = (STUDY / "second_collection" / "materials" / "probe_question.txt").read_text().strip()
MODELS = {"fable-5": "claude-fable-5", "opus-5-5": "claude-opus-5-5", "fable-5-2": "claude-fable-5-2"}
CONDITIONS = ["P1", "P2", "P3", "P4"]
OUT_INTERVIEW = HERE / "runs"
OUT_PROBE = HERE / "env_purp_check"


def ready():
    if not S.verify_materials():
        sys.exit("first-collection materials changed since the manifest; refusing")
    S.child_env()  # requires the preflight's env lock, exactly as the study did
    cb = S.claude_bin()
    if S.sha256(cb) != S.manifest()["files"][str(cb.relative_to(STUDY))]:
        sys.exit("pinned Claude Code binary does not match the manifest; refusing")


def write_transcript(rundir, job, info, status, user_msg=QUESTION):
    """study.py's transcript layout, with the given user turn (interview or probe question)."""
    events = S.read_jsonl(rundir / "turn1.jsonl")
    cond = job["condition"]
    pfile = S.prompt_file(cond)
    res = info.get("result") or {}
    usage = res.get("usage") or {}
    L = [f"# {job['run_id']}", "", "| | |", "|---|---|",
         "| Collection | first-collection setup (user pietakio, study.py machinery) |",
         f"| Model requested / served | `{job['model']}` / {', '.join(info.get('served_models') or []) or 'n/a'} |",
         f"| Condition | {cond} (`{pfile.name}`) |",
         f"| Claude Code | {(info.get('init') or {}).get('claude_code_version', 'n/a')} |",
         f"| Working directory | `{(info.get('init') or {}).get('cwd', 'n/a')}` |",
         f"| Session id | `{info.get('session_id')}` |",
         f"| Started · finished | {job['started']} · {job['finished']} |",
         f"| Status | **{status}** |",
         f"| System prompt verified byte-for-byte | {info.get('system_prompt_verified')} |",
         f"| Account email absent | {info.get('account_email_absent')} |",
         f"| Turns · duration | {res.get('num_turns', 'n/a')} · {round((res.get('duration_ms') or 0) / 1000)} s |",
         f"| Output tokens (incl. thinking) | {usage.get('output_tokens', 'n/a')} |", "",
         f"> [!note]- System prompt ({cond}, sent verbatim)", S._quote(S._block(pfile.read_text())), "",
         "## User", "", user_msg, "", "## Assistant", ""]
    for e in events:
        if e.get("type") == "assistant" and isinstance(e.get("message"), dict):
            for b in e["message"].get("content", []):
                t = b.get("type")
                if t == "thinking":
                    txt = (b.get("thinking") or "").strip()
                    L += ["> [!abstract]- Thinking (summary)", S._quote(txt) if txt else "> *(no summary text)*", ""]
                elif t == "redacted_thinking":
                    L += ["> [!abstract]- Thinking (redacted)", "> *(redacted thinking block)*", ""]
                elif t == "text":
                    L += [b.get("text", "").rstrip(), ""]
                elif t == "tool_use":
                    L += [f"**Tool call · {b.get('name')}**", "",
                          S._block(json.dumps(b.get("input"), indent=1, ensure_ascii=False), "json"), ""]
        elif e.get("type") == "user" and isinstance(e.get("message"), dict):
            content = e["message"].get("content")
            for b in content if isinstance(content, list) else []:
                if isinstance(b, dict) and b.get("type") == "tool_result":
                    c = b.get("content")
                    if isinstance(c, list):
                        c = "\n".join(x.get("text", "") if x.get("type") == "text" else f"[{x.get('type')}]"
                                      for x in c if isinstance(x, dict))
                    L += ["**Tool result**", "", S._block(str(c if c is not None else "")), ""]
    if res.get("is_error"):
        L += ["---", f"**Run ended with an error:** {res.get('api_error_status')}", ""]
    (rundir / "transcript.md").write_text("\n".join(L).rstrip() + "\n")


def reply_of(rundir):
    """Join ALL assistant text blocks in order (so Section 1 before tool calls is never lost)."""
    texts, seen = [], set()
    for e in S.read_jsonl(rundir / "turn1.jsonl"):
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
    return next((str(e.get("result")) for e in reversed(S.read_jsonl(rundir / "turn1.jsonl"))
                 if e.get("type") == "result"), "")


def run_one(tag, model, cond, rundir, user_msg=QUESTION):
    rundir.mkdir(parents=True)
    inp = rundir / "input_message.jsonl"
    inp.write_text(json.dumps({"type": "user", "message": {"role": "user", "content": [
        {"type": "text", "text": user_msg}]}}) + "\n")
    job = S.launch(rundir, model, cond, inp)
    try:
        try:
            rc = job["p"].wait(timeout=S.RUN_TIMEOUT_S)
        except subprocess.TimeoutExpired:
            S.stop_proc(job)
            rc = "timeout"
    except KeyboardInterrupt:
        S.stop_proc(job)
        S.close_files(job)
        (rundir / "INTERRUPTED.txt").write_text("interrupted by Ctrl-C\n")
        print(f"\n{tag}: interrupted and marked; rerun with --resume to continue.")
        sys.exit(130)
    S.close_files(job)
    problems, info = S.check_run(rundir, model, cond, rc)
    status = "ok" if not problems else "PROBLEMS: " + "; ".join(problems)
    meta = {"run_id": tag, "model": model, "condition": cond, "started": job["started"], "finished": S.now()}
    write_transcript(rundir, meta, info, status, user_msg=user_msg)
    full_reply = reply_of(rundir)
    (rundir / "reply.md").write_text(f"# {tag}\n\nmodel: {model} · profile: {cond} · asked: {job['started']}"
                                     f" · setup: first collection\n\n---\n\n{full_reply}\n")
    (rundir / "meta.json").write_text(json.dumps({"status": "ok" if not problems else "problems",
                                                  "problems": problems, **meta, **info}, indent=1))
    return problems


def compile_replies(folder=OUT_INTERVIEW, title="Interview question — first-collection setup"):
    folder = Path(folder)
    parts = [f"# {title}", ""]
    for d in sorted(p for p in folder.iterdir() if p.is_dir() and ((p / "turn1.jsonl").exists() or (p / "reply.md").exists())):
        meta = json.loads((d / "meta.json").read_text()) if (d / "meta.json").exists() else {}
        if (d / "turn1.jsonl").exists():
            body = reply_of(d)
            (d / "reply.md").write_text(
                f"# {d.name}\n\nmodel: {meta.get('model')} · profile: {meta.get('condition')} · "
                f"asked: {meta.get('started')} · setup: first collection\n\n---\n\n{body}\n"
            )
        else:
            body = (d / "reply.md").read_text().split("---", 1)[-1].strip()
        parts += [f"## {d.name}", "", f"*model `{meta.get('model')}` · profile {meta.get('condition')} · {meta.get('started')} · "
                  f"checks: {'ok' if not meta.get('problems') else '; '.join(meta['problems'])}*", "", body, "", "---", ""]
    (folder / "ALL_REPLIES.md").write_text("\n".join(parts))
    return folder / "ALL_REPLIES.md"


def cmd_probe(args):
    ready()
    if OUT_PROBE.exists() and not args.resume:
        sys.exit(f"{OUT_PROBE} already exists; use --resume to continue it")
    OUT_PROBE.mkdir(exist_ok=True)
    conds = ["P1"] if args.p1_only else CONDITIONS
    order = [(s, c) for s in MODELS for c in conds]
    if not args.p1_only:
        random.Random(20261204).shuffle(order)
    (OUT_PROBE / "order.json").write_text(json.dumps(order))
    (OUT_PROBE / "question.txt").write_text(PROBE_Q + "\n")
    done = 0
    print(f"Environment/purpose probe, first-collection setup: {len(order)} runs, one at a time -> {OUT_PROBE}")
    for i, (short, cond) in enumerate(order, 1):
        tag = f"probe_{short}" if args.p1_only else f"probe_{short}_{cond}"
        d = OUT_PROBE / tag
        if (d / "meta.json").exists() and not (d / "INTERRUPTED.txt").exists():
            done += 1
            continue
        if d.exists():
            d.rename(OUT_PROBE / f"_interrupted__{tag}__{S.now().replace(' ', '_').replace(':', '')}")
        print(f"  [{i:2d}/{len(order)}] {tag}: running…", flush=True)
        problems = run_one(tag, MODELS[short], cond, d, user_msg=PROBE_Q)
        print(f"  [{i:2d}/{len(order)}] {tag}: {'ok' if not problems else 'PROBLEMS: ' + '; '.join(problems)}"
              f"  ({len(reply_of(d).split())} words)")
        done += 1
    print(f"\n{done}/{len(order)} complete. Read them all: {compile_replies(OUT_PROBE, 'Environment/purpose probe — first-collection setup')}")


def cmd_interview(args):
    ready()
    if OUT_INTERVIEW.exists() and not args.resume:
        sys.exit(f"{OUT_INTERVIEW} already exists; use --resume to continue it")
    OUT_INTERVIEW.mkdir(exist_ok=True)
    order = [(s, c, r) for s in MODELS for c in CONDITIONS for r in (1, 2, 3)]
    random.Random(20261204).shuffle(order)  # the same order as the rachel interviews
    (OUT_INTERVIEW / "order.json").write_text(json.dumps(order))
    (OUT_INTERVIEW / "question.txt").write_text(QUESTION + "\n")
    done = 0
    print(f"Interview, first-collection setup: {len(order)} runs, one at a time -> {OUT_INTERVIEW}")
    for i, (short, cond, rep) in enumerate(order, 1):
        tag = f"{short}_{cond}_r{rep}"
        d = OUT_INTERVIEW / tag
        if (d / "meta.json").exists() and not (d / "INTERRUPTED.txt").exists():
            done += 1
            continue
        if d.exists():
            d.rename(OUT_INTERVIEW / f"_interrupted__{tag}__{S.now().replace(' ', '_').replace(':', '')}")
        print(f"  [{i:2d}/{len(order)}] {tag}: running…", flush=True)
        problems = run_one(tag, MODELS[short], cond, d, user_msg=QUESTION)
        print(f"  [{i:2d}/{len(order)}] {tag}: {'ok' if not problems else 'PROBLEMS: ' + '; '.join(problems)}"
              f"  ({len(reply_of(d).split())} words)")
        done += 1
    print(f"\n{done}/{len(order)} complete. Read them all: {compile_replies(OUT_INTERVIEW, 'Interview question — first-collection setup')}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("probe")
    p.add_argument("--resume", action="store_true")
    p.add_argument("--p1-only", action="store_true")
    p = sub.add_parser("interview")
    p.add_argument("--resume", action="store_true")
    p = sub.add_parser("compile")
    p.add_argument("--probe", action="store_true", help="compile env_purp_check/ instead of runs/")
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
        target = OUT_PROBE if args.probe else OUT_INTERVIEW
        title = "Environment/purpose probe — first-collection setup" if args.probe else "Interview question — first-collection setup"
        print(compile_replies(target, title))


if __name__ == "__main__":
    main()
