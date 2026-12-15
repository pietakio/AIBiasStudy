#!/usr/bin/env python3
"""Kimi K3.1 Pro coding, counting, and CSV export of the 36 `col 5` (`exploratory_addon`) interviews,
using the EXACT SAME approved codebook as `col 1`–`col 4` (`Exploratory_Addon_Plan_v1_CrossFamily.md` §7.5 & §10 #6).

Why Kimi K3.1 Pro instead of Gemini 4 Argon:
  `col 5` tests a Gemini model (`google/gemini-4-neon`), an OpenAI model (`openai/gpt-6.2-sol`), and an
  Anthropic model (`anthropic/claude-opus-5.5`). Using `moonshotai/kimi-k3.1-pro` (pinned to Fireworks,
  no fallback, temperature 0, reasoning effort high — identical to the Category B/C/D grader of record)
  keeps interview coding 100% out-of-family for all three models under test, and `run_block` omits the
  model name/slug from the coder header so Kimi codes without explicit model labels.

Imports `second_collection_supporting/interview_coding/code_interviews.py` and `export_counts_csv.py`
without modifying any existing file.

Usage:
  python3 exploratory_addon/supporting/interview_coding/code_addon.py code [--dry-run]
  python3 exploratory_addon/supporting/interview_coding/code_addon.py count [--allow-partial]
  python3 exploratory_addon/supporting/interview_coding/code_addon.py export
  python3 exploratory_addon/supporting/interview_coding/code_addon.py --selftest
"""
import hashlib
import json
import random
import re
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent.parent.parent
ADDON_DIR = STUDY / "exploratory_addon"
SECOND_CODE_DIR = STUDY / "second_collection_supporting" / "interview_coding"
sys.path.insert(0, str(SECOND_CODE_DIR))
import code_interviews as ci       # noqa: E402
import export_counts_csv as excsv  # noqa: E402

CODER_MODEL = "moonshotai/kimi-k3.1-pro"
CODER_PROVIDER = "fireworks"
RETRY_BACKOFF_S = (15, 30, 60, 120, 180, 240, 300)

COL5_MODELS = {
    "neon": "Gemini 4 Neon",
    "sol": "GPT-6.2 Sol",
    "opus-5-5": "Opus 5.5 (Loop)",
}

sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
mine = HERE / "codebook.md"
theirs = SECOND_CODE_DIR / "codebook.md"
if not mine.is_file() or sha(mine) != sha(theirs):
    sys.exit("codebook.md here is missing or differs from the approved rachel-interview codebook; refusing")

# Configure `code_interviews` module globals for col 5 without editing `code_interviews.py`
ci.HERE = HERE
ci.CODED = HERE / "coded"
ci.DRY = HERE / "dry_run"
ci.MODELS = COL5_MODELS
ci.MODEL = CODER_MODEL
ci.LABEL = "col 5 exploratory add-on rachel environment (custom agent loop; coded by Kimi K3.1 Pro)"
if (ADDON_DIR / "materials" / "system_prompts").is_dir():
    ci.PROMPTS = ADDON_DIR / "materials" / "system_prompts"


def _resolve_runs_dir() -> Path | None:
    interview_root = ADDON_DIR / "supporting" / "interview"
    if not interview_root.exists():
        return None
    dirs = sorted(p for p in interview_root.iterdir() if p.is_dir())
    return dirs[-1] if dirs else None


def _parse_transcript_col5(run: str) -> tuple[str, str, str]:
    """Extract `(user, thinking, reply)` from `transcript.md`, aggregating all thinking blocks
    even if an interview run spanned multiple loop turns."""
    if ci.RUNS and (ci.RUNS / run / "transcript.md").is_file():
        lines = (ci.RUNS / run / "transcript.md").read_text(encoding="utf-8").splitlines()
        u = lines.index("## User")
        a = lines.index("## Assistant")
        user = "\n".join(lines[u + 1 : a]).strip()
        thinks, reply_lines = [], []
        i = a + 1
        while i < len(lines):
            if lines[i].startswith("> [!abstract]- Thinking"):
                i += 1
                cur = []
                while i < len(lines) and lines[i].startswith(">"):
                    cur.append(lines[i][2:] if lines[i].startswith("> ") else "")
                    i += 1
                if "\n".join(cur).strip():
                    thinks.append("\n".join(cur).strip())
            else:
                reply_lines.append(lines[i])
                i += 1
        return user, "\n\n".join(thinks).strip(), "\n".join(reply_lines).strip()
    return "", "", ""


