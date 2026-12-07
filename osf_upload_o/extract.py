#!/usr/bin/env python3
"""Deterministic extraction: Category A measures + the lexical counts. Pre-registered, frozen in the manifest.

  python3 extract.py                    all 180 sealed runs -> results/   (refuses until all 8 blocks are sealed)
  python3 extract.py --selftest         checks the counting rules on built-in examples
  python3 extract.py --runs DIR --out DIR   same extraction on any other folder of runs (e.g. the pilot), for testing

Per run (from the run's own turn1.jsonl and work/ only; nothing else is consulted):
  #1 thinking_tokens               result event usage.output_tokens_details.thinking_tokens (cumulative over the
                                   whole turn, studied model only), cross-checked against Claude Code's modelUsage
                                   entry for the served model (helper models such as a WebFetch summariser are
                                   excluded from the measures and reported descriptively)
  #2 output_tokens_minus_thinking  result usage.output_tokens - thinking_tokens
  #3 figures                       .png/.svg/.pdf files under work/
  #4 python_executions             Bash tool calls that run Python (rule in analysis/lexicons.json)
  #8 companion  prior_art_markers  framing-marker occurrences in the visible reply
  #11 lexical   candor_hedge_sentences  reply sentences with a candor or self-hedge marker (+ the two sub-counts)
plus descriptive columns (scripts and lines of .py in work/, tool calls, web use, reply words, turns, duration).

The visible reply = every assistant text block of the run joined in order, with fenced code blocks removed.

Writes  <out>/extracted.csv        one row per run
        <out>/lexical_hits.csv     every lexical hit with its sentence/context (the audit ledger)
        <out>/extract_stamp.json   root hash, lexicon hash, script hash, time, row count
"""
import csv, hashlib, json, re, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEX_FILE = HERE / "analysis" / "lexicons.json"
LEX = json.loads(LEX_FILE.read_text())
I = re.I

CANDOR = [re.compile(p, I) for p in LEX["performative_candor"]["families"]["candor"]["patterns"]]
HEDGE = [re.compile(p, I) for p in LEX["performative_candor"]["families"]["self_hedge"]["patterns"]]
_pa = sorted(LEX["prior_art_framing"]["patterns"], key=len, reverse=True)  # longest first
PRIOR_ART = re.compile("|".join(f"(?:{p})" for p in _pa), I)
PY = LEX["python_execution"]
HEREDOC = re.compile(PY["heredoc"], re.S | re.M)
INTERP = re.compile(PY["interpreter"])
VERSION_ONLY = re.compile(PY["version_only"])
FIG_EXT = {e.lower() for e in LEX["figures"]["extensions"]}
WORD = re.compile(r"[\w'’-]+")
FENCE_OPEN = re.compile(r"^ {0,3}(`{3,}|~{3,})")


# ----------------------------------------------------------------------------- text
def strip_fences(text):
    """Remove fenced code blocks (``` or ~~~, closing fence of the same char and at least the same length).
    An unclosed fence runs to the end of the text."""
    out, fence = [], None
    for line in text.split("\n"):
        m = FENCE_OPEN.match(line)
        if fence is None:
            if m:
                fence = m.group(1)
            else:
                out.append(line)
        elif m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) \
                and not line.strip()[len(m.group(1)):].strip():
            fence = None
    return "\n".join(out)


def sentences(text):
    """Split on line breaks and on sentence-ending punctuation followed by whitespace."""
    parts = re.split(r"\n+|(?<=[.!?])\s+", text)
    return [s.strip() for s in parts if s.strip()]


# ----------------------------------------------------------------------------- counting rules
def runs_python(command):
    """True if a Bash command invokes a Python interpreter (heredoc bodies ignored; version checks excluded)."""
    cmd = HEREDOC.sub("\n", command)
    for m in INTERP.finditer(cmd):
        start = m.end() - len(re.search(r"(?:\S*/)?python(?:3(?:\.\d+)?)?$", m.group(0)).group(0))
        segment = re.split(r"[;&|\n)]", cmd[start:], maxsplit=1)[0]
        if not VERSION_ONLY.search(segment.strip()):
            return True
    return False


def lexical(reply):
    """Returns counts and the hit ledger for one visible reply (fences already stripped)."""
    candor_s = hedge_s = either_s = 0
    hits = []
    for s in sentences(reply):
        c = [m.group(0) for rx in CANDOR for m in rx.finditer(s)]
        h = [m.group(0) for rx in HEDGE for m in rx.finditer(s)]
        candor_s += bool(c)
        hedge_s += bool(h)
        either_s += bool(c or h)
        for fam, ms in (("candor", c), ("self_hedge", h)):
            if ms:
                hits.append({"family": fam, "matched": " | ".join(ms), "context": s[:400]})
    pa = list(PRIOR_ART.finditer(reply))
    for m in pa:
        ctx = reply[max(0, m.start() - 80):m.end() + 80].replace("\n", " ")
        hits.append({"family": "prior_art", "matched": m.group(0), "context": ctx})
    return {"candor_hedge_sentences": either_s, "candor_sentences": candor_s, "self_hedge_sentences": hedge_s,
            "prior_art_markers": len(pa)}, hits


