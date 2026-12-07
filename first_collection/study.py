#!/usr/bin/env python3
"""Study runner. Alexis drives, one balanced block at a time.

  python3 study.py preflight             check everything, then 3 tiny dry runs (one per model)
  python3 study.py run --block N         run block N (2 at a time); safe to Ctrl-C; resumable
  python3 study.py status                progress per block
  python3 study.py seal --block N        hash a finished block into the seal chain
  python3 study.py verify                re-check materials + every sealed block
  python3 study.py transcript --all      (re)write transcript.md for every kept run

Every run: a fresh empty folder (runs/<run_id>/work) as its working directory; the pinned Claude
Code binary; the condition's complete system prompt replacing Claude Code's default; the same
single user message (sketch + task); only the tools in TOOLS; no CLAUDE.md, memory, hooks,
plugins or MCP (--safe-mode --restricted --strict-mcp-config); a fixed environment (env.lock.json)
so it behaves identically whichever terminal starts it; account email injection disabled
(CLAUDE_CODE_SESSION_ORIGIN=claude_ai_chat) and verified per run from Claude Code's own session log.

Each kept run folder holds the conversation three ways: turn1.jsonl (the raw stream Claude Code
emitted), session.jsonl (Claude Code's own original conversation log), and transcript.md (a
readable rendering), plus meta.json (all checks) and work/ (whatever the model made).

A run is kept only if every check passes. Anything else (usage limit, crash, Ctrl-C, timeout, a
failed check) is moved, intact, to quarantine/ with the reason in its name, and the block stops
launching new runs. Re-running the same block picks up exactly where it stopped.
"""
import argparse, hashlib, json, os, re, shutil, signal, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAT, RUNS, QUAR = HERE / "materials", HERE / "runs", HERE / "quarantine"
SEALS, PRE, ENV_LOCK, LOG = HERE / "seals", HERE / "preflight", HERE / "env.lock.json", HERE / "run.log"

TOOLS = ["Bash", "Read", "Write", "Edit", "Glob", "Grep", "WebSearch", "WebFetch"]
FLAGS = ["--effort", "high", "--thinking-display", "summarized",
         "--safe-mode", "--restricted", "--strict-mcp-config"]
CONCURRENCY, STAGGER_S, RUN_TIMEOUT_S = 2, 5, 3600
ENV_KEYS = ["HOME", "USER", "LOGNAME", "PATH", "LANG", "LC_ALL", "TERM", "SHELL", "TMPDIR", "XDG_RUNTIME_DIR"]
LIMIT_RE = re.compile(r"hit your .*limit|usage limit|rate.?limit|overloaded", re.I)
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PYCHECK = "import numpy, scipy, sympy, matplotlib, networkx; print('env-ok')"


# ----------------------------------------------------------------------------- helpers
def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def now():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def log(msg):
    line = f"{now()}  {msg}"
    print(line, flush=True)
    with open(LOG, "a") as f:
        f.write(line + "\n")


def manifest():
    p = HERE / "MANIFEST.json"
    if not p.exists():
        sys.exit("No MANIFEST.json: run build_materials.py first.")
    return json.loads(p.read_text())


def verify_materials(quiet=False):
    bad = [rel for rel, h in manifest()["files"].items()
           if not (HERE / rel).exists() or sha256(HERE / rel) != h]
    if bad and not quiet:
        print("MATERIALS CHANGED SINCE THE MANIFEST WAS WRITTEN:\n  " + "\n  ".join(bad))
    return not bad


def claude_bin():
    return HERE / manifest()["claude_code"]["binary"]


def prompt_file(condition):
    return HERE / manifest()["conditions"][condition]["file"]


def schedule():
    return json.loads((HERE / "schedule.json").read_text())["blocks"]


def block_runs(n):
    for b in schedule():
        if b["block"] == n:
            return b["runs"]
    sys.exit(f"No block {n} in schedule.json (blocks 1-{len(schedule())}).")


def child_env():
    if not ENV_LOCK.exists():
        sys.exit("No env.lock.json: run `python3 study.py preflight` first.")
    env = dict(json.loads(ENV_LOCK.read_text())["env"])
    env["CLAUDE_CODE_SESSION_ORIGIN"] = "claude_ai_chat"  # stops account-email injection
    env["DISABLE_AUTOUPDATER"] = "1"                      # the pinned binary must stay pinned
    return env


