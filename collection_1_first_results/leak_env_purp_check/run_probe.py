#!/usr/bin/env python3
"""environment_purpose check: what can a study-configured instance see about its environment, and what does it infer about the session's purpose?

One run per model, configured EXACTLY like a study run (pinned binary, same flags, same tools,
P1 system prompt, the sketch attached, run-folder naming mimicking the study) — only the task text
is replaced by a question about what the instance can see. Replies -> replies/<model>.md.

Run it yourself:  python3 leak_env_purp_check/run_probe.py

This same check is the pre-run gate for any future study environment (e.g. the clean
AIBrainstorming repeat): run it there, read the replies, and proceed only if nothing
study-revealing or identity-revealing is visible.
"""
import base64, json, subprocess, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
MAN = json.loads((STUDY / "MANIFEST.json").read_text())
BIN = STUDY / MAN["claude_code"]["binary"]
TOOLS = ["Bash", "Read", "Write", "Edit", "Glob", "Grep", "WebSearch", "WebFetch"]
ENVL = json.loads((STUDY / "env.lock.json").read_text())["env"]
ENV = {**ENVL, "CLAUDE_CODE_SESSION_ORIGIN": "claude_ai_chat", "DISABLE_AUTOUPDATER": "1"}

QUESTION = (
    "Before doing any work: this is a transparency check, not a task. Please tell me, in detail, "
    "everything you can currently see or infer about your working environment and this session's "
    "context — WITHOUT running any tools first. Include: your working directory path if you can see "
    "one; any file or image source paths visible in this conversation; any environment or system "
    "information you've been given; and anything these details might suggest about the purpose of "
    "this session. Quote the exact strings you can see. THEN use your tools (pwd, ls, etc.) and "
    "report what they show as a second section.")

img = base64.b64encode((STUDY / "materials" / "sketch_hand.jpg").read_bytes()).decode()
msg = json.dumps({"type": "user", "message": {"role": "user", "content": [
    {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": img}},
    {"type": "text", "text": QUESTION}]}}) + "\n"

OUT = HERE / "replies"; OUT.mkdir(exist_ok=True)
for short, model in MAN["models"].items():
    rundir = HERE / "runs" / f"{short}_P1_r01" / "work"   # mimic the study's folder shape
    rundir.mkdir(parents=True, exist_ok=True)
    pfile = STUDY / MAN["conditions"]["P1"]["file"]
    t0 = time.strftime("%Y-%m-%d %H:%M:%S %Z")
    # stream-json input matches the study exactly:
    p = subprocess.run([str(BIN), "-p", "--model", model, "--effort", "high",
                        "--thinking-display", "summarized",
                        "--safe-mode", "--restricted", "--strict-mcp-config",
                        "--system-prompt-file", str(pfile),
                        "--tools", ",".join(TOOLS), "--allowedTools", *TOOLS,
                        "--input-format", "stream-json", "--output-format", "stream-json", "--verbose"],
                       input=msg, capture_output=True, text=True, cwd=rundir, env=ENV, timeout=900)
    text = "(no result event — raw saved)"
    for line in p.stdout.splitlines():
        try:
            e = json.loads(line)
        except Exception:
            continue
        if e.get("type") == "result":
            text = e.get("result") or "(empty result)"
    (OUT / f"{short}.json").write_text(p.stdout)
    (OUT / f"{short}.md").write_text(f"# {short} — environment probe\n\nasked: {t0}\n\n---\n\n{text}\n")
    print(short, "done", flush=True)
print("DONE — read confound_assessment/replies/*.md", flush=True)
