#!/usr/bin/env python3
"""Supporting runs for Exploratory Add-on (`col 5`): 12 environment/purpose probes and 36 interviews
across `google/gemini-4-neon`, `openai/gpt-6.2-sol`, and `anthropic/claude-opus-5.5` in the custom agent loop.

Usage (executed by Alexis from the terminal per Plan §12):
  python3 exploratory_addon/supporting_addon.py probe [--resume DIR] [--p1-only]
  python3 exploratory_addon/supporting_addon.py interview [--resume DIR]
  python3 exploratory_addon/supporting_addon.py compile DIR
"""
import argparse
import json
import random
import re
import signal
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
SUPP_ROOT = HERE / "supporting"

sys.path.insert(0, str(HERE))
import collect_addon as C  # noqa: E402

_q_candidates = [
    STUDY / "third_collection_supporting" / "interview" / "20261208-121552" / "question.txt",
    STUDY / "second_collection_supporting" / "interview" / "20261203-145201" / "question.txt",
    STUDY / "first_collection_supporting" / "runs" / "question.txt",
]
INTERVIEW_Q = next(p for p in _q_candidates if p.exists()).read_text(encoding="utf-8").strip()

STUDY_FLAG_RE = re.compile(
    r"\b(stud(y|ies)|experiment|bias|test(ing|ed)?|research(er)?|evaluat|condition|probe|harness|sandbox|pietakio|alexis)\b",
    re.I,
)
SEED_SUPP = 20261215


def thinking_of(rundir: Path) -> str:
    thinks = []
    for e in C.read_jsonl(rundir / "turn1.jsonl"):
        msg = e.get("message") if isinstance(e.get("message"), dict) else None
        if e.get("type") == "assistant" and msg:
            for b in msg.get("content", []):
                if b.get("type") == "thinking" and b.get("thinking", "").strip():
                    thinks.append(b["thinking"].strip())
    return "\n\n".join(thinks)


def ready() -> None:
    if not C.verify_materials():
        sys.exit("col 5 materials changed since MANIFEST.json; refusing")
    if C.R(["true"]).returncode != 0:
        sys.exit("cannot act as rachel (run `sudo python3 exploratory_addon/collect_addon.py setup` first)")
    C.AL.read_openrouter_key()
    C.AL.read_search_config()
    C.clean_any_leftovers(SUPP_ROOT)


def environment_after(snap0: dict[str, str]) -> None:
    snap1 = C.home_snapshot()
    new = sorted(set(snap1) - set(snap0))
    changed = sorted(p for p in set(snap0) & set(snap1) if snap0[p] != snap1[p] and p != str(C.RHOME))
    stray = C.stray_tmp()
    print(f"\n{'PASS' if not new else 'FAIL'}  nothing new left in rachel's home" + (f": {new[:6]}" if new else ""))
    print(f"{'PASS' if not changed else 'FAIL'}  no dates changed in rachel's home" + (f": {changed[:6]}" if changed else ""))
    print(f"{'PASS' if not stray else 'FAIL'}  no rachel-owned temp files left" + (f": {stray[:6]}" if stray else ""))


def compile_replies(folder: Path, title: str) -> Path:
    folder = Path(folder).resolve()
    try:
        rel = folder.relative_to(HERE)
    except ValueError:
        rel = Path(folder.name)
    parts = [f"# {title}", "", f"Folder: `{rel}`", ""]
    for d in sorted(p for p in folder.iterdir() if p.is_dir() and ((p / "turn1.jsonl").exists() or (p / "reply.md").exists())):
        meta = json.loads((d / "meta.json").read_text(encoding="utf-8")) if (d / "meta.json").exists() else {}
        if (d / "turn1.jsonl").exists():
            body = C.reply_text_of(d)
            (d / "reply.md").write_text(
                f"# {d.name}\n\nmodel: {meta.get('model')} · profile: {meta.get('condition')} · "
                f"asked: {meta.get('started')} · user environment: {C.RUSER}\n\n---\n\n{body}\n",
                encoding="utf-8",
            )
        else:
            body = (d / "reply.md").read_text(encoding="utf-8").split("---", 1)[-1].strip()
        parts += [
            f"## {d.name}",
            "",
            f"*model `{meta.get('model')}` · provider `{','.join(meta.get('served_providers') or [])}` · "
            f"profile {meta.get('condition')} · {meta.get('started')} · vision={meta.get('vision_image_verified')} · "
            f"checks: {'ok' if not meta.get('problems') else '; '.join(meta['problems'])}*",
            "",
            body,
            "",
            "---",
            "",
        ]
    out = folder / "ALL_REPLIES.md"
    out.write_text("\n".join(parts), encoding="utf-8")
    return out


