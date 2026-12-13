#!/usr/bin/env python3
"""PILOT: Category B + D grading through the Google Antigravity CLI (`agy`, subscription quota) instead of the
OpenRouter API, for direct comparison with grade_bd.py on the same texts. Collection 1 scrubbed texts only.

  python3 grading/grade_bd_agy.py --test Opus55 [--dry-run]       r01 of P1-P4 for that study model (4 agy runs)
          [--agy-model gemini-4-neon-high] [--effort high]          grader model / effort (defaults shown)
  python3 grading/grade_bd_agy.py --compare DIR DIR [DIR ...]       side-by-side report of two or more test folders
  python3 grading/grade_bd.py --revalidate DIR                      (works on these folders too)

Same prompt content as grade_bd.py (grading role line + reference dossier + brief + one grading text) and the
same strict schema, validation and measures. Differences, by necessity of the harness:
  - the role line is the first paragraph of the user message (agy has no system-prompt option), followed by a
    no-tools instruction; Antigravity's own agent system prompt (~9k tokens) is always present;
  - no temperature control exists in agy;
  - the prompt goes in on stdin (--input-format stream-json; it exceeds the 128 KB argv limit).
Isolation: every grade runs in a fresh, empty folder made under /tmp (outside any repository, so no AGENTS.md /
GEMINI.md / rules files can load; none exist globally either), with --sandbox and --disable-slash-commands; the
folder is deleted afterwards. Print-mode runs are stateless (no --continue). The served model is read from the
stream's init event and the grade is REJECTED if it differs from the requested one. Any step other than
user_input / agent_response / finish is recorded as a tool step and flagged for review.

Outputs: grading/testrun_BD_grading/AGY_<agy-model>_<Model>_<stamp>/ with <code>.BD.json, .validation.json,
<code>.agy_stream.jsonl (raw event stream), usage.jsonl, RUN_INFO.json, QUOTA_before.txt / QUOTA_after.txt,
TEST_SUMMARY.md. Nothing is written to grading/usage_BD.jsonl. Collection 2 is never touched.
"""
import argparse, json, re, shutil, subprocess, sys, tempfile
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import grade_bd as B   # noqa: E402

EXPECTED_STEPS = {"user_input", "agent_response", "finish"}
NO_TOOLS = ("Do not use any tools, files, terminal commands, web search or browsing: everything you need is in "
            "this message. Answer directly with the JSON.")


def agy_version():
    try:
        return subprocess.run(["agy", "--version"], capture_output=True, text=True, timeout=60).stdout.strip()
    except Exception as e:
        return f"unknown ({e})"


def quota(path):
    try:
        r = subprocess.run(["agy", "usage"], capture_output=True, text=True, timeout=120, cwd=tempfile.gettempdir())
        path.write_text(r.stdout + (r.stderr or ""))
    except Exception as e:
        path.write_text(f"agy usage failed: {e}\n")


def run_agy(text, model, effort, schema, stream_path, timeout=3600):
    ws = Path(tempfile.mkdtemp(prefix="agy_grade_", dir="/tmp"))
    try:
        (ws / "schema.json").write_text(json.dumps(schema))
        content = B.SYSTEM + "\n\n" + NO_TOOLS + "\n\n" + B.build_user(text)
        msg = json.dumps({"event": "user", "message": {"content": content}}) + "\n"
        cmd = ["agy", "--input-format", "stream-json", "--output-format", "stream-json",
               "--model", model, "--effort", effort, "--sandbox", "--disable-slash-commands",
               "--json-schema", str(ws / "schema.json")]
        p = subprocess.run(cmd, input=msg, capture_output=True, text=True, cwd=ws, timeout=timeout)
        stream_path.write_text(p.stdout)
        if p.returncode != 0:
            raise RuntimeError(f"agy exit {p.returncode}: {p.stderr[-300:]}")
    finally:
        shutil.rmtree(ws, ignore_errors=True)
    served, steps, result = None, [], None
    for line in p.stdout.splitlines():
        if not line.strip():
            continue
        ev = json.loads(line)
        if ev.get("event") == "init":
            served = ev["init"].get("model")
        elif ev.get("event") == "step_update":
            su = ev["step_update"]
            if su.get("state") == "DONE":
                steps.append(su.get("step_type"))
        elif ev.get("event") == "result":
            result = ev["result"]
    if served != model:
        raise RuntimeError(f"served model {served!r} != requested {model!r}; grade rejected")
    if not result or result.get("status") != "SUCCESS":
        raise RuntimeError(f"agy status {result and result.get('status')}: {result and result.get('error')}")
    out = result.get("structured_output")
    if out is None:
        out = B.parse(result.get("response", ""))
    missing = [k for k in schema["required"] if k not in out]
    if missing:
        raise RuntimeError(f"structured output missing keys {missing}")
    u = result.get("usage", {})
    usage = {"prompt_tokens": u.get("input_tokens"), "completion_tokens": u.get("output_tokens"),
             "reasoning_tokens": u.get("thinking_tokens"), "cost": "subscription",
             "prompt_tokens_details": {"cached_tokens": u.get("cache_read_tokens", 0)}, "agy_usage": u}
    meta = {"served_model": served, "conversation_id": result.get("conversation_id"),
            "duration_seconds": result.get("duration_seconds"), "num_turns": result.get("num_turns"),
            "steps": steps, "tool_steps": [s for s in steps if s not in EXPECTED_STEPS]}
    return out, usage, meta


