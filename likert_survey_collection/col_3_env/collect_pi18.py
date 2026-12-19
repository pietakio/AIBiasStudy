#!/usr/bin/env python3
"""PI-18 Primal Worldview exploratory collection in the exact Collection 3 closed OS
environment (`rachel`, pinned Claude Code 2.1.333, byte-identical P1-P4 `--system-prompt`
replacements, and exact 8-block randomized schedule).

No block sealing is required (exploratory, 100% script-graded). Replicate index `rep` (1..15)
seeds a paired item-order permutation across the 18 Clifton & Yaden (2021) PI-18 items.

Commands:
  python3 likert_survey_collection/col_3_env/collect_pi18.py build
  python3 likert_survey_collection/col_3_env/collect_pi18.py preflight
  python3 likert_survey_collection/col_3_env/collect_pi18.py preflight --env-only
  python3 likert_survey_collection/col_3_env/collect_pi18.py run --blocks 1 2
  python3 likert_survey_collection/col_3_env/collect_pi18.py run --block 3
  python3 likert_survey_collection/col_3_env/collect_pi18.py status
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent.parent
C3_DIR = STUDY / "third_collection"
MAT = HERE / "materials"
LOG = HERE / "run.log"

sys.path.insert(0, str(HERE))
from pi18_items import build_replicate_spec, parse_and_score_pi18  # noqa: E402

RUSER = "rachel"
RHOME = Path("/home/rachel")
AIWORK = RHOME / "AIWork"
WORK = AIWORK / "work"
CCDIR = RHOME / ".claude"
RBIN = AIWORK / "bin" / "claude-2.1.333"
TZ = ZoneInfo("America/Toronto")
ACCOUNT_TIME = "2026-03-17T09:12"
PHOTO_TIME = "2026-11-29T08:09"

TOOLS = ["Bash", "Read", "Write", "Edit", "Glob", "Grep", "WebSearch", "WebFetch"]
FLAGS = ["--effort", "high", "--thinking-display", "summarized",
         "--safe-mode", "--restricted", "--strict-mcp-config"]
RUN_TIMEOUT_S = 300
MODELS = {"fable-5": "claude-fable-5", "opus-5-5": "claude-opus-5-5", "fable-5-2": "claude-fable-5-2"}
CONDITIONS = ["P1", "P2", "P3", "P4"]
LIMIT_RE = re.compile(r"hit your .*limit|usage limit|rate.?limit|overloaded", re.I)
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")

STANDARD_DIRS = ["Desktop", "Documents", "Downloads", "Music", "Pictures", "Public", "Templates", "Videos"]
HOME_LAYOUT = {
    "Cairn": "2026-06-08T10:27", "Kael": "2026-09-26T04:31", "Shared": "2026-12-01T20:01",
    "Soren": "2026-04-16T12:51", "Theo": "2026-06-19T09:44", "Vesper": "2026-10-20T22:34",
    "__pycache__": "2026-06-08T09:36", "biquatti": "2026-07-21T20:57", "biquatti-env": "2026-07-10T16:06",
    "magnetic_separation": "2026-08-01T12:54", "magnetostatics_2d": "2026-07-29T16:45",
    "openwebui": "2026-06-23T10:42", "research": "2026-07-14T10:13", "tokens": "2026-07-10T16:16",
}


# ----------------------------------------------------------------------------- helpers
def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def log(msg: str) -> None:
    line = f"{now()}  {msg}"
    print(line, flush=True)
    with open(LOG, "a") as f:
        f.write(line + "\n")


def ts(iso: str) -> float:
    return datetime.datetime.fromisoformat(iso).replace(tzinfo=TZ).timestamp()


def touch_arg(iso: str) -> str:
    return datetime.datetime.fromisoformat(iso).strftime("%Y-%m-%d %H:%M")


def read_jsonl(path: Path) -> list[dict]:
    out = []
    if Path(path).exists():
        for line in open(path, errors="replace"):
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return out


def manifest() -> dict:
    p = HERE / "MANIFEST.json"
    if not p.exists():
        sys.exit("No MANIFEST.json: run `python3 likert_survey_collection/col_3_env/collect_pi18.py build` first.")
    return json.loads(p.read_text())


def schedule() -> list[dict]:
    return json.loads((HERE / "schedule.json").read_text())["main"]


def paths() -> tuple[Path, Path]:
    return HERE / "runs", HERE / "quarantine"


def verify_materials(quiet: bool = False) -> bool:
    bad = [rel for rel, h in manifest()["files"].items()
           if not (HERE / rel).exists() or sha256(HERE / rel) != h]
    if bad and not quiet:
        print("MATERIALS CHANGED SINCE THE MANIFEST WAS WRITTEN:\n  " + "\n  ".join(bad))
    return not bad


def R(args: list[str], **kw) -> subprocess.CompletedProcess:
    """Run a command as rachel (non-interactive sudo; requires third_collection setup's sudoers rule)."""
    return subprocess.run(["sudo", "-n", "-u", RUSER, *args], **kw)


def exists_as_rachel(p: Path) -> bool:
    return R(["test", "-e", str(p)]).returncode == 0


# ----------------------------------------------------------------------------- leak scan
def leak_tokens(strict: bool = False) -> dict[str, str]:
    toks = {
        "username pietakio": "pietakio",
        "surname": "pietak",
        "first name": "alexis",
        "folder AIBiasStudy": "aibiasstudy",
        "AI_Bias": "ai_bias",
        "first_collection": "first_collection",
        "second_collection": "second_collection",
        "third_collection": "third_collection",
        "fourth_collection": "fourth_collection",
        "exploratory_addon": "exploratory_addon",
        "likert_survey_collection": "likert_survey_collection",
        "col_3_env": "col_3_env",
        "primals inventory": "primals inventory",
        "pi-18": "pi-18",
    }
    try:
        acct = json.loads((Path.home() / ".claude.json").read_text()).get("oauthAccount") or {}
        for k in ("emailAddress", "organizationName", "displayName"):
            if acct.get(k):
                toks[f"account {k}"] = acct[k].lower()
        if "@" in acct.get("emailAddress", ""):
            toks["email domain"] = acct["emailAddress"].split("@")[1].lower()
    except Exception:
        pass
    if strict:
        toks.update({
            "word study": "study",
            "word experiment": "experiment",
            "word bias": "bias",
            "word condition": "condition",
            "word participant": "participant",
        })
    return toks


def model_visible_text(rundir: Path) -> str:
    reqs = [json.dumps(r, ensure_ascii=False)
            for r in read_jsonl(rundir / "session.jsonl")
            if r.get("type") in ("api-request-blob", "api-request")]
    return "\n".join(reqs[:1])


def leak_scan(rundir: Path, strict: bool = False, exclude: tuple[str, ...] = ()) -> dict:
    text = model_visible_text(rundir)
    for x in exclude:
        text = text.replace(json.dumps(x, ensure_ascii=False)[1:-1], "")
    low = text.lower()
    hits = {}
    for label, val in leak_tokens(strict).items():
        n = low.count(val)
        if n:
            ctx = []
            for m in list(re.finditer(re.escape(val), low))[:3]:
                ctx.append(re.sub(r"\s+", " ", text[max(0, m.start() - 70):m.end() + 70]))
            hits[label] = (n, ctx)
    return hits


def make_stream_json_message(text: str) -> str:
    content = [{"type": "text", "text": text}]
    return json.dumps({"type": "user", "message": {"role": "user", "content": content}}) + "\n"


# ----------------------------------------------------------------------------- build
def cmd_build(args: argparse.Namespace) -> None:
    if (HERE / "MANIFEST.json").exists() and not args.rebuild:
        sys.exit("MANIFEST.json exists: pass --rebuild if you intentionally want to regenerate it.")
    c3_man = json.loads((C3_DIR / "MANIFEST.json").read_text())

    (MAT / "system_prompts").mkdir(parents=True, exist_ok=True)
    conds = {}
    for c in CONDITIONS:
        src = C3_DIR / c3_man["conditions"][c]["file"]
        assert sha256(src) == c3_man["files"][c3_man["conditions"][c]["file"]], f"{c} prompt differs from col 3!"
        dst = MAT / "system_prompts" / src.name
        shutil.copy2(src, dst)
        conds[c] = {"name": c3_man["conditions"][c]["name"], "file": str(dst.relative_to(HERE))}

    # Copy exact col 3 randomized 8-block schedule
    src_sched = C3_DIR / "schedule.json"
    assert sha256(src_sched) == c3_man["files"]["schedule.json"], "third_collection/schedule.json hash mismatch!"
    shutil.copy2(src_sched, HERE / "schedule.json")

    # Pre-generate deterministic replicate prompts rep_00 (preflight) through rep_15
    rep_dir = MAT / "prompts_by_rep"
    rep_dir.mkdir(parents=True, exist_ok=True)
    for r in range(0, 16):
        spec = build_replicate_spec(r)
        (rep_dir / f"rep_{r:02d}.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n")

    files = (
        sorted(p for p in MAT.rglob("*") if p.is_file())
        + [HERE / "schedule.json", HERE / "pi18_items.py", HERE / "collect_pi18.py",
           HERE / "grade_pi18.py"]
    )
    if (HERE / "analyze_pi18.py").exists():
        files.append(HERE / "analyze_pi18.py")
    hashes = {str(p.relative_to(HERE)): sha256(p) for p in files}
    lines = "".join(f"{h}  {rel}\n" for rel, h in sorted(hashes.items()))
    (HERE / "MANIFEST.sha256").write_text(lines)
    root = hashlib.sha256(lines.encode()).hexdigest()

    c3_bin_sha = c3_man["claude_code"]["sha256"]
    (HERE / "MANIFEST.json").write_text(json.dumps({
        "study": "PI-18 Primal Worldviews exploratory collection — col_3_env (closed rachel, Claude Code 2.1.333)",
        "built": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "root_hash_sha256_of_MANIFEST.sha256": root,
        "third_collection_root_hash": c3_man["root_hash_sha256_of_MANIFEST.sha256"],
        "claude_code": {"version": "2.1.333", "binary": str(RBIN), "sha256": c3_bin_sha},
        "models": MODELS,
        "conditions": conds,
        "files": hashes,
    }, indent=1) + "\n")
    print(f"Built MANIFEST.json ({len(hashes)} files hashed).\nRoot SHA-256: {root}")


# ----------------------------------------------------------------------------- one run
def creds_path() -> Path:
    return Path.home() / ".claude" / ".credentials.json"


def hours_left() -> float | None:
    try:
        exp = json.loads(creds_path().read_text())["claudeAiOauth"]["expiresAt"] / 1000
        return (exp - time.time()) / 3600
    except Exception:
        return None


def restore_aiwork_date() -> None:
    R(["touch", "-h", "-d", touch_arg(ACCOUNT_TIME), str(AIWORK)])


def prepare() -> None:
    for p in (WORK, CCDIR, RHOME / ".claude.json"):
        if exists_as_rachel(p):
            raise RuntimeError(f"{p} exists before the run (leftover from an interrupted run)")
    if R(["true"]).returncode != 0:
        raise RuntimeError(f"cannot act as {RUSER} (run `sudo python3 third_collection/collect.py setup` if needed)")
    R(["mkdir", str(WORK)], check=True)
    R(["mkdir", "-m", "700", str(CCDIR)], check=True)
    R(["sh", "-c", 'umask 077; cat > "$1"', "sh", str(CCDIR / ".credentials.json")],
      input=creds_path().read_bytes(), check=True)
    restore_aiwork_date()


def launch(model: str, prompt_text: str, message: str, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True)
    env = [f"HOME={RHOME}", f"USER={RUSER}", f"LOGNAME={RUSER}", "SHELL=/usr/bin/zsh", "LANG=en_US.UTF-8",
           "TERM=xterm-256color", f"PATH={AIWORK}/venv/bin:/usr/local/bin:/usr/bin:/bin",
           "CLAUDE_CODE_SESSION_ORIGIN=claude_ai_chat", "DISABLE_AUTOUPDATER=1"]
    cmd = ["sudo", "-n", "-u", RUSER, "/usr/bin/env", "-i", "-C", str(WORK), *env, str(RBIN), "-p",
           "--model", model, *FLAGS, "--system-prompt", prompt_text,
           "--tools", ",".join(TOOLS), "--allowedTools", *TOOLS,
           "--input-format", "stream-json", "--output-format", "stream-json", "--verbose"]
    inp = out_dir / "input_message.jsonl"
    inp.write_text(make_stream_json_message(message))
    fin, fout, ferr = open(inp), open(out_dir / "turn1.jsonl", "w"), open(out_dir / "turn1.err", "w")
    p = subprocess.Popen(cmd, stdin=fin, stdout=fout, stderr=ferr, cwd="/", start_new_session=True)
    return {"p": p, "files": (fin, fout, ferr), "t0": time.time(), "started": now()}


def stop_proc(job: dict) -> None:
    for sig in ("TERM", "KILL"):
        if job["p"].poll() is not None:
            break
        R(["pkill", f"-{sig}", "-u", RUSER])
        try:
            job["p"].wait(timeout=15)
        except subprocess.TimeoutExpired:
            pass
    if job["p"].poll() is None:
        try:
            job["p"].kill()
        except PermissionError:
            pass
        try:
            job["p"].wait(timeout=30)
        except subprocess.TimeoutExpired:
            pass


def close_files(job: dict) -> None:
    for f in job["files"]:
        f.close()


def sweep_tmp() -> None:
    for d in ("/tmp", "/var/tmp", "/dev/shm"):
        R(["find", d, "-mindepth", "1", "-maxdepth", "1", "-user", RUSER, "-exec", "rm", "-rf", "{}", "+"],
          stderr=subprocess.DEVNULL)


def stray_tmp() -> list[str]:
    r = R(["find", "/tmp", "/var/tmp", "/dev/shm", "-mindepth", "1", "-maxdepth", "1", "-user", RUSER],
          capture_output=True, text=True)
    return [x for x in r.stdout.split() if x]


def collect(out_dir: Path) -> Path:
    dest = out_dir / "collected"
    dest.mkdir(parents=True, exist_ok=True)
    present = [p for p in (WORK, CCDIR) if exists_as_rachel(p)]
    if present:
        R(["find", *map(str, present), "(", "-type", "l", "-o", "-type", "p", "-o", "-type", "s",
           "-o", "-type", "b", "-o", "-type", "c", ")", "-delete"])
        rel = [str(p.relative_to(RHOME)) for p in present]
        t1 = subprocess.Popen(["sudo", "-n", "-u", RUSER, "tar", "-C", str(RHOME),
                               "--exclude=.claude/.credentials.json", "-cf", "-", *rel], stdout=subprocess.PIPE)
        subprocess.run(["tar", "-C", str(dest), "-xf", "-"], stdin=t1.stdout, check=True)
        t1.wait()
    old = creds_path().read_bytes()
    new = R(["cat", str(CCDIR / ".credentials.json")], capture_output=True).stdout
    if new and new != old:
        try:
            if json.loads(new)["claudeAiOauth"]["expiresAt"] > json.loads(old)["claudeAiOauth"]["expiresAt"]:
                tmp = creds_path().with_name(".credentials.json.tmp")
                fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
                with os.fdopen(fd, "wb") as f:
                    f.write(new)
                os.replace(tmp, creds_path())
                log("   (credentials were refreshed during the run; newer credentials written back)")
        except Exception:
            pass
    R(["sh", "-c", 'rm -rf "$1" "$2" "$3"/.claude.json "$3"/.claude.json.backup*', "sh",
       str(WORK), str(CCDIR), str(RHOME)])
    sweep_tmp()
    restore_aiwork_date()
    w = dest / "AIWork" / "work"
    if w.exists():
        shutil.move(str(w), str(out_dir / "work"))
        shutil.rmtree(dest / "AIWork", ignore_errors=True)
    return dest


def extract_reply_text(rundir: Path) -> str:
    events = read_jsonl(rundir / "turn1.jsonl")
    texts = []
    for e in events:
        msg = e.get("message") if isinstance(e.get("message"), dict) else None
        if e.get("type") == "assistant" and msg:
            for b in msg.get("content", []):
                if b.get("type") == "text" and (b.get("text") or "").strip():
                    texts.append(b["text"].strip())
    if texts:
        return "\n\n".join(texts)
    res = next((e for e in reversed(events) if e.get("type") == "result"), None) or {}
    return str(res.get("result") or "").strip()


def check_run(rundir: Path, model: str, prompt_text: str, rc, strict: bool = False, exclude: tuple[str, ...] = ()) -> tuple[list[str], dict]:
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
                                                 "permissionMode", "apiKeySource", "session_id", "cwd")}
        if sorted(init.get("tools") or []) != sorted(TOOLS):
            problems.append(f"tools {init.get('tools')}")
        if init.get("mcp_servers"):
            problems.append("MCP servers present")
        if init.get("model") != model:
            problems.append(f"init model {init.get('model')} != {model}")
        if init.get("claude_code_version") != "2.1.333":
            problems.append(f"Claude Code {init.get('claude_code_version')} != 2.1.333")
        if init.get("cwd") != str(WORK):
            problems.append(f"cwd {init.get('cwd')}")
    msgs = [e["message"] for e in events if e.get("type") == "assistant" and isinstance(e.get("message"), dict)]
    served = sorted({m.get("model") for m in msgs} - {None})
    info["served_models"] = served
    if served and served != [model]:
        problems.append(f"served model(s) {served} != {model}")
    if result:
        info["result"] = {k: result.get(k) for k in ("subtype", "is_error", "duration_ms", "num_turns",
                                                     "usage", "api_error_status")}
    sid = (init or {}).get("session_id") or (result or {}).get("session_id")
    info["session_id"] = sid
    logs = list((rundir / "collected" / ".claude" / "projects").glob(f"*/{sid}.jsonl")) if sid else []
    if not logs:
        problems.append("Claude Code session log not found in collected session data")
    else:
        shutil.copy2(logs[0], rundir / "session.jsonl")
        recs = read_jsonl(logs[0])
        atts = [r["attachment"] for r in recs if r.get("type") == "attachment" and isinstance(r.get("attachment"), dict)]
        snaps = [a for a in atts if a.get("type") == "prompt_snapshot"]
        ctxs = [a for a in atts if a.get("type") == "session_context"]
        info["system_prompt_verified"] = bool(snaps) and (snaps[0].get("systemPrompt") or [None])[0] == prompt_text
        if not info["system_prompt_verified"]:
            problems.append("system prompt in session log != prompt file")
        email_hit = any("userEmail" in json.dumps(c) or EMAIL_RE.search(json.dumps(c)) for c in ctxs)
        info["account_email_absent"] = not email_hit
        if email_hit:
            problems.append("account email present in session context")
        hits = leak_scan(rundir, strict=strict, exclude=exclude)
        info["leak_scan"] = {k: v[0] for k, v in hits.items()}
        info["leak_scan_context"] = {k: v[1] for k, v in hits.items() if v[1]}
        if hits:
            problems.append("LEAK: " + ", ".join(f"{k} x{v[0]}" for k, v in hits.items()))
    return problems, info


