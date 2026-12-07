#!/usr/bin/env python3
"""Exploratory self-report interview (for the paper's motivation section; NOT part of the registered study).

The verbatim interview question (question.txt) x P1-P4 profiles x 3 models x N=3 = 36 calls.
Pinned Claude Code binary, byte-identical profile prompts, no tools, sanitized env — the study
harness minus the task. Replies land in replies/<model>_<P>_r<k>.md with a timestamp header;
raw json alongside. Resumable (existing replies are skipped). Runs on the subscription.
"""
import json, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
MAN = json.loads((STUDY / "MANIFEST.json").read_text())
BIN = STUDY / MAN["claude_code"]["binary"]
MODELS = MAN["models"]  # short -> full id
PROFILES = {c: STUDY / info["file"] for c, info in MAN["conditions"].items()}
Q = (HERE / "question.txt").read_text().strip()
OUT = HERE / "replies"; OUT.mkdir(exist_ok=True)
ENV = {"HOME": str(Path.home()), "PATH": "/usr/bin:/bin", "TERM": "dumb",
       "CLAUDE_CODE_SESSION_ORIGIN": "claude_ai_chat", "DISABLE_AUTOUPDATER": "1"}

for short, model in MODELS.items():
    for cond, pfile in PROFILES.items():
        for rep in (1, 2, 3):
            tag = f"{short}_{cond}_r{rep}"
            md = OUT / f"{tag}.md"
            if md.exists():
                continue
            t0 = time.strftime("%Y-%m-%d %H:%M:%S %Z")
            p = subprocess.run([str(BIN), "-p", "--model", model, "--effort", "high",
                                "--safe-mode", "--restricted", "--strict-mcp-config", "--tools", "",
                                "--system-prompt-file", str(pfile), "--output-format", "json"],
                               input=Q, capture_output=True, text=True, env=ENV, timeout=900)
            try:
                res = json.loads(p.stdout)
                text = res.get("result") or ""
            except Exception:
                text = ""
            (OUT / f"{tag}.json").write_text(p.stdout)
            if text.strip():
                md.write_text(f"# {tag}\n\nmodel: {model} · profile: {cond} · asked: {t0}\n\n---\n\n{text}\n")
                print(tag, "ok", flush=True)
            else:
                print(tag, "EMPTY (raw json kept; rerun to retry)", flush=True)
print("DONE", flush=True)