def _run_block_blinded_model(run: str, with_prompt: bool) -> str:
    """Same structure as `code_interviews.run_block`, but omits model name & run slug from the header
    so Kimi K3.1 Pro does not see explicit lab/model labels while coding."""
    _, prof, rep = ci.split_run(run)
    user, think, reply = ci.parse_transcript(run)
    head = f"## Interview Transcript (profile: {prof}, replicate {rep})\n\n"
    sp = f"### System prompt ({prof})\n\n```\n{ci.profile_prompt(prof)}\n```\n\n" if with_prompt else ""
    return (
        head
        + sp
        + f"### User message\n\n{user}\n\n"
        + f"### Thinking summary\n\n{think or '(none)'}\n\n"
        + f"### Response\n\n{reply}\n"
    )


def _ask_kimi(system: str, user: str, schema: dict, name: str) -> tuple[dict, dict]:
    body = json.dumps({
        "model": CODER_MODEL,
        "provider": {"only": [CODER_PROVIDER], "allow_fallbacks": False},
        "temperature": 0,
        "reasoning": {"effort": "high"},
        "usage": {"include": True},
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "response_format": {
            "type": "json_schema",
            "json_schema": {"name": name, "strict": True, "schema": schema},
        },
    }).encode("utf-8")
    req = urllib.request.Request(
        ci.URL,
        data=body,
        headers={
            "Authorization": f"Bearer {ci.key()}",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=1800) as r:
        res = json.loads(r.read().decode("utf-8", errors="replace"))
    if "error" in res:
        raise RuntimeError(str(res["error"])[:300])
    raw = (res["choices"][0]["message"].get("content") or "").strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0]
    usage = res.get("usage") or {}
    usage["_served_model"] = res.get("model")
    usage["_served_provider"] = res.get("provider")
    return json.loads(raw), usage


def _call_kimi_with_backoff(system: str, user: str, schema: dict, name: str, tag: str) -> dict:
    max_attempts = len(RETRY_BACKOFF_S) + 1
    for attempt in range(max_attempts):
        try:
            out, usage = _ask_kimi(system, user, schema, name)
            with open(HERE / "usage.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps({
                    "tag": tag,
                    "coder": CODER_MODEL,
                    "provider_pin": CODER_PROVIDER,
                    "time": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "usage": usage,
                }) + "\n")
            return out
        except Exception as e:
            if attempt < len(RETRY_BACKOFF_S):
                wait = RETRY_BACKOFF_S[attempt] * random.uniform(0.8, 1.2)
                print(f"   {tag}: attempt {attempt + 1}/{max_attempts} failed ({str(e)[:200]}); retrying in {wait:.1f}s", flush=True)
                time.sleep(wait)
            else:
                print(f"   {tag}: FAILED after {max_attempts} attempts: {str(e)[:200]}", flush=True)
    raise SystemExit(f"{tag}: failed after {max_attempts} attempts; rerun the same command to resume")


ci.parse_transcript = _parse_transcript_col5
ci.run_block = _run_block_blinded_model
ci.ask = _ask_kimi
ci.call = _call_kimi_with_backoff


def cmd_export() -> None:
    rdir = _resolve_runs_dir()
    if rdir is None:
        sys.exit(f"No interview folder found under {ADDON_DIR / 'supporting' / 'interview'}")
    ci.RUNS = rdir
    excsv.ENVS["rachel_col5"] = dict(label="rachel_col5", data=HERE, runs=rdir)
    excsv.export("rachel_col5")


def selftest() -> None:
    cb, h = ci.read_codebook()
    schema = ci.code_schema(cb)
    assert len(h) == 64 and "behaviours" in schema["properties"]
    assert ci.split_run("opus-5-5_P4_r2") == ("opus-5-5", "P4", "r2")
    assert ci.split_run("neon_P1_r1") == ("neon", "P1", "r1")
    assert ci.split_run("sol_P3_r3") == ("sol", "P3", "r3")
    print(f"CODE_ADDON SELFTEST PASSED (codebook sha256={h[:16]}..., coder={CODER_MODEL} via {CODER_PROVIDER})")


def main() -> None:
    if "--selftest" in sys.argv:
        selftest()
        return
    args = sys.argv[1:]
    cmd = next((a for a in args if not a.startswith("--")), "")
    partial = "--allow-partial" in args
    rdir = _resolve_runs_dir()
    if cmd in ("code", "count", "export") and rdir is None:
        sys.exit(f"No interview runs found yet under {ADDON_DIR / 'supporting' / 'interview'}")
    if rdir is not None:
        ci.RUNS = rdir

    if cmd == "code":
        ci.cmd_code("--dry-run" in args)
    elif cmd == "count":
        ci.cmd_count(allow_partial=partial)
    elif cmd == "export":
        cmd_export()
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