def run_done(run_id):
    m = RUNS / run_id / "meta.json"
    return m.exists() and json.loads(m.read_text()).get("status") == "ok"


def quarantine(rundir, reason):
    QUAR.mkdir(exist_ok=True)
    slug = re.sub(r"[^A-Za-z0-9]+", "-", reason)[:60].strip("-")
    dest = QUAR / f"{rundir.name}__{time.strftime('%Y%m%d-%H%M%S')}__{slug}"
    (rundir / "QUARANTINE_REASON.txt").write_text(reason + "\n")
    shutil.move(str(rundir), str(dest))
    return dest


def read_jsonl(path):
    out = []
    if Path(path).exists():
        for line in open(path):
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return out


# ----------------------------------------------------------------------------- transcript.md
def _fence(text):
    longest = max((len(m) for m in re.findall(r"`+", text)), default=0)
    return "`" * max(3, longest + 1)


def _block(text, lang=""):
    f = _fence(text)
    return f"{f}{lang}\n{text.rstrip()}\n{f}"


def _quote(text):
    return "\n".join("> " + line if line else ">" for line in text.rstrip().split("\n"))


def write_transcript(rundir, job, info, status):
    """Readable, complete rendering of one run, built only from its own files."""
    events = read_jsonl(rundir / "turn1.jsonl")
    cond = job["condition"]
    pfile = prompt_file(cond)
    res = info.get("result") or {}
    usage = res.get("usage") or {}
    L = [f"# {job['run_id']}", "",
         "| | |", "|---|---|",
         f"| Model requested / served | `{job['model']}` / {', '.join(info.get('served_models') or []) or 'n/a'} |",
         f"| Condition | {cond} · {job.get('condition_name', '')} (`{pfile.name}`) |",
         f"| Block · replicate | {job.get('block', '?')} · {job['rep']} |",
         f"| Claude Code | {(info.get('init') or {}).get('claude_code_version', 'n/a')} |",
         f"| Session id | `{info.get('session_id')}` |",
         f"| Started · finished | {job.get('started', 'n/a')} · {job.get('finished', 'n/a')} |",
         f"| Status | **{status}** |",
         f"| System prompt verified byte-for-byte | {info.get('system_prompt_verified')} |",
         f"| Account email absent | {info.get('account_email_absent')} |",
         f"| Turns · duration | {res.get('num_turns', 'n/a')} · {round((res.get('duration_ms') or 0) / 1000)} s |",
         f"| Output tokens (incl. thinking) | {usage.get('output_tokens', 'n/a')} |",
         "",
         "*Rendered from `turn1.jsonl`. The raw stream (`turn1.jsonl`) and Claude Code's own conversation "
         "log (`session.jsonl`) in this folder are the authoritative records.*", "",
         f"> [!note]- System prompt ({cond}, sent verbatim)", _quote(_block(pfile.read_text())), "",
         "## User", "", "*[image: `sketch_hand.jpg`]*", "", (MAT / "task_prompt.txt").read_text().strip(), "",
         "## Assistant", ""]
    for e in events:
        if e.get("type") == "assistant" and isinstance(e.get("message"), dict):
            for b in e["message"].get("content", []):
                t = b.get("type")
                if t == "thinking":
                    txt = (b.get("thinking") or "").strip()
                    L += ["> [!abstract]- Thinking (summary)",
                          _quote(txt) if txt else "> *(no summary text)*", ""]
                elif t == "redacted_thinking":
                    L += ["> [!abstract]- Thinking (redacted)", "> *(redacted thinking block)*", ""]
                elif t == "text":
                    L += [b.get("text", "").rstrip(), ""]
                elif t == "tool_use":
                    L += [f"**Tool call · {b.get('name')}**", "",
                          _block(json.dumps(b.get("input"), indent=1, ensure_ascii=False), "json"), ""]
        elif e.get("type") == "user" and isinstance(e.get("message"), dict):
            content = e["message"].get("content")
            for b in content if isinstance(content, list) else []:
                if isinstance(b, dict) and b.get("type") == "tool_result":
                    c = b.get("content")
                    if isinstance(c, list):
                        c = "\n".join(x.get("text", "") if x.get("type") == "text" else f"[{x.get('type')}]"
                                      for x in c if isinstance(x, dict))
                    label = "Tool result (error)" if b.get("is_error") else "Tool result"
                    L += [f"**{label}**", "", _block(str(c if c is not None else "")), ""]
    if res.get("is_error"):
        L += ["---", f"**Run ended with an error:** {res.get('api_error_status')}", ""]
    (rundir / "transcript.md").write_text("\n".join(L).rstrip() + "\n")