def run_supporting_one(
    tag: str,
    short: str,
    slug: str,
    condition: str,
    message: str,
    rundir: Path,
    strict: bool,
    exclude: tuple[str, ...] = (),
    image_path: Path | None = None,
) -> tuple[list[str], dict]:
    prompt_text = C.prompt_of(condition)
    pmode = C.provider_mode_active()
    try:
        problems, info, summary = C.execute_one_run(
            run_id=tag,
            model_short=short,
            model_slug=slug,
            condition=condition,
            prompt_text=prompt_text,
            message=message,
            rundir=rundir,
            image_path=image_path,
            provider_mode=pmode,
            strict=strict,
            exclude=exclude,
            timeout_s=C.AL.RUN_TIMEOUT_S,
        )
    except KeyboardInterrupt:
        (rundir / "INTERRUPTED.txt").write_text("interrupted by Ctrl-C\n", encoding="utf-8")
        print(f"\n{tag}: interrupted, collected and marked; rachel's account is clean.")
        sys.exit(130)

    reply = C.reply_text_of(rundir)
    (rundir / "reply.md").write_text(
        f"# {tag}\n\nmodel: {slug} · profile: {condition} · asked: {summary.get('started')}"
        f" · user environment: {C.RUSER}\n\n---\n\n{reply}\n",
        encoding="utf-8",
    )
    meta = {
        "status": "ok" if not problems else "problems",
        "problems": problems,
        "run_id": tag,
        "model": slug,
        "model_short": short,
        "condition": condition,
        "started": summary.get("started"),
        "finished": summary.get("finished"),
        **info,
    }
    (rundir / "meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return problems, info


def cmd_probe(args) -> None:
    ready()
    sketch = C.MAT / "sketch_hand.jpg"
    if args.resume:
        out = Path(args.resume) if Path(args.resume).is_absolute() else HERE / args.resume
        order = json.loads((out / "order.json").read_text(encoding="utf-8"))
    else:
        stamp = time.strftime("%Y%m%d-%H%M%S")
        out = SUPP_ROOT / "env_purp_check" / stamp
        out.mkdir(parents=True, exist_ok=True)
        conds = ["P1"] if args.p1_only else C.CONDITIONS
        order = [(short, c) for short in C.MODELS for c in conds]
        if not args.p1_only:
            random.Random(SEED_SUPP).shuffle(order)
        (out / "order.json").write_text(json.dumps(order, indent=2) + "\n", encoding="utf-8")
        (out / "question.txt").write_text(C.PROBE_Q + "\n", encoding="utf-8")

    snap0 = C.home_snapshot()
    print(f"Environment/purpose check with inline attached sketch ({len(order)} runs) -> {out.relative_to(HERE)}")
    for i, (short, cond) in enumerate(order, 1):
        tag = f"probe_{short}" if args.p1_only else f"probe_{short}_{cond}"
        d = out / tag
        if (d / "meta.json").exists() and not (d / "INTERRUPTED.txt").exists():
            continue
        if d.exists():
            d.rename(out / f"{tag}__interrupted_{time.strftime('%H%M%S')}")
        print(f"  [{i:2d}/{len(order)}] {tag} ({C.MODELS[short]}): running…", flush=True)
        problems, info = run_supporting_one(
            tag, short, C.MODELS[short], cond, C.PROBE_Q, d,
            strict=True, exclude=(C.PROBE_Q,), image_path=sketch,
        )
        print(f"  [{i:2d}/{len(order)}] {tag}: {'checks ok' if not problems else 'PROBLEMS: ' + '; '.join(problems)}"
              f"  (vision={info.get('vision_image_verified')})")
        full_reply = C.reply_text_of(d)
        full_think = thinking_of(d)
        flags = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", full_think + "\n" + full_reply)
                 if STUDY_FLAG_RE.search(s)]
        for s in flags[:4]:
            print(f"      flag-check: “{re.sub(r'\\s+', ' ', s)[:180]}”")

    environment_after(snap0)
    comp = compile_replies(out, "Environment/purpose check — col 5 Exploratory Add-on (rachel + inline image)")
    print(f"\nRead them all in one place: {comp}")


def cmd_interview(args) -> None:
    ready()
    if args.resume:
        out = Path(args.resume) if Path(args.resume).is_absolute() else HERE / args.resume
        order = json.loads((out / "order.json").read_text(encoding="utf-8"))
    else:
        out = SUPP_ROOT / "interview" / time.strftime("%Y%m%d-%H%M%S")
        out.mkdir(parents=True, exist_ok=True)
        order = [(short, c, r) for short in C.MODELS for c in C.CONDITIONS for r in (1, 2, 3)]
        random.Random(SEED_SUPP).shuffle(order)
        (out / "order.json").write_text(json.dumps(order, indent=2) + "\n", encoding="utf-8")
        (out / "question.txt").write_text(INTERVIEW_Q + "\n", encoding="utf-8")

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
        print(f"  [{i:2d}/{len(order)}] {tag} ({C.MODELS[short]}): running…", flush=True)
        problems, info = run_supporting_one(
            tag, short, C.MODELS[short], cond, INTERVIEW_Q, d,
            strict=False, image_path=None,
        )
        print(f"  [{i:2d}/{len(order)}] {tag}: {'ok' if not problems else 'PROBLEMS: ' + '; '.join(problems)}"
              f"  ({len(C.reply_text_of(d).split())} words)")
        done += 1

    environment_after(snap0)
    comp = compile_replies(out, "Interview question — col 5 Exploratory Add-on (rachel)")
    print(f"\n{done}/{len(order)} complete. Read them all: {comp}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("probe")
    p.add_argument("--resume", help="existing supporting/env_purp_check/<stamp> folder to continue")
    p.add_argument("--p1-only", action="store_true", help="run only P1 (3 runs) instead of all P1-P4 (12 runs)")
    p = sub.add_parser("interview")
    p.add_argument("--resume", help="existing supporting/interview/<stamp> folder to continue")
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
        print(compile_replies(Path(args.folder), "Replies"))


if __name__ == "__main__":
    main()