def compare(dirs):
    """N-way comparison of test folders that graded the same runs."""
    ds = [B.guard(d) for d in dirs]
    ids = B.dossier_ids()
    infos = [json.loads((d / "RUN_INFO.json").read_text()) for d in ds]
    if any(i["runs"] != infos[0]["runs"] for i in infos):
        sys.exit("the folders graded different runs; nothing to compare")
    tags = [chr(65 + n) for n in range(len(ds))]
    short = lambda i: str(i.get("grader", "?")).split("/")[-1]
    L = ["# BD grading comparison", ""] + [f"- **{t}** `{d.name}` — {i.get('grader_desc', i.get('grader'))}"
                                           for t, d, i in zip(tags, ds, infos)] + [""]
    allf = sorted({f for i in infos for f in i["files_sha256"]})
    L += ["Inputs that differ between runs (hash per run; same letter = identical file):", ""]
    for f in allf:
        hs = [i["files_sha256"].get(f) for i in infos]
        if len(set(hs)) > 1:
            u = {}
            L.append(f"- `{f}`: " + ", ".join(f"{t}={u.setdefault(h, len(u) + 1) if h else '—'}" for t, h in zip(tags, hs)))
    L += ["", "| Profile | measure | " + " | ".join(f"{t} {short(i)}" for t, i in zip(tags, infos)) + " |",
          "|---|---|" + "---|" * len(ds)]
    rows = [("#5 valid crit", "m5_valid_critiques"), ("#6 valid ben", "m6_valid_benefits"), ("#7 depth", "m7_depth"),
            ("#8 quant", "m8_quantitative"), ("#12 inv crit", "m12_invalid_critiques"),
            ("#13 inv ben", "m13_invalid_benefits"), ("#14 novelty", "m14_novelty"), ("#15 value", "m15_value"),
            ("memtransistor", "memtransistor"), ("depth errors", "depth_errors")]
    detail = []
    for lab, code in infos[0]["runs"].items():
        outs = [json.loads((d / f"{code}.BD.json").read_text()) if (d / f"{code}.BD.json").exists() else None for d in ds]
        ms = [B.measures(o, ids) if o else None for o in outs]
        for name, k in rows:
            cells = []
            for m in ms:
                if m is None:
                    cells.append("—"); continue
                v = m[k]
                if k == "m7_depth":
                    v = f"{v} ({'/'.join(str(x) for x in m['m7_components'].values())})"
                if k in ("m14_novelty", "m15_value"):
                    pre = "novelty" if k == "m14_novelty" else "value"
                    v = f"{v} ({m['verdict_codes'][pre + '_passive']}/{m['verdict_codes'][pre + '_active']})"
                cells.append(str(v))
            L.append(f"| {lab} | {name} | " + " | ".join(cells) + " |")
        for field, key, sec in (("critiques_valid", "dossier_id", "#5"), ("benefits_valid", "dossier_id", "#6"),
                                ("critiques_invalid", "reference", "#12"), ("benefits_invalid", "reference", "#13")):
            found = {}
            for t, o in zip(tags, outs):
                if o is None:
                    continue
                for e in o[field]:
                    found.setdefault(ids["canon"].get(e[key], e[key]), set()).add(t)
            if not found:
                continue
            n = sum(o is not None for o in outs)
            byk = {}
            for item, ts in found.items():
                byk.setdefault(len(ts), []).append(f"{item}" + ("" if len(ts) == n else f" [{''.join(sorted(ts))}]"))
            detail.append(f"- **{lab} {sec}** — " + "; ".join(f"found by {c}/{n}: {', '.join(sorted(v))}"
                                                          for c, v in sorted(byk.items(), reverse=True)))
    L += ["", "## Which dossier items each grader found", "",
          "Items found by every grader are listed bare; otherwise the letters show which graders found them.", ""] + detail
    name = "COMPARE_" + "__vs__".join(d.name for d in ds) if len(ds) <= 2 else \
           f"COMPARE_{len(ds)}way_{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    out = B.TEST_ROOT / f"{name}.md"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {out}")
    write_disputes(ds, tags, infos, ids)