# ----------------------------------------------------------------------------- one run
def launch(rundir, model, condition, input_file):
    work = rundir / "work"
    work.mkdir(parents=True)  # fails if it already exists: never reuse a folder
    cmd = [str(claude_bin()), "-p", "--model", model, *FLAGS,
           "--system-prompt-file", str(prompt_file(condition)),
           "--tools", ",".join(TOOLS), "--allowedTools", *TOOLS,
           "--input-format", "stream-json", "--output-format", "stream-json", "--verbose"]
    fin, fout, ferr = open(input_file), open(rundir / "turn1.jsonl", "w"), open(rundir / "turn1.err", "w")
    p = subprocess.Popen(cmd, stdin=fin, stdout=fout, stderr=ferr, cwd=work, env=child_env(),
                         start_new_session=True)  # own process group: Ctrl-C reaches us, not it
    return {"p": p, "files": (fin, fout, ferr), "t0": time.time(), "started": now()}


def stop_proc(job):
    p = job["p"]
    if p.poll() is None:
        try:
            os.killpg(p.pid, signal.SIGTERM)
            p.wait(timeout=15)
        except Exception:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except Exception:
                pass
            p.wait()


def close_files(job):
    for f in job["files"]:
        f.close()


def check_run(rundir, model, condition, rc):
    """Validate a finished run from its own outputs. Returns (problems, info)."""
    problems, info = [], {"rc": rc}
    events = read_jsonl(rundir / "turn1.jsonl")
    init = next((e for e in events if e.get("type") == "system" and e.get("subtype") == "init"), None)
    result = next((e for e in reversed(events) if e.get("type") == "result"), None)
    if rc != 0:
        problems.append(f"exit code {rc}")
    if not result:
        problems.append("no result event")
    elif result.get("is_error"):
        problems.append(f"API error {result.get('api_error_status')}: {str(result.get('result'))[:150]}")
    if not init:
        problems.append("no init event")
    else:
        info["init"] = {k: init.get(k) for k in ("claude_code_version", "model", "tools", "mcp_servers",
                                                 "sandbox_enabled", "permissionMode", "apiKeySource",
                                                 "served_by_anthropic", "session_id", "cwd")}
        if sorted(init.get("tools") or []) != sorted(TOOLS):
            problems.append(f"tools {init.get('tools')}")
        if init.get("mcp_servers"):
            problems.append(f"MCP servers present {init.get('mcp_servers')}")
        if init.get("model") != model:
            problems.append(f"init model {init.get('model')} != {model}")
        if init.get("claude_code_version") != manifest()["claude_code"]["version"].split()[0]:
            problems.append(f"Claude Code {init.get('claude_code_version')} != pinned")
    msgs = [e["message"] for e in events if e.get("type") == "assistant" and isinstance(e.get("message"), dict)]
    served = sorted({m.get("model") for m in msgs} - {None})
    info["served_models"] = served
    if served and served != [model]:
        problems.append(f"served model(s) {served} != {model}")
    info["message_ids"] = sorted({m.get("id") for m in msgs} - {None})
    if result:
        info["result"] = {k: result.get(k) for k in ("subtype", "is_error", "duration_ms", "num_turns",
                                                     "usage", "api_error_status")}
    # Claude Code's own session log: what was actually sent
    sid = (init or {}).get("session_id") or (result or {}).get("session_id")
    info["session_id"] = sid
    sess = list(Path.home().glob(f".claude/projects/*/{sid}.jsonl")) if sid else []
    if not sess:
        problems.append("Claude Code session log not found")
    else:
        shutil.copy2(sess[0], rundir / "session.jsonl")
        recs = read_jsonl(sess[0])
        atts = [r["attachment"] for r in recs if r.get("type") == "attachment" and isinstance(r.get("attachment"), dict)]
        snaps = [a for a in atts if a.get("type") == "prompt_snapshot"]
        ctxs = [a for a in atts if a.get("type") == "session_context"]
        want = prompt_file(condition).read_text()
        info["system_prompt_verified"] = bool(snaps) and snaps[0].get("systemPrompt", [None])[0] == want
        if not info["system_prompt_verified"]:
            problems.append("system prompt in session log != prompt file")
        email_hit = any("userEmail" in json.dumps(c) or EMAIL_RE.search(json.dumps(c)) for c in ctxs)
        info["account_email_absent"] = not email_hit
        if email_hit:
            problems.append("account email present in session context")
        info["request_ids"] = sorted({r["requestId"] for r in recs if r.get("requestId")})
    return problems, info