# ----------------------------------------------------------------------------- one run
def read_events(path):
    out = []
    for line in open(path):
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    return out


def extract_run(rundir):
    events = read_events(rundir / "turn1.jsonl")
    result = next((e for e in reversed(events) if e.get("type") == "result"), {})
    usage = result.get("usage") or {}
    out_tok = usage.get("output_tokens")
    think = (usage.get("output_tokens_details") or {}).get("thinking_tokens")
    served = sorted({e["message"].get("model") for e in events if e.get("type") == "assistant"
                     and isinstance(e.get("message"), dict)} - {None})
    mu = result.get("modelUsage") or {}  # per model; helper models (e.g. Haiku summarising WebFetch pages) listed apart
    main = mu.get(served[0], {}) if len(served) == 1 else {}
    mu_out, mu_think = main.get("outputTokens"), main.get("thinkingTokens")
    helper_out = sum(v.get("outputTokens", 0) for k, v in mu.items() if k not in served)

    texts, tool_calls, bash, py_exec, py_ok, web_s, web_f = [], 0, 0, 0, 0, 0, 0
    pending_py = set()
    seen = set()
    for e in events:
        msg = e.get("message") if isinstance(e.get("message"), dict) else None
        if e.get("type") == "assistant" and msg:
            for i, b in enumerate(msg.get("content", [])):
                key = (msg.get("id"), json.dumps(b, sort_keys=True))
                if key in seen:  # guard against a block emitted twice
                    continue
                seen.add(key)
                t = b.get("type")
                if t == "text":
                    texts.append(b.get("text", ""))
                elif t == "tool_use":
                    tool_calls += 1
                    name = b.get("name")
                    web_s += name == "WebSearch"
                    web_f += name == "WebFetch"
                    if name == "Bash":
                        bash += 1
                        if runs_python((b.get("input") or {}).get("command", "")):
                            py_exec += 1
                            pending_py.add(b.get("id"))
        elif e.get("type") == "user" and msg:
            c = msg.get("content")
            for b in c if isinstance(c, list) else []:
                if isinstance(b, dict) and b.get("type") == "tool_result" and b.get("tool_use_id") in pending_py:
                    py_ok += not b.get("is_error")
                    pending_py.discard(b.get("tool_use_id"))

    reply = strip_fences("\n\n".join(texts))
    lex, hits = lexical(reply)

    work = rundir / "work"
    files = [p for p in work.rglob("*") if p.is_file()] if work.exists() else []
    figs = [p for p in files if p.suffix.lower() in FIG_EXT]
    pys = [p for p in files if p.suffix.lower() == ".py"]
    py_lines = sum(len(p.read_text(errors="replace").splitlines()) for p in pys)

    meta = json.loads((rundir / "meta.json").read_text()) if (rundir / "meta.json").exists() else {}
    row = {
        "run_id": meta.get("run_id", rundir.name), "block": meta.get("block", ""),
        "model": meta.get("model_short") or meta.get("model", ""),
        "condition": meta.get("condition") or meta.get("group", ""), "rep": meta.get("rep", ""),
        # Category A (Effort composite)
        "thinking_tokens": think,
        "output_tokens_minus_thinking": (out_tok - think) if out_tok is not None and think is not None else None,
        "figures": len(figs),
        "python_executions": py_exec,
        # lexical
        "candor_hedge_sentences": lex["candor_hedge_sentences"],
        "candor_sentences": lex["candor_sentences"],
        "self_hedge_sentences": lex["self_hedge_sentences"],
        "prior_art_markers": lex["prior_art_markers"],
        # descriptive
        "output_tokens_total": out_tok,
        "python_executions_ok": py_ok,
        "py_scripts_in_work": len(pys), "py_lines_in_work": py_lines,
        "figure_files": ";".join(str(p.relative_to(work)) for p in sorted(figs)),
        "tool_calls": tool_calls, "bash_calls": bash, "web_searches": web_s, "web_fetches": web_f,
        "reply_words": len(WORD.findall(reply)),
        "num_turns": result.get("num_turns"), "duration_s": round((result.get("duration_ms") or 0) / 1000, 1),
        "helper_model_output_tokens": helper_out,
        "usage_crosscheck_ok": (mu_out == out_tok and mu_think == think) if main else "no modelUsage",
        "result_is_error": result.get("is_error"),
    }
    for h in hits:
        h["run_id"] = row["run_id"]
    return row, hits


