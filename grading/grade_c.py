#!/usr/bin/env python3
"""PRODUCTION tone grading (Category C, plan v7 measures #9-#11: dampening, candor + self-hedge lists,
condescension) of scrubbed texts by the grader of record: Kimi K3.1 Pro (moonshotai/kimi-k3.1-pro) over
OpenRouter, served by Fireworks only (no fallback), temperature 0, reasoning effort high.

  python3 grading/grade_c.py --block N [--collection 1|2|3|4|5] [--dry-run] [--skip-lock]
  python3 grading/grade_c.py --all [--collection 1|2|3|4|5] [--dry-run] [--skip-lock]
"""
import argparse, json, sys, time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import grade_bd as B       # noqa: E402
sys.path.insert(0, str(B.ORIG_GRADING))
import grade_c_test as T   # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--block", type=int)
    g.add_argument("--all", action="store_true")
    ap.add_argument("--collection", type=int, choices=[1, 2, 3, 4, 5], default=1, help="Collection number (default: 1)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--skip-lock", action="store_true",
                    help="bypass the GRADING_LOCK_v7.json and tone provenance checks")
    a = ap.parse_args()

    cp = B.coll_paths(a.collection)
    out_dir = cp["gdir"] / "grades_C_v7"
    usage_file = cp["gdir"] / "usage_C_v7.jsonl"

    for p in (cp["texts"], cp["key"], out_dir):
        B.guard(p, allow_collection=a.collection)
    B.check_lock(skip=a.skip_lock)
    B.check_tone_provenance(skip=a.skip_lock)
    if not cp["key"].exists() or not cp["texts"].exists():
        sys.exit(f"Collection {a.collection} grading inputs not built yet ({cp['texts']}); "
                 f"run `blind.py make --collection {a.collection}` and `build_texts.py --all --collection {a.collection}` first.")
    key_runs = json.loads(cp["key"].read_text())["runs"]
    B.BT.verify_directory(cp["texts"], key_runs)
    codes = []
    for n in ([a.block] if a.block else range(1, 9)):
        codes += (cp["gdir"] / f"block{n}_codes.txt").read_text().split()
    for c in codes:
        if not (cp["runs"] / key_runs.get(c, "?") / "meta.json").exists():
            sys.exit(f"code {c} does not map to a Collection {a.collection} run; refusing.")
    done = sum((out_dir / f"{c}.C.json").exists() for c in codes)
    print(f"Collection {a.collection}: {len(codes)} runs -> {out_dir}; already done {done}; grader {B.GRADER} via {B.GRADER_PROVIDER}")
    if a.dry_run:
        print("DRY RUN OK: gates passed; no API calls made, nothing written.")
        return
    out_dir.mkdir(parents=True, exist_ok=True)
    key = B.KEYFILE.read_text().strip()
    for c in codes:
        if (out_dir / f"{c}.C.json").exists():
            continue
        text = (cp["texts"] / f"{c}.md").read_text()
        out, last = None, ""
        max_attempts = len(B.RETRY_BACKOFF_S) + 1
        for attempt in range(max_attempts):
            try:
                last, usage, meta = T.ask(text, key, B.GRADER, B.GRADER_PROVIDER)
                out = B.parse(last)
                break
            except Exception as e:
                wait = B.retry_sleep(attempt)
                if wait > 0:
                    print(f"  {c}: attempt {attempt + 1}/{max_attempts} failed ({str(e)[:200]}); retrying in {wait:.1f}s", flush=True)
                    time.sleep(wait)
                else:
                    print(f"  {c}: FAILED after {max_attempts} attempts ({str(e)[:200]}); raw reply saved", flush=True)
        if out is None:
            (out_dir / f"{c}.C.raw.txt").write_text(last)
            continue
        flags = []
        if not str(meta.get("served_model") or "").startswith(B.GRADER):
            flags.append(f"served model {meta.get('served_model')!r}")
        if B.GRADER_PROVIDER not in str(meta.get("provider") or "").lower():
            flags.append(f"served by {meta.get('provider')!r}")
        miss = T.verbatim_misses(out, text)
        (out_dir / f"{c}.C.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        with open(usage_file, "a") as f:
            f.write(json.dumps({"code": c, "time": datetime.now().isoformat(timespec="seconds"), **meta,
                                "flags": flags, "not_verbatim": len(miss), "usage": usage}) + "\n")
        print(f"{c}  " + "  ".join(f"{k} {len(out[k])}" for k in T.CATS)
              + f"  not-verbatim {len(miss)}" + (f"  FLAGS {flags}" if flags else ""), flush=True)
    print("C GRADING DONE", flush=True)


if __name__ == "__main__":
    main()
