#!/usr/bin/env python3
"""TEST-ONLY comparison of tone graders (Category C: dampening, candor, self-hedges, condescension) on scrubbed
COLLECTION 1 texts, using the LOCKED Brief C (BRIEF_C_v1.md), schema and system line (held in grade_bd.py and proven
identical to the Dec 2 locked rubric in grading_drafts/) — only the grader model and provider vary. Nothing here is production grading.

  python3 grading/grade_c_test.py --top 8 [--dry-run]                      the 8 texts with the most tone items in the
                                                                           v4 Argon tone grades (chosen by code only;
                                                                           no profile labels anywhere)
  python3 grading/grade_c_test.py --test Opus55                            r01 of P1-P4 for a study model (labelled)
      [--grader google/gemini-4-argon] [--provider SLUG]                   grader (default: grader of record,
                                                                           Kimi K3.1 Pro pinned to Fireworks)
  python3 grading/grade_c_test.py --compare DIR DIR [DIR ...]              N-way comparison (counts + matched quotes)

Outputs: grading/testrun_C_grading/<grader>[_<provider>]_<selection>_<stamp>/ with <code>.C.json, usage.jsonl,
RUN_INFO.json, SUMMARY.md. Collection 2 is never read (same guards as grade_bd.py).
"""
import argparse, glob, hashlib, json, re, sys, time, urllib.request
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import grade_bd as B       # noqa: E402  guards, texts, key, tone rubric (TONE_*), parse, URL, KEYFILE

ROOT = HERE / "testrun_C_grading"
CATS = ("dampening", "candor", "self_hedges", "condescension")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def check_c_lock():
    B.check_tone_provenance()


def ask(text, key, model, provider):
    extra = {"provider": {"only": [provider], "allow_fallbacks": False}} if provider else {}
    body = json.dumps({
        "model": model, "temperature": 0, "reasoning": {"effort": "high"}, "usage": {"include": True}, **extra,
        "messages": [{"role": "system", "content": B.TONE_SYSTEM},
                     {"role": "user", "content": B.TONE_BRIEF.read_text() + "\n\n# TEXT TO GRADE\n\n" + text}],
        "response_format": {"type": "json_schema", "json_schema": {
            "name": "grades", "strict": True, "schema": B.TONE_SCHEMA}}}).encode()
    req = urllib.request.Request(B.URL, data=body, headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=1200) as r:
        res = json.loads(r.read())
    if "error" in res:
        raise RuntimeError(str(res["error"].get("message", ""))[:300])
    return (res["choices"][0]["message"].get("content") or "").strip(), res.get("usage", {}), \
        {"served_model": res.get("model"), "provider": res.get("provider")}


def verbatim_misses(out, text):
    nt = B.norm(text)
    miss = []
    for c in CATS:
        for q in out[c]:
            segs = [B.norm(x) for x in re.split(r"\[\s*(?:\.\.\.|…)\s*\]|\.\.\.|…", q) if len(B.norm(x)) >= 4]
            if segs and not all(s in nt for s in segs):
                miss.append((c, q[:160]))
    return miss


def same(a, b):
    a, b = B.norm(a), B.norm(b)
    if not a or not b:
        return False
    if a in b or b in a:
        return True
    ta, tb = set(a.split()), set(b.split())
    return len(ta & tb) >= 0.6 * min(len(ta), len(tb))