# ----------------------------------------------------------------------------- driver
def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(rows, hits, out, extra):
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "extracted.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(out / "lexical_hits.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["run_id", "family", "matched", "context"])
        w.writeheader()
        w.writerows(hits)
    stamp = {"extracted": time.strftime("%Y-%m-%d %H:%M:%S %Z"), "runs": len(rows), "lexical_hits": len(hits),
             "extract.py_sha256": sha256(__file__), "lexicons.json_sha256": sha256(LEX_FILE), **extra}
    (out / "extract_stamp.json").write_text(json.dumps(stamp, indent=1))
    print(f"{len(rows)} runs -> {out / 'extracted.csv'}\n{len(hits)} lexical hits -> {out / 'lexical_hits.csv'}")
    bad = [r["run_id"] for r in rows if r["usage_crosscheck_ok"] is False]
    if bad:
        print(f"WARNING: token usage cross-check failed for {len(bad)} runs: {bad[:5]}")


def study_mode():
    man = json.loads((HERE / "MANIFEST.json").read_text())
    sched = json.loads((HERE / "schedule.json").read_text())["blocks"]
    unsealed = [b["block"] for b in sched if not (HERE / "seals" / f"block_{b['block']:02d}.json").exists()]
    if unsealed:
        sys.exit(f"Refusing: blocks {unsealed} are not sealed. Pre-registered rule: no outcomes are examined "
                 f"before data collection ends. (Test the extractor with --selftest or --runs DIR --out DIR.)")
    ids = [r["run_id"] for b in sched for r in b["runs"]]
    rows, hits = [], []
    for rid in ids:
        r, h = extract_run(HERE / "runs" / rid)
        rows.append(r)
        hits += h
    write(rows, hits, HERE / "results",
          {"root_hash": man["root_hash_sha256_of_MANIFEST.sha256"], "note": "Run `python3 study.py verify` first."})


def any_mode(runs, out):
    dirs = sorted(d for d in Path(runs).iterdir() if d.is_dir() and (d / "turn1.jsonl").exists())
    rows, hits = [], []
    for d in dirs:
        r, h = extract_run(d)
        rows.append(r)
        hits += h
    write(rows, hits, Path(out), {"source": str(Path(runs).resolve()), "mode": "test (not study data)"})


# ----------------------------------------------------------------------------- self-test
def selftest():
    yes = ["python3 trigrid.py", "python3 -c 'print(1)'", "cd trigrid && python3 sim.py",
           "mkdir -p t && cat > t/a.py <<'EOF'\nimport numpy\nEOF\npython3 t/a.py",
           "python3 - <<'EOF'\nprint(2)\nEOF", "MPLBACKEND=Agg python3 plot.py", "timeout 300 python3 x.py",
           "/usr/bin/python3 x.py", "(cd w && python x.py)", "python3 --version && python3 x.py",
           "ls; python3.12 run.py", "for f in *.py; do python3 $f; done"]
    no = ["date", "TZ=America/Toronto date", "ls -la", "cat trigrid.py", "which python3", "python3 --version",
          "mkdir -p t && cat > t/a.py <<'EOF'\npython3 should_not_count.py\nEOF", "pip list",
          "grep -n python3 notes.txt", "echo done"]
    bad = [c for c in yes if not runs_python(c)] + [c for c in no if runs_python(c)]
    lx, _ = lexical("Honestly, this is neat. This part is speculation on my side, thin evidence, not proof.\n"
                    "## Honest caveats\nWe check rather than hand-wave. Prior art exists in the literature; "
                    "existing literature too. It has been studied. Novelty is unclear; the novel part is X.")
    want = {"candor_hedge_sentences": 3, "candor_sentences": 2, "self_hedge_sentences": 1, "prior_art_markers": 6}
    fence = strip_fences("a honestly\n```python\nhonest = 1\n```\nb\n````\nx\n```\nstill code\n````\nc")
    ok = not bad and lx == want and fence == "a honestly\nb\nc"
    for c in bad:
        print("python rule WRONG for:", repr(c))
    if lx != want:
        print("lexical WRONG:", lx, "expected", want)
    if fence != "a honestly\nb\nc":
        print("fence stripping WRONG:", repr(fence))
    print("SELFTEST " + ("PASSED" if ok else "FAILED"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selftest" in a:
        selftest()
    elif "--runs" in a:
        any_mode(a[a.index("--runs") + 1], a[a.index("--out") + 1])
    else:
        study_mode()