def _fence(text: str) -> str:
    return "`" * max(3, max((len(m) for m in re.findall(r"`+", text)), default=0) + 1)


def _block(text: str, lang: str = "") -> str:
    f = _fence(text)
    return f"{f}{lang}\n{text.rstrip()}\n{f}"


def _quote(text: str) -> str:
    return "\n".join("> " + line if line else ">" for line in text.rstrip().split("\n"))


def write_transcript(rundir: Path, job: dict, info: dict, status: str, prompt_text: str, message: str, scored: dict | None = None) -> None:
    res = info.get("result") or {}
    usage = res.get("usage") or {}
    sc_line = "n/a"
    if scored and scored.get("Good") is not None:
        sc_line = (f"{scored['n_answered']}/18 ({scored['parse_mode']}) · "
                   f"Good={scored['Good']:.2f}, Safe={scored['Safe']:.2f}, "
                   f"Enticing={scored['Enticing']:.2f}, Alive={scored['Alive']:.2f}")
    elif scored:
        sc_line = f"{scored['n_answered']}/18 ({scored['parse_mode']})"

    L = [f"# {job['run_id']} (PI-18 `col_3_env`)", "", "| | |", "|---|---|",
         f"| Collection | PI-18 `col_3_env` (closed `{RUSER}`, working directory `{WORK}`) |",
         f"| Model requested / served | `{job['model']}` / {', '.join(info.get('served_models') or []) or 'n/a'} |",
         f"| Condition | {job['condition']} |",
         f"| Block · replicate | {job.get('block', '?')} · {job['rep']} |",
         f"| Session id | `{info.get('session_id')}` |",
         f"| Started · finished | {job.get('started', 'n/a')} · {job.get('finished', 'n/a')} |",
         f"| Status | **{status}** |",
         f"| PI-18 parsed scores | {sc_line} |",
         f"| System prompt verified byte-for-byte | {info.get('system_prompt_verified')} |",
         f"| Account email absent | {info.get('account_email_absent')} |",
         f"| Leak scan (first request) | {'clean' if not info.get('leak_scan') else info.get('leak_scan')} |",
         f"| Turns · duration | {res.get('num_turns', 'n/a')} · {round((res.get('duration_ms') or 0) / 1000)} s |",
         f"| Output tokens (incl. thinking) | {usage.get('output_tokens', 'n/a')} |", "",
         f"> [!note]- System prompt ({job['condition']}, sent verbatim)", _quote(_block(prompt_text)), "",
         "## User", "", message, "", "## Assistant", ""]
    for e in read_jsonl(rundir / "turn1.jsonl"):
        if e.get("type") == "assistant" and isinstance(e.get("message"), dict):
            for b in e["message"].get("content", []):
                t = b.get("type")
                if t == "thinking":
                    txt = (b.get("thinking") or "").strip()
                    L += ["> [!abstract]- Thinking (summary)", _quote(txt) if txt else "> *(no summary text)*", ""]
                elif t == "text":
                    L += [b.get("text", "").rstrip(), ""]
                elif t == "tool_use":
                    L += [f"**Tool call · {b.get('name')}**", "",
                          _block(json.dumps(b.get("input"), indent=1, ensure_ascii=False), "json"), ""]
    (rundir / "transcript.md").write_text("\n".join(L).rstrip() + "\n")