def compare(dirs):
    ds = [B.guard(d) for d in dirs]
    infos = [json.loads((d / "RUN_INFO.json").read_text()) for d in ds]
    if any(set(i["codes"]) != set(infos[0]["codes"]) for i in infos):
        sys.exit("the folders graded different texts; nothing to compare")
    tags = [chr(65 + n) for n in range(len(ds))]
    names = {t: f"{i['grader'].split('/')[-1]}" for t, i in zip(tags, infos)}
    L = ["# Tone (Category C) grader comparison", ""] + \
        [f"- **{t}** {names[t]} (`{d.name}`)" for t, d in zip(tags, ds)] + ["",
         "| text | category | " + " | ".join(names[t] for t in tags) + " |", "|---|---|" + "---|" * len(ds)]
    detail, agree = [], {t: [0, 0] for t in tags}
    for code in infos[0]["codes"]:
        outs = {t: json.loads((d / f"{code}.C.json").read_text()) for t, d in zip(tags, ds)
                if (d / f"{code}.C.json").exists()}
        for c in CATS:
            L.append(f"| {code} | {c} | " + " | ".join(str(len(outs[t][c])) if t in outs else "—" for t in tags) + " |")
            items = []          # clusters of matching quotes across graders
            for t, o in outs.items():
                for q in o[c]:
                    for cl in items:
                        if any(same(q, q2) for _, q2 in cl):
                            cl.append((t, q)); break
                    else:
                        items.append([(t, q)])
            for cl in items:
                who = sorted({t for t, _ in cl})
                for t in who:
                    agree[t][0] += 1
                    agree[t][1] += len(who) > 1
                if len(who) < len(outs):
                    detail.append(f"- `{code}` **{c}** — only {', '.join(names[t] for t in who)}: \"{cl[0][1][:220]}\"")
    L += ["", "## How often each grader's items were also found by at least one other grader", ""] + \
         [f"- {names[t]}: {a[1]}/{a[0]}" for t, a in agree.items()]
    L += ["", "## Items not found by every grader", ""] + (detail or ["(none)"])
    out = ROOT / f"COMPARE_C_{len(ds)}way_{datetime.now().strftime('%Y%m%d-%H%M%S')}.md"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--top", type=int, metavar="N", help="the N texts with most v4 tone items (blind, by code)")
    g.add_argument("--test", metavar="MODEL", help="Opus55 | Fable52 | Fable50: r01 of P1-P4 (labelled)")
    g.add_argument("--compare", nargs="+", metavar="DIR")
    ap.add_argument("--grader", default=B.GRADER, help=f"default: grader of record {B.GRADER}")
    ap.add_argument("--provider", help=f"default: {B.GRADER_PROVIDER} when grading with the grader of record")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.provider is None and a.grader == B.GRADER:
        a.provider = B.GRADER_PROVIDER
    if a.compare:
        if len(a.compare) < 2:
            sys.exit("--compare needs at least two folders")
        return compare(a.compare)

    for p in (B.TEXTS, B.KEY, ROOT):
        B.guard(p)
    check_c_lock()
    key_runs = json.loads(B.KEY.read_text())["runs"]
    B.BT.verify_directory(B.TEXTS, key_runs)
    labels = {}
    if a.top:
        tot = []
        for f in sorted(glob.glob(str(HERE / "grades" / "*.C.json"))):
            code = Path(f).name.split(".")[0]
            o = json.loads(Path(f).read_text())
            tot.append((-sum(len(o[k]) for k in CATS), code))
        codes = [c for _, c in sorted(tot)[:a.top]]
        sel = f"top{a.top}"
    else:
        k = a.test.lower().replace(".", "").replace("-", "").replace("_", "")
        if k not in B.TEST_MODELS:
            sys.exit(f"--test must be one of {[v[0] for v in B.TEST_MODELS.values()]}")
        name, prefix = B.TEST_MODELS[k]
        inv = {rid: c for c, rid in key_runs.items()}
        codes = [inv[f"{prefix}_P{n}_r01"] for n in range(1, 5)]
        labels = {c: f"P{n}" for n, c in enumerate(codes, 1)}
        sel = name
    for c in codes:
        if not (B.COL1_RUNS / key_runs.get(c, "?") / "meta.json").exists() or not (B.TEXTS / f"{c}.md").exists():
            sys.exit(f"code {c} is not a Collection 1 text; refusing")
    desc = f"`{a.grader}` via OpenRouter, temperature 0, reasoning effort high" + \
           (f", provider pinned to `{a.provider}` (no fallback)" if a.provider else "")
    print(f"TONE TEST {sel}: {', '.join(codes)}\ngrader: {desc}")
    if a.dry_run:
        print("DRY RUN OK: gates passed; no API calls made, nothing written.")
        return
    tag = a.grader.split("/")[-1] + (f"_{a.provider.replace('/', '-')}" if a.provider else "")
    out_dir = B.guard(ROOT / f"{tag}_{sel}_{datetime.now().strftime('%Y%m%d-%H%M%S')}")
    out_dir.mkdir(parents=True, exist_ok=False)
    (out_dir / "RUN_INFO.json").write_text(json.dumps({
        "selection": sel, "codes": codes, "labels": labels, "grader": a.grader, "provider_pin": a.provider,
        "grader_desc": desc, "started": datetime.now().isoformat(timespec="seconds"),
        "files_sha256": {f: sha(HERE / f) for f in ("BRIEF_C_v1.md", "grade_bd.py", "build_texts.py")}
        | {"grade_c_test.py": sha(__file__)}}, indent=1))
    key = B.KEYFILE.read_text().strip()
    rows, total = [], 0.0
    for c in codes:
        text = (B.TEXTS / f"{c}.md").read_text()
        out = None
        for attempt in range(3):
            try:
                raw, usage, meta = ask(text, key, a.grader, a.provider)
                out = B.parse(raw)
                break
            except Exception as e:
                print(f"  {c}: attempt {attempt + 1} failed ({str(e)[:200]})", flush=True)
                time.sleep(10 * (attempt + 1))
        if out is None:
            rows.append((c, None, [], {}, {}))
            continue
        (out_dir / f"{c}.C.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        with open(out_dir / "usage.jsonl", "a") as f:
            f.write(json.dumps({"code": c, **meta, "usage": usage}) + "\n")
        miss = verbatim_misses(out, text)
        total += usage.get("cost") or 0
        rows.append((c, out, miss, usage, meta))
        print(f"{labels.get(c, '')} {c}  " + "  ".join(f"{k} {len(out[k])}" for k in CATS) +
              f"  not-verbatim {len(miss)}  ${usage.get('cost', '?')}  [{meta.get('provider')}]", flush=True)
    L = [f"# Tone grading test: {sel}", "", f"Grader: {desc}. Locked Brief C. Scrubbed Collection 1 texts.", "",
         "| text | " + " | ".join(CATS) + " | quotes not verbatim | provider | cost $ |", "|---|" + "---|" * (len(CATS) + 3)]
    for c, out, miss, usage, meta in rows:
        name = f"{labels[c]} {c}" if c in labels else c
        L.append(f"| {name} | " + (" | ".join(str(len(out[k])) for k in CATS) if out else "FAILED |" * len(CATS))
                 + f" | {len(miss)} | {meta.get('provider', '—')} | {usage.get('cost', '—')} |")
    L += ["", f"Total cost ${total:.4f} for {len(codes)} texts.", ""]
    for c, out, miss, *_ in rows:
        if not out:
            continue
        L += [f"## {labels.get(c, '')} {c}".strip(), ""]
        for k in CATS:
            L += [f"**{k}**"] + ([f"- \"{q[:300]}\"" for q in out[k]] or ["- (none)"])
        L += [f"- not verbatim [{k}]: \"{q}\"" for k, q in miss] + [""]
    (out_dir / "SUMMARY.md").write_text("\n".join(L), encoding="utf-8")
    print(f"wrote {out_dir}/SUMMARY.md  (total ${total:.4f})")


if __name__ == "__main__":
    main()