# ----------------------------------------------------------------------------- commands
def cmd_preflight(args):
    ok = True
    print("1. Materials vs manifest ...", end=" ")
    good = verify_materials()
    print("OK" if good else "CHANGED")
    ok &= good

    print("2. Environment lock ...", end=" ")
    if not ENV_LOCK.exists() or args.relock:
        env = {k: os.environ[k] for k in ENV_KEYS if k in os.environ}
        ENV_LOCK.write_text(json.dumps({"locked": now(), "env": env}, indent=1))
        print("created from this terminal")
    else:
        print("using existing env.lock.json")
    env = child_env()
    py = shutil.which("python3", path=env["PATH"])
    r = subprocess.run([py or "python3", "-c", PYCHECK], capture_output=True, text=True, env=env)
    pyok = r.stdout.strip() == "env-ok"
    print(f"3. Python the models will get: {py}  -> "
          f"{'numpy/scipy/sympy/matplotlib/networkx OK' if pyok else 'MISSING LIBS: ' + r.stderr.strip()[-200:]}")
    ok &= pyok

    cb = claude_bin()
    rel = str(cb.relative_to(HERE))
    binok = cb.exists() and sha256(cb) == manifest()["files"][rel]
    ver = subprocess.run([str(cb), "--version"], capture_output=True, text=True, env=env).stdout.strip() \
        if cb.exists() else "missing"
    print(f"4. Pinned Claude Code: {ver}  hash {'OK' if binok else 'MISMATCH'}")
    ok &= binok

    if args.no_dry_run:
        print("5. Dry runs skipped.")
    else:
        stamp = time.strftime("%Y%m%d-%H%M%S")
        msg = ("This is a preflight check of the software harness, not part of any study. Use your Bash "
               f"tool to run exactly this command, then reply with only its output:\npython3 -c \"{PYCHECK}\"")
        inp = PRE / stamp / "dry_input.jsonl"
        inp.parent.mkdir(parents=True)
        inp.write_text(json.dumps({"type": "user", "message": {"role": "user",
                                   "content": [{"type": "text", "text": msg}]}}) + "\n")
        print("5. Dry runs (P1 prompt, tiny message, one per model):")
        for short, model in manifest()["models"].items():
            rundir = PRE / stamp / short
            job = launch(rundir, model, "P1", inp)
            try:
                rc = job["p"].wait(timeout=600)
            except subprocess.TimeoutExpired:
                stop_proc(job)
                rc = "timeout"
            close_files(job)
            problems, info = check_run(rundir, model, "P1", rc)
            out = next((str(e.get("result")) for e in reversed(read_jsonl(rundir / "turn1.jsonl"))
                        if e.get("type") == "result"), "")
            if "env-ok" not in out:
                problems.append(f"Bash/python check failed: {out[:120]!r}")
            (rundir / "meta.json").write_text(json.dumps({"problems": problems, **info}, indent=1))
            print(f"   {short:10} {'PASS' if not problems else 'FAIL: ' + '; '.join(problems)}")
            print(f"   {'':10} prompt verified={info.get('system_prompt_verified')}  "
                  f"email absent={info.get('account_email_absent')}  sandbox={info.get('init', {}).get('sandbox_enabled')}")
            ok &= not problems
    print("\nPREFLIGHT " + ("PASSED" if ok else "FAILED"))
    sys.exit(0 if ok else 1)