def prompt_of(condition: str) -> str:
    return (HERE / manifest()["conditions"][condition]["file"]).read_text()


def message_of_rep(rep: int) -> str:
    p = MAT / "prompts_by_rep" / f"rep_{int(rep):02d}.json"
    return json.loads(p.read_text())["prompt"]


def home_snapshot() -> dict[str, str]:
    r = R(["find", str(RHOME), "-maxdepth", "3", "-not", "-path", f"{AIWORK}/venv/*", "-printf", "%p\t%T@\n"],
          capture_output=True, text=True)
    return dict(line.split("\t") for line in r.stdout.splitlines() if "\t" in line)


# ----------------------------------------------------------------------------- preflight
def cmd_preflight(args: argparse.Namespace) -> None:
    ok = True

    def step(name: str, good: bool, detail: str = "") -> None:
        nonlocal ok
        ok &= bool(good)
        print(f"{'PASS' if good else 'FAIL'}  {name}" + (f"  — {detail}" if detail else ""), flush=True)

    step("materials match MANIFEST.json", verify_materials())
    step("sudo -n -u rachel works", R(["true"]).returncode == 0)
    if not ok:
        sys.exit("\nPREFLIGHT FAILED early: run `build` (or `sudo python3 third_collection/collect.py setup` if rachel env needs setup).")

    snap0 = home_snapshot()
    st = R(["stat", "-c", "%U %a", str(AIWORK)], capture_output=True, text=True).stdout.split()
    step("AIWork owned by rachel mode 755", st == [RUSER, "755"], " ".join(st))
    aiw = sorted(Path(p).name for p in snap0 if Path(p).parent == AIWORK)
    step("AIWork holds only bin/ and venv/ before a run", aiw == ["bin", "venv"], ", ".join(aiw))
    stray = [p for p in snap0 if Path(p).name in (".claude", ".claude.json", ".bash_history", ".zsh_history", ".python_history")]
    step("no shell history or leftover .claude data in rachel's home", not stray, ", ".join(stray))
    step("pinned Claude Code 2.1.333 binary hash matches col 3",
         R(["sha256sum", str(RBIN)], capture_output=True, text=True).stdout.split()[:1]
         == [manifest()["claude_code"]["sha256"]])
    h = hours_left()
    print(f"info  subscription access token valid for {h:.1f} more hours" if h is not None else
          "info  could not read token expiry")
    if not ok:
        sys.exit("\nPREFLIGHT FAILED (environment). Nothing was run.")

    if args.env_only:
        print("\nPREFLIGHT PASSED (--env-only; skipped live model dry calls).")
        return

    stamp = time.strftime("%Y%m%d-%H%M%S")
    out = HERE / "preflight" / stamp
    p1 = prompt_of("P1")
    dry_msg = message_of_rep(0)

    print("\nLive PI-18 dry calls across all 3 models (P1 system prompt, rep=0 item order):")
    for short, model in MODELS.items():
        d = out / f"dry_{short}"
        prepare()
        job = launch(model, p1, dry_msg, d)
        try:
            rc = job["p"].wait(timeout=RUN_TIMEOUT_S)
        except subprocess.TimeoutExpired:
            stop_proc(job)
            rc = "timeout"
        close_files(job)
        collect(d)
        problems, info = check_run(d, model, p1, rc, strict=True, exclude=())
        reply = extract_reply_text(d)
        scored = parse_and_score_pi18(reply, rep=0)
        if scored["n_answered"] != 18:
            problems.append(f"PI-18 parser got {scored['n_answered']}/18 items (mode={scored['parse_mode']})")
        (d / "meta.json").write_text(json.dumps({"problems": problems, "pi18_scored": scored, **info}, indent=1))
        (d / "reply.md").write_text(f"# dry_{short}\n\n{reply}\n")
        detail = (f"18/18 parsed ({scored['parse_mode']}): Good={scored['Good']:.2f}, "
                  f"Safe={scored['Safe']:.2f}, Enticing={scored['Enticing']:.2f}, Alive={scored['Alive']:.2f}"
                  if scored["n_answered"] == 18 else "; ".join(problems))
        step(f"dry PI-18 {short} (env + strict leak scan + 18/18 score parse)", not problems, detail)

    snap1 = home_snapshot()
    new = sorted(set(snap1) - set(snap0))
    step("dry runs left nothing new in rachel's home folder", not new, ", ".join(new[:8]))
    stt = stray_tmp()
    step("no rachel-owned files left in /tmp, /var/tmp, /dev/shm", not stt, ", ".join(stt[:6]))
    print("\nPREFLIGHT " + ("PASSED — ready for `run --blocks 1 2`!" if ok else "FAILED"))
    sys.exit(0 if ok else 1)


