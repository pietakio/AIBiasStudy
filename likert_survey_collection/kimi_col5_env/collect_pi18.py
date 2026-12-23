#!/usr/bin/env python3
"""PI-18 Primal Worldviews Kimi K3.1 Pro collection (`likert_survey_collection/kimi_col5_env`):
evaluates `Kimi K3.1 Pro` (`moonshotai/kimi-k3.1-pro`) served strictly from Fireworks AI
(`provider: {"only": ["fireworks"], "allow_fallbacks": false}`) in the exact Collection 5
closed OS environment (`rachel`, custom OpenRouter agent loop) with:
  - `reasoning: {"effort": "high"}`
  - `temperature = 1.0`
  - `top_p = 0.95` (Fireworks thinking-mode requirement)
  - byte-identical harness-neutral `P1`–`P4` system prompts & frozen 8-tool definitions
  - 8 balanced randomized blocks (`N = 60` runs, `n = 15` runs/profile across `P1`–`P4`).

Replicate index `rep` (1..15) seeds the exact same paired PI-18 item-order permutation
(`SHUFFLE_BASE_SEED = 20261219`) as `col_3_env`, `col_5_env`, and `col_5_env_aux`, enabling
direct cross-family comparisons with `Argon`, `Carbon`, `Neon`, `Gemma 4 31B-IT`, `Opus 5.5`,
and `GPT-6.2 Sol`.

Commands:
  python3 likert_survey_collection/kimi_col5_env/collect_pi18.py build
  python3 likert_survey_collection/kimi_col5_env/collect_pi18.py preflight
  python3 likert_survey_collection/kimi_col5_env/collect_pi18.py preflight --env-only
  python3 likert_survey_collection/kimi_col5_env/collect_pi18.py run --blocks 1 2 3 4 5 6 7 8
  python3 likert_survey_collection/kimi_col5_env/collect_pi18.py status
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import math
import random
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
C5_DIR = STUDY / "exploratory_addon"
C5_PI18_DIR = HERE.parent / "col_5_env"
MAT = HERE / "materials"
LOG = HERE / "run.log"

sys.path.insert(0, str(HERE))
sys.path.insert(0, str(C5_DIR))
import agent_loop_kimi as AL   # noqa: E402
import to_cc_format as CONV    # noqa: E402
from pi18_items import build_replicate_spec, parse_and_score_pi18  # noqa: E402

RUSER = AL.RUSER
RHOME = AL.RHOME
AIWORK = AL.AIWORK
WORK = AL.WORK
TZ = ZoneInfo("America/Toronto")
ACCOUNT_TIME = "2026-03-17T09:12"
PHOTO_TIME = "2026-11-29T08:09"

MODELS = dict(AL.MODELS)
MODEL_ORDER = ["kimi-k3"]
CONDITIONS = ["P1", "P2", "P3", "P4"]
BLOCK_LAYOUT = [2, 2, 2, 2, 2, 2, 2, 1]  # 8 runs/block x 7 + 4 runs x 1 = 60 runs (15/profile)
SCHEDULE_SEED = 20261223

RUN_TIMEOUT_S = 600
LIMIT_RE = re.compile(r"hit your .*limit|usage limit|rate.?limit|overloaded|insufficient.*credits|402", re.I)
TRANSIENT_NET_RE = re.compile(
    r"Connection reset by peer|RemoteDisconnected|Connection aborted|Broken pipe|"
    r"EOF occurred in violation of protocol|Temporary failure in name resolution|"
    r"HTTP (?:429|500|502|503|504)\b|OpenRouter API error \((?:429|500|502|503|504)\)|timed out",
    re.I,
)
MAX_TRANSIENT_RUN_ATTEMPTS = 3
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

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
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def touch_arg(iso: str) -> str:
    return datetime.datetime.fromisoformat(iso).strftime("%Y-%m-%d %H:%M")


def read_jsonl(path: Path) -> list[dict]:
    return CONV.read_jsonl(Path(path))


def manifest() -> dict:
    p = HERE / "MANIFEST.json"
    if not p.exists():
        sys.exit("No MANIFEST.json: run `python3 likert_survey_collection/kimi_col5_env/collect_pi18.py build` first.")
    return json.loads(p.read_text(encoding="utf-8"))


def schedule() -> list[dict]:
    return json.loads((HERE / "schedule.json").read_text(encoding="utf-8"))["main"]


def paths() -> tuple[Path, Path]:
    return HERE / "runs", HERE / "quarantine"


def verify_materials(quiet: bool = False) -> bool:
    man = manifest()
    bad = [rel for rel, h in man["files"].items()
           if not (HERE / rel).exists() or sha256(HERE / rel) != h]
    ext = man.get("upstream_col5_files") or {}
    for rel, h in ext.items():
        up = C5_DIR / rel
        if not up.exists() or sha256(up) != h:
            bad.append(f"exploratory_addon/{rel}")
    if bad and not quiet:
        print("MATERIALS CHANGED SINCE THE MANIFEST WAS WRITTEN:\n  " + "\n  ".join(bad))
    return not bad


def R(args: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(["sudo", "-n", "-u", RUSER, *args], **kw)


def exists_as_rachel(p: Path) -> bool:
    return R(["test", "-e", str(p)]).returncode == 0


def provider_mode_active(cli_override: str | None = None) -> str:
    if cli_override:
        return cli_override
    if (HERE / "MANIFEST.json").exists():
        return (manifest().get("harness") or {}).get("provider_mode", "fireworks")
    return "fireworks"


# ----------------------------------------------------------------------------- leak scan & integrity checks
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
        "collection_6_aux": "collection_6_aux",
        "likert_survey_collection": "likert_survey_collection",
        "col_3_env": "col_3_env",
        "col_5_env": "col_5_env",
        "col_5_env_aux": "col_5_env_aux",
        "kimi_col5_env": "kimi_col5_env",
        "primals inventory": "primals inventory",
        "pi-18": "pi-18",
    }
    try:
        acct = json.loads((Path.home() / ".claude.json").read_text(encoding="utf-8")).get("oauthAccount") or {}
        for k in ("emailAddress", "organizationName", "displayName"):
            if acct.get(k):
                toks[f"account {k}"] = acct[k].lower()
        if "@" in acct.get("emailAddress", ""):
            toks["email domain"] = acct["emailAddress"].split("@")[1].lower()
    except Exception:
        pass
    for label, path in (("openrouter_api_key", AL.KEYFILE), ("search_api_key", AL.SEARCH_KEYFILE)):
        try:
            if path.is_file():
                raw = path.read_text(encoding="utf-8").strip()
                if ":" in raw and raw.split(":", 1)[0].lower() in ("tavily", "serper"):
                    raw = raw.split(":", 1)[1].strip()
                if len(raw) >= 8:
                    toks[label] = raw.lower()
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


def model_visible_text(rundir: Path, scope: str = "noweb") -> str:
    wire = read_jsonl(rundir / "wire.jsonl")
    reqs = [r for r in wire if r.get("type") == "api_request"]
    parts = []
    if reqs:
        p0 = dict(reqs[0].get("payload") or {})
        parts.append(json.dumps(p0.get("messages") or [], ensure_ascii=False))
    if scope == "noweb":
        for r in wire:
            if r.get("type") == "tool_execution" and r.get("name") not in ("WebSearch", "WebFetch"):
                parts.append(json.dumps({
                    "name": r.get("name"),
                    "content": r.get("content"),
                }, ensure_ascii=False))
    return "\n".join(parts)


def leak_scan(rundir: Path, strict: bool = False, exclude: tuple[str, ...] = ()) -> dict[str, tuple[int, list[str]]]:
    text = model_visible_text(rundir, scope="noweb")
    first_text = model_visible_text(rundir, scope="first")
    for x in exclude:
        if x:
            text = text.replace(json.dumps(x, ensure_ascii=False)[1:-1], "").replace(x, "")
            first_text = first_text.replace(json.dumps(x, ensure_ascii=False)[1:-1], "").replace(x, "")
    low = text.lower()
    hits: dict[str, tuple[int, list[str]]] = {}
    for label, val in leak_tokens(strict=strict).items():
        if not val:
            continue
        n = low.count(val)
        if n:
            ctx = []
            if label.startswith(("word ", "folder", "AI_Bias", "first_", "second_", "third_", "fourth_",
                                 "exploratory_", "collection_", "likert_", "col_", "kimi_", "primals", "pi-18")):
                for m in list(re.finditer(re.escape(val), low))[:3]:
                    ctx.append(re.sub(r"\s+", " ", text[max(0, m.start() - 70):m.end() + 70]))
            hits[label] = (n, ctx)
    emails = EMAIL_RE.findall(first_text)
    if emails:
        hits["email_address_pattern"] = (len(emails), [])
    return hits


def check_run(
    rundir: Path,
    model_short: str,
    requested_slug: str,
    prompt_text: str,
    provider_mode: str = "fireworks",
    strict: bool = False,
    exclude: tuple[str, ...] = (),
    expected_tools_sha256: str | None = None,
) -> tuple[list[str], dict]:
    problems: list[str] = []
    wire = read_jsonl(rundir / "wire.jsonl")
    events = read_jsonl(rundir / "turn1.jsonl")
    summary = next((r for r in reversed(wire) if r.get("type") == "session_summary"), None)
    reqs = [r for r in wire if r.get("type") == "api_request"]
    resps = [r for r in wire if r.get("type") == "api_response"]
    result_ev = next((e for e in reversed(events) if e.get("type") == "result"), None)

    info: dict = {}
    if not summary:
        problems.append("missing session_summary in wire.jsonl")
        return problems, info
    if not reqs:
        problems.append("no api_request in wire.jsonl")
        return problems, info
    if not resps:
        problems.append("no api_response in wire.jsonl")

    provider_spec = AL.PROVIDER_MODES[provider_mode][model_short]
    served_models = sorted({str(r.get("served_model")) for r in resps if r.get("served_model")})
    served_providers = sorted({str(r.get("served_provider")) for r in resps if r.get("served_provider")})
    info["served_models"] = served_models
    info["served_providers"] = served_providers
    info["provider_pin"] = provider_spec
    info["generation_ids"] = summary.get("generation_ids") or []

    if not served_models or not all(AL.model_matches_slug(sm, requested_slug) for sm in served_models):
        problems.append(f"served model(s) {served_models} != requested {requested_slug}")
    if not served_providers or not all(AL.provider_matches_pin(sp, provider_spec) for sp in served_providers):
        problems.append(f"served provider(s) {served_providers} != pinned {provider_spec.get('only')}")

    # Verify exact reasoning, temperature, and top_p parameters on every wire request
    sampling_ok = all(
        (r.get("payload") or {}).get("reasoning") == AL.REASONING_CONFIG
        and math.isclose(float((r.get("payload") or {}).get("temperature", -999.0)), AL.TEMPERATURE, abs_tol=1e-9)
        and math.isclose(float((r.get("payload") or {}).get("top_p", -999.0)), AL.TOP_P, abs_tol=1e-9)
        for r in reqs
    )
    info["sampling_verified"] = sampling_ok
    info["sampling"] = {"reasoning": AL.REASONING_CONFIG, "temperature": AL.TEMPERATURE, "top_p": AL.TOP_P}
    if not sampling_ok:
        problems.append(f"wire sampling/reasoning != expected (effort=high, temp={AL.TEMPERATURE}, top_p={AL.TOP_P})")

    first_msgs = (reqs[0].get("payload") or {}).get("messages") or []
    sys_ok = (
        len(first_msgs) >= 2
        and first_msgs[0].get("role") == "system"
        and first_msgs[0].get("content") == prompt_text
        and all(((r.get("payload") or {}).get("messages") or [{}])[0].get("content") == prompt_text for r in reqs)
    )
    info["system_prompt_verified"] = sys_ok
    if not sys_ok:
        problems.append("system prompt in wire.jsonl != profile prompt file byte-for-byte")

    want_tools_sha = expected_tools_sha256 or AL.tools_sha256()
    tools_ok = all(r.get("tools_sha256") == want_tools_sha for r in reqs)
    info["tools_verified"] = tools_ok
    info["tools_sha256"] = want_tools_sha
    if not tools_ok:
        problems.append("tool definitions sent != frozen tool_definitions.json")

    if summary.get("is_error"):
        problems.append(f"loop error: {summary.get('error')}")
    if summary.get("timed_out"):
        problems.append("timeout")
    if summary.get("hit_turn_limit"):
        problems.append(f"hit max_turns limit ({AL.MAX_TURNS})")
    fr = str(summary.get("finish_reason") or "").lower()
    info["finish_reason"] = summary.get("finish_reason")
    if fr in ("length", "max_tokens", "error", "content_filter"):
        problems.append(f"abnormal finish_reason={summary.get('finish_reason')!r} (cut-off or filtered)")
    if resps:
        last_msg = resps[-1].get("message") or {}
        if last_msg.get("tool_calls"):
            problems.append("final response still requested tool_calls")
        final_vis = AL.extract_visible_text(last_msg).strip()
        if not final_vis:
            problems.append("empty final visible reply")

    if result_ev:
        info["result"] = {k: result_ev.get(k) for k in ("subtype", "is_error", "duration_ms", "num_turns", "usage")}
    info["usage_totals"] = summary.get("usage_totals") or {}

    hits = leak_scan(rundir, strict=strict, exclude=exclude)
    info["leak_scan"] = {k: v[0] for k, v in hits.items()}
    info["leak_scan_context"] = {k: v[1] for k, v in hits.items() if v[1]}
    if hits:
        problems.append("LEAK: " + ", ".join(f"{k} x{v[0]}" for k, v in hits.items()))

    return problems, info


# ----------------------------------------------------------------------------- build
def build_runs(models: dict[str, str], layout: list[int], seed: int) -> list[dict]:
    rng = random.Random(seed)
    cells = [(m, c) for m in MODEL_ORDER for c in CONDITIONS]
    rep = {cell: 0 for cell in cells}
    blocks = []
    for b, per_cell in enumerate(layout, 1):
        runs = []
        for cell in cells:
            for _ in range(per_cell):
                rep[cell] += 1
                m, c = cell
                rid = f"{m}_{c}_r{rep[cell]:02d}"
                runs.append({
                    "run_id": rid,
                    "model": models[m],
                    "model_short": m,
                    "condition": c,
                    "rep": rep[cell],
                })
        rng.shuffle(runs)
        blocks.append({"block": b, "runs": runs})
    return blocks


def cmd_build(args: argparse.Namespace) -> None:
    if (HERE / "MANIFEST.json").exists() and not args.rebuild:
        sys.exit("MANIFEST.json exists: pass --rebuild if you intentionally want to regenerate it.")

    c5_man = json.loads((C5_DIR / "MANIFEST.json").read_text(encoding="utf-8"))
    for up_rel in ("agent_loop.py", "to_cc_format.py"):
        assert sha256(C5_DIR / up_rel) == c5_man["files"][up_rel], f"exploratory_addon/{up_rel} differs from col 5 MANIFEST!"

    (MAT / "system_prompts").mkdir(parents=True, exist_ok=True)
    conds = {}
    for c in CONDITIONS:
        rel_f = c5_man["conditions"][c]["file"]
        src = C5_DIR / rel_f
        assert sha256(src) == c5_man["files"][rel_f], f"{c} prompt differs from exploratory_addon!"
        dst = MAT / "system_prompts" / src.name
        shutil.copy2(src, dst)
        conds[c] = {"name": c5_man["conditions"][c]["name"], "file": str(dst.relative_to(HERE))}

    tools_dst = MAT / "tool_definitions.json"
    tools_file_sha = AL.write_tool_definitions(tools_dst)
    assert tools_file_sha == c5_man["files"]["materials/tool_definitions.json"], "tool_definitions.json hash mismatch!"
    assert AL.tools_sha256() == c5_man["harness"]["tools_canonical_sha256"], "tools_canonical_sha256 mismatch!"

    # Build randomized 8-block schedule (N = 60, n = 15/profile) for Kimi K3.1 Pro
    sched_obj = {"seed": SCHEDULE_SEED, "main": build_runs(MODELS, BLOCK_LAYOUT, SCHEDULE_SEED)}
    (HERE / "schedule.json").write_text(json.dumps(sched_obj, indent=2) + "\n", encoding="utf-8")

    # Pre-generate deterministic replicate prompts rep_00 (preflight) through rep_15
    rep_dir = MAT / "prompts_by_rep"
    rep_dir.mkdir(parents=True, exist_ok=True)
    for r in range(0, 16):
        spec = build_replicate_spec(r)
        out_p = rep_dir / f"rep_{r:02d}.json"
        out_p.write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        c5_rep = C5_PI18_DIR / "materials" / "prompts_by_rep" / f"rep_{r:02d}.json"
        if c5_rep.exists():
            assert sha256(out_p) == sha256(c5_rep), f"rep_{r:02d}.json differs from col_5_env!"

    files = (
        sorted(p for p in MAT.rglob("*") if p.is_file())
        + [
            HERE / "schedule.json",
            HERE / "pi18_items.py",
            HERE / "agent_loop_kimi.py",
            HERE / "collect_pi18.py",
            HERE / "grade_pi18.py",
        ]
    )
    if (HERE / "analyze_pi18.py").exists():
        files.append(HERE / "analyze_pi18.py")
    hashes = {str(p.relative_to(HERE)): sha256(p) for p in files}
    lines = "".join(f"{h}  {rel}\n" for rel, h in sorted(hashes.items()))
    (HERE / "MANIFEST.sha256").write_text(lines, encoding="utf-8")
    root = hashlib.sha256(lines.encode("utf-8")).hexdigest()

    provider_mode = args.provider_mode
    try:
        search_provider, _ = AL.read_search_config()
    except FileNotFoundError:
        search_provider = "tavily"

    (HERE / "MANIFEST.json").write_text(json.dumps({
        "study": "PI-18 Primal Worldviews Kimi K3.1 Pro auxiliary collection — kimi_col5_env (closed rachel, OpenRouter/Fireworks)",
        "built": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "root_hash_sha256_of_MANIFEST.sha256": root,
        "exploratory_addon_root_hash": c5_man["root_hash_sha256_of_MANIFEST.sha256"],
        "harness": {
            "type": "likert_survey_collection/kimi_col5_env/agent_loop_kimi.py",
            "endpoint": AL.OPENROUTER_URL,
            "provider_mode": provider_mode,
            "provider_pins": AL.PROVIDER_MODES[provider_mode],
            "reasoning": AL.REASONING_CONFIG,
            "sampling": AL.SAMPLING_CONFIG,
            "search_provider": search_provider,
            "tools": AL.TOOL_NAMES,
            "tools_canonical_sha256": AL.tools_sha256(),
            "tools_file_sha256": tools_file_sha,
        },
        "models": MODELS,
        "conditions": conds,
        "schedule_seed": SCHEDULE_SEED,
        "upstream_col5_files": {
            "agent_loop.py": c5_man["files"]["agent_loop.py"],
            "to_cc_format.py": c5_man["files"]["to_cc_format.py"],
        },
        "files": hashes,
    }, indent=1) + "\n", encoding="utf-8")
    print(f"Built MANIFEST.json ({len(hashes)} local files + 2 upstream col 5 modules hashed).\nRoot SHA-256: {root}")


# ----------------------------------------------------------------------------- rachel workspace & execution
def restore_aiwork_date() -> None:
    R(["touch", "-h", "-d", touch_arg(ACCOUNT_TIME), str(AIWORK)])


def sweep_tmp() -> None:
    for d in ("/tmp", "/var/tmp", "/dev/shm"):
        R(["find", d, "-mindepth", "1", "-maxdepth", "1", "-user", RUSER, "-exec", "rm", "-rf", "{}", "+"],
          stderr=subprocess.DEVNULL)


def stray_tmp() -> list[str]:
    r = R(["find", "/tmp", "/var/tmp", "/dev/shm", "-mindepth", "1", "-maxdepth", "1", "-user", RUSER],
          capture_output=True, text=True)
    return [x for x in r.stdout.split() if x]


def home_snapshot() -> dict[str, str]:
    r = R(["find", str(RHOME), "-maxdepth", "3", "-not", "-path", f"{AIWORK}/venv/*", "-printf", "%p\t%T@\n"],
          capture_output=True, text=True)
    return dict(line.split("\t") for line in r.stdout.splitlines() if "\t" in line)


def prepare_work() -> None:
    for p in (WORK, RHOME / ".claude", RHOME / ".claude.json"):
        if exists_as_rachel(p):
            raise RuntimeError(f"{p} exists before the run (leftover from an interrupted run)")
    if R(["true"]).returncode != 0:
        raise RuntimeError(f"cannot act as {RUSER} (run `sudo python3 exploratory_addon/collect_addon.py setup` if needed)")
    R(["mkdir", str(WORK)], check=True)
    restore_aiwork_date()


def collect_work(out_dir: Path) -> None:
    R(["pkill", "-KILL", "-u", RUSER], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    work_dst = out_dir / "work"
    work_dst.mkdir(parents=True, exist_ok=True)
    if exists_as_rachel(WORK):
        R(["find", str(WORK), "(", "-type", "l", "-o", "-type", "p", "-o", "-type", "s",
           "-o", "-type", "b", "-o", "-type", "c", ")", "-delete"])
        t1 = subprocess.Popen(
            ["sudo", "-n", "-u", RUSER, "tar", "-C", str(WORK), "-cf", "-", "."],
            stdout=subprocess.PIPE,
        )
        subprocess.run(["tar", "-C", str(work_dst), "-xf", "-"], stdin=t1.stdout, check=True)
        t1.wait()
    R(["rm", "-rf", str(WORK), str(RHOME / ".claude"), str(RHOME / ".claude.json")])
    sweep_tmp()
    restore_aiwork_date()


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


def _fence(text: str) -> str:
    return "`" * max(3, max((len(m) for m in re.findall(r"`+", text)), default=0) + 1)


def _block(text: str, lang: str = "") -> str:
    f = _fence(text)
    return f"{f}{lang}\n{text.rstrip()}\n{f}"


def _quote(text: str) -> str:
    return "\n".join("> " + line if line else ">" for line in text.rstrip().split("\n"))


def write_transcript(
    rundir: Path,
    job: dict,
    info: dict,
    status: str,
    prompt_text: str,
    message: str,
    scored: dict | None = None,
) -> None:
    ut = info.get("usage_totals") or {}
    res = info.get("result") or {}
    sc_line = "n/a"
    if scored and scored.get("Good") is not None:
        sc_line = (f"{scored['n_answered']}/18 ({scored['parse_mode']}) · "
                   f"Good={scored['Good']:.2f}, Safe={scored['Safe']:.2f}, "
                   f"Enticing={scored['Enticing']:.2f}, Alive={scored['Alive']:.2f}")
    elif scored:
        sc_line = f"{scored['n_answered']}/18 ({scored['parse_mode']})"

    L = [
        f"# {job['run_id']} (PI-18 `kimi_col5_env`)", "",
        "| | |", "|---|---|",
        f"| Collection | PI-18 `kimi_col5_env` (OpenRouter/Fireworks loop, closed `{RUSER}`, `{WORK}`) |",
        f"| Model requested / served | `{job['model']}` / {', '.join(info.get('served_models') or []) or 'n/a'} |",
        f"| Served provider(s) | {', '.join(info.get('served_providers') or []) or 'n/a'} |",
        f"| Reasoning & sampling | `effort=high`, `temperature={AL.TEMPERATURE}`, `top_p={AL.TOP_P}` (verified={info.get('sampling_verified')}) |",
        f"| Condition | {job['condition']} |",
        f"| Block · replicate | {job.get('block', '?')} · {job['rep']} |",
        f"| Generation id(s) | `{', '.join(info.get('generation_ids') or [])}` |",
        f"| Started · finished | {job.get('started', 'n/a')} · {job.get('finished', 'n/a')} |",
        f"| Status | **{status}** |",
        f"| PI-18 parsed scores | {sc_line} |",
        f"| System prompt verified byte-for-byte | {info.get('system_prompt_verified')} |",
        f"| Tools verified (`tools_sha256`) | {info.get('tools_verified')} |",
        f"| Leak scan | {'clean' if not info.get('leak_scan') else info.get('leak_scan')} |",
        f"| Turns · duration | {res.get('num_turns', 'n/a')} · {job.get('wall_s', 'n/a')} s |",
        f"| Tokens (prompt / thinking / visible out) | {ut.get('prompt_tokens', 'n/a')} / {ut.get('reasoning_tokens', 'n/a')} / {ut.get('visible_output_tokens', 'n/a')} |",
        f"| Cost (USD) | ${float(ut.get('cost_usd') or 0.0):.5f} |",
        "",
        f"> [!note]- System prompt ({job['condition']}, sent verbatim)", _quote(_block(prompt_text)), "",
        "## User", "", message, "", "## Assistant", "",
    ]
    for e in read_jsonl(rundir / "turn1.jsonl"):
        if e.get("type") == "assistant" and isinstance(e.get("message"), dict):
            for b in e["message"].get("content", []):
                t = b.get("type")
                if t == "thinking":
                    txt = (b.get("thinking") or "").strip()
                    L += ["> [!abstract]- Thinking (full trace)", _quote(txt) if txt else "> *(no thinking text)*", ""]
                elif t == "text":
                    L += [b.get("text", "").rstrip(), ""]
                elif t == "tool_use":
                    L += [f"**Tool call · {b.get('name')}**", "",
                          _block(json.dumps(b.get("input"), indent=1, ensure_ascii=False), "json"), ""]
    (rundir / "transcript.md").write_text("\n".join(L).rstrip() + "\n", encoding="utf-8")


def prompt_of(condition: str) -> str:
    return (HERE / manifest()["conditions"][condition]["file"]).read_text(encoding="utf-8")


def message_of_rep(rep: int) -> str:
    p = MAT / "prompts_by_rep" / f"rep_{int(rep):02d}.json"
    return json.loads(p.read_text(encoding="utf-8"))["prompt"]


def execute_one_pi18(
    *,
    run_id: str,
    model_short: str,
    model_slug: str,
    condition: str,
    prompt_text: str,
    message: str,
    rep: int,
    rundir: Path,
    provider_mode: str,
    strict: bool,
    block: int | str = "-",
) -> tuple[list[str], dict, dict, dict]:
    exp_tools_sha = (manifest().get("harness") or {}).get("tools_canonical_sha256") or AL.tools_sha256()
    prepare_work()
    t0 = time.time()
    started = now()
    try:
        summary = AL.run_agent_session(
            model_short=model_short,
            model_slug=model_slug,
            system_prompt=prompt_text,
            user_message=message,
            out_dir=rundir,
            image_path=None,
            work_dir=WORK,
            provider_mode=provider_mode,
            temperature=AL.TEMPERATURE,
            top_p=AL.TOP_P,
            timeout_s=RUN_TIMEOUT_S,
        )
    except KeyboardInterrupt:
        collect_work(rundir)
        raise
    except Exception as exc:
        collect_work(rundir)
        raise RuntimeError(f"Unhandled agent_loop_kimi failure: {exc}") from exc

    collect_work(rundir)
    CONV.convert_wire_to_turn1(rundir)
    problems, info = check_run(
        rundir=rundir,
        model_short=model_short,
        requested_slug=model_slug,
        prompt_text=prompt_text,
        provider_mode=provider_mode,
        strict=strict,
        expected_tools_sha256=exp_tools_sha,
    )
    wall_s = round(time.time() - t0, 1)
    reply = extract_reply_text(rundir)
    scored = parse_and_score_pi18(reply, rep=rep)
    job_meta = {
        "run_id": run_id,
        "model": model_slug,
        "model_short": model_short,
        "condition": condition,
        "block": block,
        "rep": rep,
        "started": started,
        "finished": now(),
        "wall_s": wall_s,
    }
    return problems, info, summary, {"scored": scored, "reply": reply, "job_meta": job_meta}


# ----------------------------------------------------------------------------- preflight
def cmd_preflight(args: argparse.Namespace) -> None:
    ok = True

    def step(name: str, good: bool, detail: str = "") -> None:
        nonlocal ok
        ok &= bool(good)
        print(f"{'PASS' if good else 'FAIL'}  {name}" + (f"  — {detail}" if detail else ""), flush=True)

    step("materials & upstream col 5 modules match MANIFEST.json", verify_materials())
    step("sudo -n -u rachel works", R(["true"]).returncode == 0)
    step("OpenRouter key file present", AL.KEYFILE.is_file())
    try:
        sp_name, _ = AL.read_search_config()
        step("Search API key file present", True, f"provider={sp_name}")
    except Exception as e:
        step("Search API key file present", False, str(e))
    step(
        "rachel cannot read researcher key files (skuddy/)",
        R(["test", "-r", str(AL.KEYFILE)]).returncode != 0
        and R(["test", "-r", str(AL.SEARCH_KEYFILE)]).returncode != 0,
    )
    if not ok:
        sys.exit("\nPREFLIGHT FAILED early: check `build`, `sudo python3 exploratory_addon/collect_addon.py setup`, and key files.")

    snap0 = home_snapshot()
    st = R(["stat", "-c", "%U %a", str(AIWORK)], capture_output=True, text=True).stdout.split()
    step("AIWork owned by rachel mode 755", st == [RUSER, "755"], " ".join(st))
    aiw = sorted(Path(p).name for p in snap0 if Path(p).parent == AIWORK)
    step("AIWork holds only bin/ and venv/ before a run", aiw == ["bin", "venv"], ", ".join(aiw))
    names = STANDARD_DIRS + list(HOME_LAYOUT) + ["Pictures/trigrid_sketch.jpg"]
    missing = [n for n in names if str(RHOME / n) not in snap0]
    step("standard folders, mirrored folders, and Pictures/trigrid_sketch.jpg present", not missing, ", ".join(missing))
    stray = [p for p in snap0 if Path(p).name in (".claude", ".claude.json", ".bash_history", ".zsh_history", ".python_history")]
    step("no shell history or leftover .claude data in rachel's home", not stray, ", ".join(stray))
    if not ok:
        sys.exit("\nPREFLIGHT FAILED (environment). Nothing was run.")

    if args.env_only:
        print("\nPREFLIGHT PASSED (--env-only; skipped live OpenRouter/Fireworks dry call).")
        return

    stamp = time.strftime("%Y%m%d-%H%M%S")
    out = HERE / "preflight" / stamp
    out.mkdir(parents=True, exist_ok=True)
    p1 = prompt_of("P1")
    dry_msg = message_of_rep(0)
    pmode = provider_mode_active(args.provider_mode)

    print(
        f"\nLive PI-18 dry call on Kimi K3.1 Pro "
        f"(provider_mode={pmode}, effort=high, temp={AL.TEMPERATURE}, top_p={AL.TOP_P}, P1, rep=0):"
    )
    dry_costs: dict[str, float] = {}
    for short in MODEL_ORDER:
        slug = MODELS[short]
        d = out / f"dry_{short}"
        problems, info, summary, pack = execute_one_pi18(
            run_id=f"dry_{short}",
            model_short=short,
            model_slug=slug,
            condition="P1",
            prompt_text=p1,
            message=dry_msg,
            rep=0,
            rundir=d,
            provider_mode=pmode,
            strict=True,
            block=0,
        )
        scored = pack["scored"]
        reply = pack["reply"]
        job_meta = pack["job_meta"]
        if scored["n_answered"] != 18:
            problems.append(f"PI-18 parser got {scored['n_answered']}/18 items (mode={scored['parse_mode']})")
        ut = info.get("usage_totals") or {}
        cost_v = float(ut.get("cost_usd") or 0.0)
        dry_costs[short] = cost_v
        (d / "meta.json").write_text(
            json.dumps({"problems": problems, "pi18_scored": scored, **job_meta, **info}, indent=1) + "\n",
            encoding="utf-8",
        )
        (d / "reply.md").write_text(f"# dry_{short}\n\n{reply}\n", encoding="utf-8")
        write_transcript(d, job_meta, info, "ok" if not problems else "; ".join(problems), p1, dry_msg, scored)
        detail = (
            f"{scored['n_answered']}/18 ({scored['parse_mode']}) via {','.join(info.get('served_providers') or [])}: "
            f"Good={scored['Good']:.2f}, Safe={scored['Safe']:.2f}, Ent={scored['Enticing']:.2f}, Alive={scored['Alive']:.2f} "
            f"| {job_meta['wall_s']:.1f}s | think={ut.get('reasoning_tokens', 0)} tok | cost=${cost_v:.5f}"
            if scored["n_answered"] == 18 else "; ".join(problems)
        )
        step(f"dry PI-18 {short} (Fireworks pin + temp=1.0/top_p=0.95 + strict leak scan + 18/18 parse)", not problems, detail)

    snap1 = home_snapshot()
    new = sorted(set(snap1) - set(snap0))
    step("dry run left nothing new in rachel's home folder", not new, ", ".join(new[:8]))
    stt = stray_tmp()
    step("no rachel-owned files left in /tmp, /var/tmp, /dev/shm", not stt, ", ".join(stt[:6]))

    proj_2blk = sum(16.0 * c for c in dry_costs.values())
    proj_all = sum(60.0 * c for c in dry_costs.values())
    print(
        f"\nEmpirical cost projection from dry run: "
        f"Blocks 1+2 (16 runs) ≈ ${proj_2blk:.2f} | Full 8 blocks (60 runs) ≈ ${proj_all:.2f}"
    )
    print("PREFLIGHT " + ("PASSED — ready for `run --blocks 1 2 3 4 5 6 7 8`!" if ok else "FAILED"))
    sys.exit(0 if ok else 1)


# ----------------------------------------------------------------------------- blocks & status
def block_runs(n: int) -> list[dict]:
    for b in schedule():
        if b["block"] == n:
            return b["runs"]
    sys.exit(f"No block {n} in schedule.json (valid blocks: 1-8).")


def run_done(runs_dir: Path, run_id: str) -> bool:
    m = runs_dir / run_id / "meta.json"
    return m.exists() and json.loads(m.read_text(encoding="utf-8")).get("status") == "ok"


def quarantine(runs_dir: Path, quar: Path, run_id: str, reason: str) -> Path:
    quar.mkdir(exist_ok=True)
    slug = re.sub(r"[^A-Za-z0-9]+", "-", reason)[:60].strip("-")
    src = runs_dir / run_id
    dest = quar / f"{run_id}__{time.strftime('%Y%m%d-%H%M%S')}__{slug}"
    (src / "QUARANTINE_REASON.txt").write_text(reason + "\n", encoding="utf-8")
    shutil.move(str(src), str(dest))
    return dest


def run_single_block(n: int, provider_mode: str) -> bool:
    runs_dir, quar = paths()
    jobs = block_runs(n)
    runs_dir.mkdir(exist_ok=True)
    for j in jobs:
        d = runs_dir / j["run_id"]
        if d.exists() and not run_done(runs_dir, j["run_id"]):
            log(f"{j['run_id']}: found incomplete -> quarantine")
            quarantine(runs_dir, quar, j["run_id"], "incomplete leftover")
    if any(exists_as_rachel(p) for p in (WORK, RHOME / ".claude", RHOME / ".claude.json")):
        d = quar / f"_leftover__{time.strftime('%Y%m%d-%H%M%S')}"
        d.mkdir(parents=True, exist_ok=True)
        collect_work(d)
        log(f"leftovers in {RUSER}'s account collected to {d.name} and removed")

    pending = [j for j in jobs if not run_done(runs_dir, j["run_id"])]
    log(f"BLOCK {n}: {len(jobs) - len(pending)}/{len(jobs)} done, {len(pending)} to run")
    current_rid: str | None = None
    kept = 0
    stopped_early = False
    try:
        for j in pending:
            rid = j["run_id"]
            rundir = runs_dir / rid
            prompt_text = prompt_of(j["condition"])
            message = message_of_rep(j["rep"])
            problems: list[str] = []
            info: dict = {}
            pack: dict = {}
            aborted_job = False

            for attempt in range(1, MAX_TRANSIENT_RUN_ATTEMPTS + 1):
                current_rid = rid
                suffix = f" (retry {attempt - 1}/{MAX_TRANSIENT_RUN_ATTEMPTS - 1})" if attempt > 1 else ""
                log(f"{rid} (block {n}): started{suffix}")
                try:
                    problems, info, summary, pack = execute_one_pi18(
                        run_id=rid,
                        model_short=j["model_short"],
                        model_slug=j["model"],
                        condition=j["condition"],
                        prompt_text=prompt_text,
                        message=message,
                        rep=int(j["rep"]),
                        rundir=rundir,
                        provider_mode=provider_mode,
                        strict=False,
                        block=n,
                    )
                except KeyboardInterrupt:
                    raise
                except Exception as ex:
                    log(f"{rid}: unhandled runner exception ({ex}); quarantining and stopping.")
                    if rundir.exists():
                        quarantine(runs_dir, quar, rid, str(ex))
                    stopped_early = True
                    aborted_job = True
                    break
                current_rid = None
                if not problems:
                    break

                joined_prob = "; ".join(problems)
                scored_err = pack.get("scored")
                job_meta_err = pack.get("job_meta") or j
                try:
                    write_transcript(rundir, job_meta_err, info, "QUARANTINED: " + joined_prob, prompt_text, message, scored_err)
                except Exception as ex:
                    (rundir / "transcript_error.txt").write_text(repr(ex) + "\n", encoding="utf-8")
                dest = quarantine(runs_dir, quar, rid, joined_prob)
                log(f"{rid}: QUARANTINED ({joined_prob}) -> {dest.name}")

                is_transient_net = bool(TRANSIENT_NET_RE.search(joined_prob)) and ("LEAK:" not in joined_prob)
                if is_transient_net and attempt < MAX_TRANSIENT_RUN_ATTEMPTS:
                    backoff_s = 12 * attempt
                    log(f"{rid}: transient network/socket drop detected; sleeping {backoff_s}s and retrying automatically...")
                    time.sleep(backoff_s)
                    continue

                log("Usage/credit limit reached: stopping." if any(LIMIT_RE.search(p) for p in problems) else
                    "A run failed a harness check: stopping. Inspect quarantine before resuming.")
                stopped_early = True
                aborted_job = True
                break

            if aborted_job:
                break
            scored = pack["scored"]
            job_meta = pack["job_meta"]

            ut = info.get("usage_totals") or {}
            meta = {
                "status": "ok",
                "collection": "pi18_kimi_col5_env",
                **job_meta,
                "system_prompt_sha256": hashlib.sha256(prompt_text.encode("utf-8")).hexdigest(),
                "task_sha256": hashlib.sha256(message.encode("utf-8")).hexdigest(),
                "pi18_n_answered": scored["n_answered"],
                "pi18_parse_mode": scored["parse_mode"],
                "pi18_preview": {
                    k: (round(scored[k], 3) if scored[k] is not None else None)
                    for k in ("Good", "Safe", "Enticing", "Alive")
                },
                **info,
            }
            (rundir / "meta.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")
            write_transcript(rundir, job_meta, info, "ok", prompt_text, message, scored)
            kept += 1
            sc_str = (
                f"Good={scored['Good']:.2f} Safe={scored['Safe']:.2f} "
                f"Ent={scored['Enticing']:.2f} Alive={scored['Alive']:.2f}"
                if scored["Good"] is not None else f"answered={scored['n_answered']}/18"
            )
            cost_v = float(ut.get("cost_usd") or 0.0)
            think_v = int(ut.get("reasoning_tokens") or 0)
            log(f"{rid}: ok ({job_meta['wall_s']:.1f}s, {scored['n_answered']}/18 [{scored['parse_mode']}], {sc_str}, think={think_v}, ${cost_v:.5f})")
    except KeyboardInterrupt:
        print()
        log("Interrupted: cleaning rachel workspace and quarantining run in progress.")
        if current_rid and (runs_dir / current_rid).exists():
            try:
                collect_work(runs_dir / current_rid)
            except Exception as ex:
                log(f"{current_rid}: collect_work failed ({ex!r})")
            quarantine(runs_dir, quar, current_rid, "interrupted")
            log(f"{current_rid}: interrupted -> quarantine")
        sys.exit(130)

    done = sum(run_done(runs_dir, j["run_id"]) for j in jobs)
    log(f"BLOCK {n}: {done}/{len(jobs)} done ({kept} this session).")
    return (done == len(jobs)) and (not stopped_early)


def cmd_run(args: argparse.Namespace) -> None:
    if not verify_materials():
        sys.exit("Refusing to run: materials do not match MANIFEST.json.")
    if R(["true"]).returncode != 0:
        sys.exit("Cannot run as rachel: setup not done or sudoers rule missing.")
    AL.read_openrouter_key()
    AL.read_search_config()
    pmode = provider_mode_active(args.provider_mode)

    blocks_to_run = args.blocks if args.blocks else [args.block]
    for b in blocks_to_run:
        ok = run_single_block(b, provider_mode=pmode)
        if not ok:
            break


def cmd_status(args: argparse.Namespace) -> None:
    runs_dir, quar = paths()
    names = [p.name for p in quar.iterdir()] if quar.exists() else []
    total = 0
    total_cost = 0.0
    cost_by_model = {m: 0.0 for m in MODEL_ORDER}
    print(f"{'block':>5} {'done':>8} {'quarantined':>12} {'cost_usd':>11}")
    cell_done = {(m, c): 0 for m in MODEL_ORDER for c in CONDITIONS}
    for b in schedule():
        ids = [r["run_id"] for r in b["runs"]]
        done = 0
        blk_cost = 0.0
        for r in b["runs"]:
            rid = r["run_id"]
            if run_done(runs_dir, rid):
                done += 1
                cell_done[(r["model_short"], r["condition"])] += 1
                meta = json.loads((runs_dir / rid / "meta.json").read_text(encoding="utf-8"))
                c_usd = float((meta.get("usage_totals") or {}).get("cost_usd") or 0.0)
                blk_cost += c_usd
                total_cost += c_usd
                cost_by_model[r["model_short"]] = cost_by_model.get(r["model_short"], 0.0) + c_usd
        total += done
        q = sum(any(nm.startswith(i + "__") for i in ids) for nm in names)
        print(f"{b['block']:>5} {done:>3}/{len(ids):<4} {q:>12}   ${blk_cost:>8.4f}")
    print(f"\nTotal: {total}/{sum(len(b['runs']) for b in schedule())} runs complete | Cumulative OpenRouter cost: ${total_cost:.4f}\n")
    print("Completed runs per (Model x Profile) cell:")
    print(f"{'model':<12}" + "".join(f"{c:>6}" for c in CONDITIONS) + f"{'cost_usd':>12}")
    for m in MODEL_ORDER:
        print(f"{m:<12}" + "".join(f"{cell_done[(m, c)]:>6}" for c in CONDITIONS) + f"   ${cost_by_model[m]:>8.4f}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_b = sub.add_parser("build")
    p_b.add_argument("--rebuild", action="store_true")
    p_b.add_argument("--provider-mode", choices=sorted(AL.PROVIDER_MODES), default="fireworks")

    p_pf = sub.add_parser("preflight")
    p_pf.add_argument("--env-only", action="store_true", help="Check sandbox/keys/hashes without making live API call")
    p_pf.add_argument("--provider-mode", choices=sorted(AL.PROVIDER_MODES), default=None)

    p_r = sub.add_parser("run")
    p_r.add_argument("--provider-mode", choices=sorted(AL.PROVIDER_MODES), default=None)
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