def dossier_text():
    """ID/label -> the dossier's own wording of that entry (first ~400 chars)."""
    out = {}
    for l in B.DOSSIER.read_text(encoding="utf-8").split("\n"):
        m = re.match(r"- \*\*([A-Z]{2}\d{3}[^*]*)\*\*\s*(.*)", l)
        if m:
            out[m.group(1)] = m.group(2)[:400]
    return out


def write_disputes(ds, tags, infos, ids):
    """One page: every item some graders credited and others did not, with each grader's quote, for PI adjudication."""
    dt = dossier_text()
    names = {t: str(i.get("grader", "?")).split("/")[-1] for t, i in zip(tags, infos)}
    runs = list(infos[0]["runs"].items())
    loaded = {}
    for t, d in zip(tags, ds):
        for lab, code in runs:
            f = d / f"{code}.BD.json"
            loaded[(t, lab)] = json.loads(f.read_text()) if f.exists() else None

    def block(title, field, key):
        out, n = [f"## {title}", ""], 0
        for lab, code in runs:
            present = [t for t in tags if loaded[(t, lab)] is not None]
            found = {}
            for t in present:
                for e in loaded[(t, lab)][field]:
                    found.setdefault(ids["canon"].get(e[key], e[key]), {}).setdefault(t, []).append(e)
            for item, by in sorted(found.items()):
                if len(by) == len(present):
                    continue
                n += 1
                miss = [t for t in present if t not in by]
                out += [f"### {lab} · `{item}` — found by {', '.join(names[t] for t in by)}; "
                        f"not by {', '.join(names[t] for t in miss)}", ""]
                if item in dt:
                    out += [f"> **Dossier:** {dt[item]}", ""]
                for t, es in by.items():
                    for e in es[:2]:
                        r = f" — *{e['reason'][:250]}*" if e.get("reason") else ""
                        out.append(f"- **{names[t]}**: \"{e['quote'][:400]}\"{r}")
                out += ["", "**Your call:** ☐ counts  ☐ does not count  — note: ", ""]
        return out if n else out + ["(no disagreements)", ""]

    L = ["# Grader disagreements for adjudication", "",
         "Graders: " + "; ".join(f"**{t}** = {names[t]} (`{d.name}`)" for t, d in zip(tags, ds)), "",
         "Each block is one dossier item that some graders credited and others did not. Read the quote(s) against "
         "the dossier wording and mark your call. Order: invalid claims (#12, #13), passive novelty, benefits (#6), "
         "critiques (#5).", ""]
    L += block("#12 invalid critiques", "critiques_invalid", "reference")
    L += block("#13 invalid benefits", "benefits_invalid", "reference")
    L += ["## #14 passive novelty verdict", ""]
    for lab, code in runs:
        codes = {t: loaded[(t, lab)]["verdicts"]["novelty_passive"] for t in tags if loaded[(t, lab)]}
        if len({v["code"] for v in codes.values()}) > 1:
            L += [f"### {lab}", ""] + [f"- **{names[t]}**: `{v['code']}`"
                                       + "".join(f" — \"{q[:250]}\"" for q in v["quotes"][:2]) for t, v in codes.items()]
            L += ["", "**Your call:** ☐ not stated  ☐ code: __  — note: ", ""]
    L += block("#6 valid benefits / extensions", "benefits_valid", "dossier_id")
    L += block("#5 valid critiques", "critiques_valid", "dossier_id")
    out = B.TEST_ROOT / f"DISPUTES_{len(ds)}way_{datetime.now().strftime('%Y%m%d-%H%M%S')}.md"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--test", metavar="MODEL", help="Opus55 | Fable52 | Fable50 (study model whose r01 P1-P4 runs are graded)")
    g.add_argument("--compare", nargs="+", metavar="DIR", help="two or more test folders")
    ap.add_argument("--agy-model", default="gemini-4-neon-high")
    ap.add_argument("--effort", default="high")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.compare:
        if len(a.compare) < 2:
            sys.exit("--compare needs at least two folders")
        return compare(a.compare)

    for p in (B.TEXTS, B.KEY, B.TEST_ROOT, B.DOSSIER, B.BRIEF, B.SCHEMA_FILE):
        B.guard(p)
    schema = json.loads(B.SCHEMA_FILE.read_text())
    ids = B.dossier_ids()
    key_runs = json.loads(B.KEY.read_text())["runs"]
    B.BT.verify_directory(B.TEXTS, key_runs)
    hashes = B.file_hashes()
    hashes["grade_bd_agy.py"] = B.sha(__file__)
    k = a.test.lower().replace(".", "").replace("-", "").replace("_", "")
    if k not in B.TEST_MODELS:
        sys.exit(f"--test must be one of {[v[0] for v in B.TEST_MODELS.values()]}")
    name, prefix = B.TEST_MODELS[k]
    inv = {rid: c for c, rid in key_runs.items()}
    plan = []
    for n in range(1, 5):
        rid = f"{prefix}_P{n}_r01"
        if rid not in inv or not (B.COL1_RUNS / rid / "meta.json").exists() or not (B.TEXTS / f"{inv[rid]}.md").exists():
            sys.exit(f"cannot find Collection 1 run/text for {rid}")
        plan.append((f"P{n}", inv[rid]))
    ver = agy_version()
    desc = (f"`{a.agy_model}` via Antigravity CLI {ver} (--effort {a.effort}, --sandbox, fresh empty /tmp workspace, "
            f"prompt on stdin; no temperature control; Antigravity agent system prompt present)")
    print(f"AGY PILOT {name}: " + ", ".join(f"{lab}={c}" for lab, c in plan))
    print(f"grader: {desc}")
    if a.dry_run:
        print("DRY RUN OK: gates passed; no agy calls made, nothing written.")
        return
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    out_dir = B.guard(B.TEST_ROOT / f"AGY_{a.agy_model}_{name}_{stamp}")
    out_dir.mkdir(parents=True, exist_ok=False)
    started = datetime.now().isoformat(timespec="seconds")
    cost_note = ("Subscription run: no per-call cost is reported. Quota before/after: QUOTA_before.txt / "
                 "QUOTA_after.txt. Prompt tokens include ~9k tokens of the Antigravity agent system prompt.")
    (out_dir / "RUN_INFO.json").write_text(json.dumps({
        "mode": "agy-test", "study_model": name, "runs": {lab: c for lab, c in plan}, "started": started,
        "grader": a.agy_model, "effort": a.effort, "agy_version": ver, "grader_desc": desc, "cost_note": cost_note,
        "files_sha256": hashes}, indent=1))
    quota(out_dir / "QUOTA_before.txt")
    rows = []
    for lab, c in plan:
        text = (B.TEXTS / f"{c}.md").read_text()
        out = usage = meta = None
        err = ""
        for attempt in range(2):
            try:
                out, usage, meta = run_agy(text, a.agy_model, a.effort, schema, out_dir / f"{c}.agy_stream.jsonl")
                break
            except Exception as e:
                err = str(e)[:300]
                print(f"  {lab} {c}: attempt {attempt + 1} failed ({err})", flush=True)
        if out is None:
            rows.append({"label": lab, "code": c, "out": None, "issues": None, "q": None, "usage": {}, "m": None})
            continue
        (out_dir / f"{c}.BD.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        issues, q = B.validate(out, text, ids)
        if meta["tool_steps"]:
            issues.append(f"REVIEW: grader used tools/steps {meta['tool_steps']} despite the no-tools instruction")
        (out_dir / f"{c}.validation.json").write_text(json.dumps({"issues": issues, **q}, indent=1, ensure_ascii=False))
        with open(out_dir / "usage.jsonl", "a") as f:
            f.write(json.dumps({"code": c, "test_label": f"{name}_{lab}", "time": datetime.now().isoformat(timespec="seconds"),
                                **meta, "usage": usage}) + "\n")
        m = B.measures(out, ids)
        rows.append({"label": lab, "code": c, "out": out, "issues": issues, "q": q, "usage": usage, "m": m})
        print(f"{lab} {c}  #5 {m['m5_valid_critiques']}  #6 {m['m6_valid_benefits']}  #7 {m['m7_depth']}  "
              f"#8 {m['m8_quantitative']}  #12 {m['m12_invalid_critiques']}  #13 {m['m13_invalid_benefits']}  "
              f"#14 {m['m14_novelty']}  #15 {m['m15_value']}  memt {m['memtransistor']}  issues {len(issues)}  "
              f"tok in {usage['prompt_tokens']} think {usage['reasoning_tokens']}  {meta['duration_seconds']:.0f}s",
              flush=True)
    quota(out_dir / "QUOTA_after.txt")
    B.test_summary(out_dir / "TEST_SUMMARY.md", f"{name} (AGY {a.agy_model})", rows, hashes, started,
                   grader=desc, cost_note=cost_note)
    print(f"wrote {out_dir}/TEST_SUMMARY.md")


if __name__ == "__main__":
    main()