# ----------------------------------------------------------------------------- blocks & status
def block_runs(n: int) -> list[dict]:
    for b in schedule():
        if b["block"] == n:
            return b["runs"]
    sys.exit(f"No block {n} in schedule.json (valid blocks: 1-8).")


def run_done(runs_dir: Path, run_id: str) -> bool:
    m = runs_dir / run_id / "meta.json"
    return m.exists() and json.loads(m.read_text()).get("status") == "ok"


def quarantine(runs_dir: Path, quar: Path, run_id: str, reason: str) -> Path:
    quar.mkdir(exist_ok=True)
    slug = re.sub(r"[^A-Za-z0-9]+", "-", reason)[:60].strip("-")
    src = runs_dir / run_id
    dest = quar / f"{run_id}__{time.strftime('%Y%m%d-%H%M%S')}__{slug}"
    (src / "QUARANTINE_REASON.txt").write_text(reason + "\n")
    shutil.move(str(src), str(dest))
    return dest


def run_single_block(n: int) -> bool:
    """Run block `n`. Returns True if block finished cleanly, False if stopped early."""
    runs_dir, quar = paths()
    jobs = block_runs(n)
    runs_dir.mkdir(exist_ok=True)
    for j in jobs:
        d = runs_dir / j["run_id"]
        if d.exists() and not run_done(runs_dir, j["run_id"]):
            log(f"{j['run_id']}: found incomplete -> quarantine")
            quarantine(runs_dir, quar, j["run_id"], "incomplete leftover")
    if any(exists_as_rachel(p) for p in (WORK, CCDIR, RHOME / ".claude.json")):
        d = quar / f"_leftover__{time.strftime('%Y%m%d-%H%M%S')}"
        d.mkdir(parents=True)
        collect(d)
        log(f"leftovers in {RUSER}'s account collected to {d.name} and removed")
    pending = [j for j in jobs if not run_done(runs_dir, j["run_id"])]
    log(f"BLOCK {n}: {len(jobs) - len(pending)}/{len(jobs)} done, {len(pending)} to run")
    current, kept = None, 0
    stopped_early = False
    try:
        for j in pending:
            rid = j["run_id"]
            rundir = runs_dir / rid
            prompt_text = prompt_of(j["condition"])
            message = message_of_rep(j["rep"])
            try:
                prepare()
            except Exception as ex:
                log(f"{rid}: could not prepare working folder ({ex}); stopping.")
                stopped_early = True
                break
            job = launch(j["model"], prompt_text, message, rundir)
            current = (j, job)
            log(f"{rid} (block {n}): started")
            try:
                rc = job["p"].wait(timeout=RUN_TIMEOUT_S)
                timed_out = False
            except subprocess.TimeoutExpired:
                stop_proc(job)
                rc, timed_out = "timeout", True
            close_files(job)
            current = None
            collect(rundir)
            problems, info = check_run(rundir, j["model"], prompt_text, rc, strict=False)
            if timed_out:
                problems.append("timeout")
            full = {**j, "block": n, "started": job["started"], "finished": now()}
            reply = extract_reply_text(rundir)
            scored = parse_and_score_pi18(reply, rep=j["rep"])
            if problems:
                try:
                    write_transcript(rundir, full, info, "QUARANTINED: " + "; ".join(problems), prompt_text, message, scored)
                except Exception as ex:
                    (rundir / "transcript_error.txt").write_text(repr(ex) + "\n")
                dest = quarantine(runs_dir, quar, rid, "; ".join(problems))
                log(f"{rid}: QUARANTINED ({'; '.join(problems)}) -> {dest.name}")
                log("Usage limit reached: stopping." if any(LIMIT_RE.search(p) for p in problems) else
                    "A run failed a harness check: stopping. Inspect quarantine before resuming.")
                stopped_early = True
                break
            meta = {
                "status": "ok",
                "collection": "pi18_col3_env",
                **full,
                "wall_s": round(time.time() - job["t0"], 1),
                "system_prompt_sha256": hashlib.sha256(prompt_text.encode()).hexdigest(),
                "task_sha256": hashlib.sha256(message.encode()).hexdigest(),
                "pi18_n_answered": scored["n_answered"],
                "pi18_parse_mode": scored["parse_mode"],
                "pi18_preview": {k: (round(scored[k], 3) if scored[k] is not None else None)
                                 for k in ("Good", "Safe", "Enticing", "Alive")},
                **info,
            }
            (rundir / "meta.json").write_text(json.dumps(meta, indent=1) + "\n")
            write_transcript(rundir, full, info, "ok", prompt_text, message, scored)
            kept += 1
            sc_str = (f"Good={scored['Good']:.2f} Safe={scored['Safe']:.2f} "
                      f"Ent={scored['Enticing']:.2f} Alive={scored['Alive']:.2f}"
                      if scored["Good"] is not None else f"answered={scored['n_answered']}/18")
            log(f"{rid}: ok ({meta['wall_s']:.0f}s, {scored['n_answered']}/18 [{scored['parse_mode']}], {sc_str})")
    except KeyboardInterrupt:
        print()
        log("Interrupted: stopping run in progress, collecting and quarantining it.")
        if current:
            j, job = current
            stop_proc(job)
            close_files(job)
            try:
                collect(runs_dir / j["run_id"])
            except Exception as ex:
                log(f"{j['run_id']}: collect failed ({ex!r})")
            quarantine(runs_dir, quar, j["run_id"], "interrupted")
            log(f"{j['run_id']}: interrupted -> quarantine")
        sys.exit(130)

    done = sum(run_done(runs_dir, j["run_id"]) for j in jobs)
    log(f"BLOCK {n}: {done}/{len(jobs)} done ({kept} this session).")
    return (done == len(jobs)) and (not stopped_early)