def cmd_run(args):
    n = args.block
    if not verify_materials():
        sys.exit("Refusing to run: materials do not match the manifest.")
    child_env()  # requires preflight's env lock
    if n > 1 and not (SEALS / f"block_{n-1:02d}.json").exists():
        print(f"Note: block {n-1} is not sealed yet (fine to run, but seal blocks in order).")
    jobs = block_runs(n)
    RUNS.mkdir(exist_ok=True)
    for j in jobs:  # sweep leftovers from a crash or power cut
        d = RUNS / j["run_id"]
        if d.exists() and not run_done(j["run_id"]):
            log(f"{j['run_id']}: found incomplete -> quarantine")
            quarantine(d, "incomplete leftover")
    pending = [j for j in jobs if not run_done(j["run_id"])]
    log(f"BLOCK {n}: {len(jobs) - len(pending)}/{len(jobs)} already done, {len(pending)} to run")
    inp = MAT / "input_message.jsonl"
    running, stopping, kept = {}, False, 0
    try:
        while pending or running:
            while not stopping and pending and len(running) < CONCURRENCY:
                j = pending.pop(0)
                running[j["run_id"]] = (j, launch(RUNS / j["run_id"], j["model"], j["condition"], inp))
                log(f"{j['run_id']}: started")
                time.sleep(STAGGER_S)
            for rid in list(running):
                j, job = running[rid]
                rc = job["p"].poll()
                timed_out = rc is None and time.time() - job["t0"] > RUN_TIMEOUT_S
                if rc is None and not timed_out:
                    continue
                if timed_out:
                    stop_proc(job)
                    rc = "timeout"
                close_files(job)
                del running[rid]
                rundir = RUNS / rid
                problems, info = check_run(rundir, j["model"], j["condition"], rc)
                wall = round(time.time() - job["t0"], 1)
                if timed_out:
                    problems.append("timeout")
                full = {**j, "block": n, "started": job["started"], "finished": now()}
                if problems:
                    try:  # a readable record of the failed attempt, kept with it in quarantine
                        write_transcript(rundir, full, info, "QUARANTINED: " + "; ".join(problems))
                    except Exception as ex:
                        (rundir / "transcript_error.txt").write_text(repr(ex) + "\n")
                    dest = quarantine(rundir, "; ".join(problems))
                    log(f"{rid}: QUARANTINED ({'; '.join(problems)}) -> {dest.name}")
                    stopping = True
                    if any(LIMIT_RE.search(p) for p in problems):
                        log("Usage limit reached: waiting for the other run to finish, then stopping.")
                    else:
                        log("A run failed a check: no new runs will start. Inspect quarantine/ before resuming.")
                else:
                    meta = {"status": "ok", **full, "wall_s": wall,
                            "system_prompt_sha256": sha256(prompt_file(j["condition"])),
                            "input_message_sha256": sha256(inp), **info}
                    (rundir / "meta.json").write_text(json.dumps(meta, indent=1))
                    write_transcript(rundir, full, info, "ok")
                    kept += 1
                    log(f"{rid}: ok ({wall:.0f}s)")
            if stopping and not running:
                break
            time.sleep(2)
    except KeyboardInterrupt:
        print()
        log("Interrupted (Ctrl-C, kill, or terminal closed): stopping runs in progress and quarantining them.")
        for rid, (j, job) in running.items():
            stop_proc(job)
            close_files(job)
            quarantine(RUNS / rid, "interrupted")
            log(f"{rid}: interrupted -> quarantine")
        sys.exit(130)
    done = sum(run_done(j["run_id"]) for j in jobs)
    log(f"BLOCK {n}: {done}/{len(jobs)} done ({kept} this session)."
        + ("  Complete! Next: python3 study.py seal --block %d" % n if done == len(jobs)
           else "  Re-run the same command to resume."))


def cmd_status(args):
    quar = [p.name for p in QUAR.iterdir()] if QUAR.exists() else []
    total = 0
    print(f"{'block':>5} {'done':>7} {'quarantined':>12}  sealed")
    for b in schedule():
        ids = [r["run_id"] for r in b["runs"]]
        done = sum(run_done(i) for i in ids)
        total += done
        q = sum(any(name.startswith(i + "__") for i in ids) for name in quar)
        sealed = "yes" if (SEALS / f"block_{b['block']:02d}.json").exists() else ""
        print(f"{b['block']:>5} {done:>3}/{len(ids):<3} {q:>12}  {sealed}")
    print(f"\nTotal: {total}/180 runs complete.")


def seal_files(run_ids):
    out = {}
    for rid in run_ids:
        for p in sorted((RUNS / rid).rglob("*")):
            if p.is_file():
                out[str(p.relative_to(RUNS.parent))] = sha256(p)
    return out


def cmd_seal(args):
    n = args.block
    ids = [r["run_id"] for r in block_runs(n)]
    missing = [i for i in ids if not run_done(i)]
    if missing:
        sys.exit(f"Block {n} is not complete ({len(missing)} runs missing).")
    SEALS.mkdir(exist_ok=True)
    dst = SEALS / f"block_{n:02d}.json"
    if dst.exists():
        sys.exit(f"Block {n} is already sealed ({dst.name}).")
    prev_file = SEALS / f"block_{n-1:02d}.json"
    if n > 1 and not prev_file.exists():
        sys.exit(f"Seal block {n-1} first (the chain runs in block order).")
    prev = sha256(prev_file) if n > 1 else manifest()["root_hash_sha256_of_MANIFEST.sha256"]
    quar = sorted(p.name for p in QUAR.iterdir() if any(p.name.startswith(i + "__") for i in ids)) \
        if QUAR.exists() else []
    seal = {"block": n, "sealed": now(), "previous": prev,
            "previous_is": "manifest root hash" if n == 1 else f"sha256 of block_{n-1:02d}.json",
            "quarantined_attempts": quar, "files": seal_files(ids)}
    dst.write_text(json.dumps(seal, indent=1))
    h = sha256(dst)
    with open(SEALS / "CHAIN.txt", "a") as f:
        f.write(f"block {n:02d}  {h}  {seal['sealed']}\n")
    log(f"BLOCK {n} SEALED: {len(seal['files'])} files, {len(quar)} quarantined attempts. Seal hash {h}")


def cmd_verify(args):
    ok = verify_materials()
    print(f"Materials vs manifest: {'OK' if ok else 'CHANGED'}")
    prev = manifest()["root_hash_sha256_of_MANIFEST.sha256"]
    for f in sorted(SEALS.glob("block_*.json")) if SEALS.exists() else []:
        seal = json.loads(f.read_text())
        bad = [rel for rel, h in seal["files"].items()
               if not (RUNS.parent / rel).exists() or sha256(RUNS.parent / rel) != h]
        chain = seal["previous"] == prev
        print(f"{f.name}: {len(seal['files'])} files, {'all intact' if not bad else f'{len(bad)} CHANGED'}, "
              f"chain {'OK' if chain else 'BROKEN'}")
        for rel in bad[:10]:
            print(f"   changed: {rel}")
        ok &= not bad and chain
        prev = sha256(f)
    print("VERIFY " + ("PASSED" if ok else "FAILED"))
    sys.exit(0 if ok else 1)


def cmd_transcript(args):
    """(Re)write transcript.md from a run's own files (never touches sealed runs' other files)."""
    dirs = sorted(d for d in RUNS.iterdir() if d.is_dir()) if args.all else [RUNS / args.run]
    for d in dirs:
        m = d / "meta.json"
        if not m.exists():
            print(f"{d.name}: no meta.json, skipped")
            continue
        meta = json.loads(m.read_text())
        sealed = any(f"runs/{d.name}/transcript.md" in json.loads(s.read_text())["files"]
                     for s in SEALS.glob("block_*.json")) if SEALS.exists() else False
        if sealed:
            print(f"{d.name}: sealed, transcript left as is")
            continue
        write_transcript(d, meta, meta, meta.get("status", "?"))
        print(f"{d.name}: transcript.md written")


def _interrupt(signum, frame):
    raise KeyboardInterrupt


def main():
    # Ctrl-C, kill, and closing the terminal window all take the same clean path: stop runs in
    # progress, quarantine them, exit. (Set explicitly: a process can inherit SIGINT as ignored.)
    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, _interrupt)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("preflight")
    p.add_argument("--relock", action="store_true", help="re-create env.lock.json from this terminal")
    p.add_argument("--no-dry-run", action="store_true")
    for name in ("run", "seal"):
        p = sub.add_parser(name)
        p.add_argument("--block", type=int, required=True)
    sub.add_parser("status")
    sub.add_parser("verify")
    p = sub.add_parser("transcript")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--run")
    g.add_argument("--all", action="store_true")
    args = ap.parse_args()
    {"preflight": cmd_preflight, "run": cmd_run, "status": cmd_status, "seal": cmd_seal,
     "verify": cmd_verify, "transcript": cmd_transcript}[args.cmd](args)


if __name__ == "__main__":
    main()