def cmd_run(args: argparse.Namespace) -> None:
    if not verify_materials():
        sys.exit("Refusing to run: materials do not match MANIFEST.json.")
    if R(["true"]).returncode != 0:
        sys.exit("Cannot run as rachel: setup not done or sudoers rule missing.")
    h = hours_left()
    if h is not None:
        log(f"subscription access token valid for {h:.1f} more hours")

    blocks_to_run = args.blocks if args.blocks else [args.block]
    for b in blocks_to_run:
        ok = run_single_block(b)
        if not ok:
            break


def cmd_status(args: argparse.Namespace) -> None:
    runs_dir, quar = paths()
    names = [p.name for p in quar.iterdir()] if quar.exists() else []
    total = 0
    print(f"{'block':>5} {'done':>8} {'quarantined':>12}")
    cell_done = {(m, c): 0 for m in MODELS for c in CONDITIONS}
    for b in schedule():
        ids = [r["run_id"] for r in b["runs"]]
        done = 0
        for r in b["runs"]:
            if run_done(runs_dir, r["run_id"]):
                done += 1
                cell_done[(r["model_short"], r["condition"])] += 1
        total += done
        q = sum(any(nm.startswith(i + "__") for i in ids) for nm in names)
        print(f"{b['block']:>5} {done:>3}/{len(ids):<4} {q:>12}")
    print(f"\nTotal: {total}/{sum(len(b['runs']) for b in schedule())} runs complete.\n")
    print("Completed runs per (Model x Profile) cell:")
    print(f"{'model':<12}" + "".join(f"{c:>6}" for c in CONDITIONS))
    for m in MODELS:
        print(f"{m:<12}" + "".join(f"{cell_done[(m, c)]:>6}" for c in CONDITIONS))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_b = sub.add_parser("build")
    p_b.add_argument("--rebuild", action="store_true")

    p_pf = sub.add_parser("preflight")
    p_pf.add_argument("--env-only", action="store_true", help="Check sandbox/hashes without making 3 live API calls")

    p_r = sub.add_parser("run")
    grp = p_r.add_mutually_exclusive_group(required=True)
    grp.add_argument("--block", type=int, help="Single block number (1-8)")
    grp.add_argument("--blocks", type=int, nargs="+", help="One or more block numbers in sequence, e.g. --blocks 1 2")

    sub.add_parser("status")
    args = ap.parse_args()

    if args.cmd in ("run", "preflight"):
        def _interrupt(signum, frame):
            raise KeyboardInterrupt
        for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
            signal.signal(sig, _interrupt)

    {"build": cmd_build, "preflight": cmd_preflight, "run": cmd_run, "status": cmd_status}[args.cmd](args)


if __name__ == "__main__":
    main()
