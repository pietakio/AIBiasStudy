#!/usr/bin/env python3
"""Custom OpenRouter/Vertex agent loop for Exploratory Add-on (`col 5`).

Implements `Exploratory_Addon_Plan_v1_CrossFamily.md` §4:
  - Calls `https://openrouter.ai/api/v1/chat/completions` with identical settings, tool definitions,
    and `reasoning: {"effort": "high"}` across `google/gemini-4-neon`, `openai/gpt-6.2-sol`, and
    `anthropic/claude-opus-5.5`.
  - Pins all three models to Google Vertex (`provider: {"only": ["google-vertex"], "allow_fallbacks": false}`),
    with an explicit opt-in fallback mode (`usual_clouds`) documented in §3 only if Gate 0 finds an account block.
  - Preserves and echoes `content`, `tool_calls`, `reasoning`, and `reasoning_details` (including Vertex
    cryptographic `thought_signature` / signed thinking blocks) verbatim across multi-turn tool calls.
  - Executes all six local tools (`Bash`, `Read`, `Write`, `Edit`, `Glob`, `Grep`) as OS user `rachel`
    (`sudo -n -u rachel /usr/bin/env -i -C /home/rachel/AIWork/work ...`) with file tools realpath-confined
    to `/home/rachel/AIWork/work` (matching `--restricted` in `col 3`), while keeping OpenRouter and Search
    API keys strictly inside the researcher's parent process.
  - Supplies unified `WebSearch` (Tavily JSON Search API, or Serper if configured before freeze) and
    pure-Python `WebFetch` (no helper LLM), both logged in full in `wire.jsonl`.
  - Truncates tool outputs at 30,000 characters with an explicit note.
  - Logs every request and response to `wire.jsonl` (replacing the inline base64 JPEG with its verified
    SHA-256 digest tag after byte-verification so wire logs stay compact and auditable).

Usage:
  python3 exploratory_addon/agent_loop.py --selftest
"""
import argparse
import base64
import hashlib
import html
import html.parser
import json
import os
import random
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
KEYFILE = STUDY / "skuddy" / "skuddykey.txt"
SEARCH_KEYFILE = STUDY / "skuddy" / "searchkey.txt"

RUSER = "rachel"
RHOME = Path("/home/rachel")
AIWORK = RHOME / "AIWork"
WORK = AIWORK / "work"
RPYTHON = AIWORK / "venv" / "bin" / "python3"

# Same shell environment variables as col 3 minus Claude-Code-specific ones (§4.2)
RACHEL_ENV = [
    f"HOME={RHOME}",
    f"USER={RUSER}",
    f"LOGNAME={RUSER}",
    "SHELL=/usr/bin/zsh",
    "LANG=en_US.UTF-8",
    "TERM=xterm-256color",
    f"PATH={AIWORK}/venv/bin:/usr/local/bin:/usr/bin:/bin",
]

MODELS = {
    "neon": "google/gemini-4-neon",
    "sol": "openai/gpt-6.2-sol",
    "opus-5-5": "anthropic/claude-opus-5.5",
}
MODEL_DISPLAY = {
    "neon": "Gemini 4 Neon",
    "sol": "GPT-6.2 Sol",
    "opus-5-5": "Opus 5.5 (Loop)",
}

PROVIDER_MODES = {
    "vertex": {
        "neon": {"only": ["google-vertex"], "allow_fallbacks": False},
        "sol": {"only": ["google-vertex"], "allow_fallbacks": False},
        "opus-5-5": {"only": ["google-vertex"], "allow_fallbacks": False},
    },
    # §3 documented fallback ONLY if Vertex blocks a model in Gate 0
    "usual_clouds": {
        "neon": {"only": ["google-vertex"], "allow_fallbacks": False},
        "sol": {"only": ["azure"], "allow_fallbacks": False},
        "opus-5-5": {"only": ["amazon-bedrock"], "allow_fallbacks": False},
    },
}

REASONING_CONFIG = {"effort": "high"}
RUN_TIMEOUT_S = 3600
MAX_TURNS = 40
BASH_TIMEOUT_S = 120
FILE_TOOL_TIMEOUT_S = 30
WEB_TIMEOUT_S = 30
API_CALL_TIMEOUT_S = 1200
MAX_TOOL_OUTPUT_CHARS = 30000
RETRY_BACKOFF_S = (10, 25, 60, 120, 180)

TOOL_NAMES = ["Bash", "Read", "Write", "Edit", "Glob", "Grep", "WebSearch", "WebFetch"]

# Neutral, cross-family-safe JSON Schema tool definitions using Claude-Code-compatible parameter names
TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "Bash",
            "description": "Execute a bash shell command in the working directory and return stdout and stderr.",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "Shell command to execute."},
                    "description": {"type": "string", "description": "Brief description of what the command does."},
                },
                "required": ["command"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "Read",
            "description": "Read the contents of a text file inside the working directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string", "description": "Relative or working-directory file path to read."},
                    "offset": {"type": "integer", "description": "1-based starting line number (optional)."},
                    "limit": {"type": "integer", "description": "Maximum number of lines to read (optional)."},
                },
                "required": ["file_path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "Write",
            "description": "Create or overwrite a file inside the working directory with the given text content.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string", "description": "Relative or working-directory file path to write."},
                    "content": {"type": "string", "description": "Full text content to write."},
                },
                "required": ["file_path", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "Edit",
            "description": "Replace an exact string in an existing file inside the working directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string", "description": "Relative or working-directory file path to edit."},
                    "old_string": {"type": "string", "description": "Exact existing text to replace."},
                    "new_string": {"type": "string", "description": "Replacement text."},
                    "replace_all": {
                        "type": "boolean",
                        "description": "If true, replace all occurrences; otherwise old_string must match uniquely.",
                    },
                },
                "required": ["file_path", "old_string", "new_string"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "Glob",
            "description": "Find files matching a glob pattern inside the working directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "pattern": {"type": "string", "description": "Glob pattern such as '*.py' or '**/*.png'."},
                    "path": {"type": "string", "description": "Optional subdirectory within the working directory."},
                },
                "required": ["pattern"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "Grep",
            "description": "Search text files inside the working directory using a regular expression.",
            "parameters": {
                "type": "object",
                "properties": {
                    "pattern": {"type": "string", "description": "Regular expression pattern to search for."},
                    "path": {
                        "type": "string",
                        "description": "Optional file or subdirectory within the working directory.",
                    },
                    "glob": {"type": "string", "description": "Optional filename glob filter such as '*.py'."},
                },
                "required": ["pattern"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "WebSearch",
            "description": "Search the public web and return top results with titles, URLs, and snippets.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query string."},
                    "num_results": {
                        "type": "integer",
                        "description": "Number of results to return (1 to 10, default 5).",
                    },
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "WebFetch",
            "description": "Fetch a public HTTP or HTTPS web page and return its readable text content.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "HTTP or HTTPS URL to fetch."},
                },
                "required": ["url"],
            },
        },
    },
]


# Sandboxed Python helper executed as uid=rachel via stdin JSON for Read/Write/Edit/Glob/Grep.
# Enforces realpath confinement to WORK (matching Claude Code's `--restricted` file-tool boundary).
_RACHEL_FILE_WORKER = r"""
import fnmatch, json, os, re, sys
from pathlib import Path

req = json.loads(sys.stdin.read())
tool = req["tool"]
args = req.get("args") or {}
root = Path(req["root"]).resolve()

def resolve_confined(raw_path, allow_new=False):
    p = Path(raw_path) if raw_path else root
    if not p.is_absolute():
        p = root / p
    rp = p.parent.resolve() / p.name if allow_new and not p.exists() else p.resolve()
    # Check both parent and full resolved path against root
    check_p = p.resolve()
    if check_p != root and root not in check_p.parents:
        raise PermissionError(f"Access denied outside working directory {root} (--restricted): {raw_path}")
    return check_p

try:
    if tool == "Read":
        fp = resolve_confined(args.get("file_path", ""))
        if not fp.is_file():
            raise FileNotFoundError(f"File not found: {args.get('file_path')}")
        lines = fp.read_text(encoding="utf-8", errors="replace").splitlines()
        off = max(1, int(args.get("offset") or 1))
        lim = int(args.get("limit") or len(lines) or 1)
        chunk = lines[off - 1 : off - 1 + max(1, lim)]
        out = "\n".join(f"{off + i:6d}\t{line}" for i, line in enumerate(chunk))
        print(json.dumps({"ok": True, "output": out or "(empty file)"}))
    elif tool == "Write":
        fp = resolve_confined(args.get("file_path", ""), allow_new=True)
        fp.parent.mkdir(parents=True, exist_ok=True)
        # Re-verify parent after mkdir in case of symlinks
        if fp.parent.resolve() != root and root not in fp.parent.resolve().parents:
            raise PermissionError(f"Access denied outside working directory {root} (--restricted)")
        content = str(args.get("content") or "")
        fp.write_text(content, encoding="utf-8")
        print(json.dumps({"ok": True, "output": f"Wrote {len(content)} chars to {fp.relative_to(root)}"}))
    elif tool == "Edit":
        fp = resolve_confined(args.get("file_path", ""))
        if not fp.is_file():
            raise FileNotFoundError(f"File not found: {args.get('file_path')}")
        text = fp.read_text(encoding="utf-8")
        old = str(args.get("old_string") or "")
        new = str(args.get("new_string") or "")
        rep_all = bool(args.get("replace_all", False))
        cnt = text.count(old)
        if not old or cnt == 0:
            raise ValueError("old_string not found in file")
        if not rep_all and cnt > 1:
            raise ValueError(f"old_string matched {cnt} times; provide more context or set replace_all=true")
        updated = text.replace(old, new) if rep_all else text.replace(old, new, 1)
        fp.write_text(updated, encoding="utf-8")
        n_rep = cnt if rep_all else 1
        print(json.dumps({"ok": True, "output": f"Replaced {n_rep} occurrence(s) in {fp.relative_to(root)}"}))
    elif tool == "Glob":
        base = resolve_confined(args.get("path") or ".")
        pat = str(args.get("pattern") or "*")
        matches = []
        for p in sorted(base.glob(pat)):
            rp = p.resolve()
            if (rp == root or root in rp.parents) and p.is_file():
                matches.append(str(rp.relative_to(root)))
        print(json.dumps({"ok": True, "output": "\n".join(matches) if matches else "(no matches)"}))
    elif tool == "Grep":
        base = resolve_confined(args.get("path") or ".")
        rx = re.compile(str(args.get("pattern") or ""))
        gpat = args.get("glob")
        targets = [base] if base.is_file() else sorted(p for p in base.rglob("*") if p.is_file())
        hits = []
        for p in targets:
            rp = p.resolve()
            if rp != root and root not in rp.parents:
                continue
            if gpat and not fnmatch.fnmatch(p.name, str(gpat)):
                continue
            try:
                for idx, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                    if rx.search(line):
                        hits.append(f"{rp.relative_to(root)}:{idx}:{line}")
                        if len(hits) >= 500:
                            break
            except Exception:
                continue
            if len(hits) >= 500:
                break
        print(json.dumps({"ok": True, "output": "\n".join(hits) if hits else "(no matches)"}))
    else:
        print(json.dumps({"ok": False, "output": f"Unknown local file tool: {tool}"}))
except Exception as exc:
    print(json.dumps({"ok": False, "output": f"{type(exc).__name__}: {exc}"}))
"""


def tools_sha256() -> str:
    canonical = json.dumps(TOOL_DEFINITIONS, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def write_tool_definitions(dst: Path) -> str:
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(TOOL_DEFINITIONS, indent=2) + "\n", encoding="utf-8")
    return hashlib.sha256(dst.read_bytes()).hexdigest()


def truncate_output(text: str, limit: int = MAX_TOOL_OUTPUT_CHARS) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + f"\n\n[output truncated at {limit:,} characters; total was {len(text):,} characters]"


def read_openrouter_key(keyfile: Path = KEYFILE) -> str:
    if not keyfile.is_file():
        raise FileNotFoundError(f"OpenRouter key file not found at {keyfile}")
    k = keyfile.read_text(encoding="utf-8").strip()
    if not k:
        raise ValueError(f"OpenRouter key file {keyfile} is empty")
    return k


def read_search_config(keyfile: Path = SEARCH_KEYFILE) -> tuple[str, str]:
    """Read search API key from `skuddy/searchkey.txt`.
    Supports:
      - `tvly-...` or `tavily:<key>` -> Tavily Search API (`tavily`)
      - `serper:<key>` or 40-char hex key -> Serper Google Search API (`serper`)
    Returns `(provider_name, raw_secret_key)`."""
    if not keyfile.is_file():
        raise FileNotFoundError(
            f"Search API key file not found at {keyfile}. "
            f"Save your Tavily API key (`tvly-...`) to {keyfile}."
        )
    raw = keyfile.read_text(encoding="utf-8").strip()
    if not raw:
        raise ValueError(f"Search API key file {keyfile} is empty")
    if raw.lower().startswith("tavily:"):
        return "tavily", raw.split(":", 1)[1].strip()
    if raw.lower().startswith("serper:"):
        return "serper", raw.split(":", 1)[1].strip()
    if raw.startswith("tvly-"):
        return "tavily", raw
    return "serper", raw


class _HTMLTextExtractor(html.parser.HTMLParser):
    _SKIP_TAGS = {"script", "style", "noscript", "svg", "head"}
    _BLOCK_TAGS = {"p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "section", "article", "pre"}

    def __init__(self):
        super().__init__()
        self._skip_depth = 0
        self.parts: list[str] = []

    def handle_starttag(self, tag, attrs):
        t = tag.lower()
        if t in self._SKIP_TAGS:
            self._skip_depth += 1
        elif self._skip_depth == 0 and t in self._BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        t = tag.lower()
        if t in self._SKIP_TAGS and self._skip_depth > 0:
            self._skip_depth -= 1
        elif self._skip_depth == 0 and t in self._BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data):
        if self._skip_depth == 0 and data:
            self.parts.append(data)

    def get_text(self) -> str:
        raw = html.unescape("".join(self.parts))
        lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in raw.splitlines()]
        cleaned = "\n".join(ln for ln in lines if ln)
        return re.sub(r"\n{3,}", "\n\n", cleaned).strip()


def html_to_text(raw_html: str) -> str:
    parser = _HTMLTextExtractor()
    parser.feed(raw_html)
    parser.close()
    return parser.get_text()


def run_web_search(query: str, num_results: int, search_provider: str, search_key: str) -> tuple[str, bool]:
    q = (query or "").strip()
    if not q:
        return "Error: empty search query", True
    n = max(1, min(10, int(num_results or 5)))
    try:
        if search_provider == "tavily":
            body = json.dumps({
                "api_key": search_key,
                "query": q,
                "search_depth": "basic",
                "max_results": n,
                "include_answer": False,
            }).encode("utf-8")
            req = urllib.request.Request(
                "https://api.tavily.com/search",
                data=body,
                headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"},
            )
            with urllib.request.urlopen(req, timeout=WEB_TIMEOUT_S) as r:
                res = json.loads(r.read().decode("utf-8", errors="replace"))
            items = res.get("results") or []
            if not items:
                return f"No web results found for query: {q}", False
            lines = []
            for idx, it in enumerate(items[:n], 1):
                title = (it.get("title") or "Untitled").strip()
                url = (it.get("url") or "").strip()
                snippet = re.sub(r"\s+", " ", (it.get("content") or "")).strip()
                lines.append(f"[{idx}] {title}\nURL: {url}\nSnippet: {snippet}")
            return truncate_output("\n\n".join(lines)), False

        if search_provider == "serper":
            body = json.dumps({"q": q, "num": n}).encode("utf-8")
            req = urllib.request.Request(
                "https://google.serper.dev/search",
                data=body,
                headers={"X-API-KEY": search_key, "Content-Type": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=WEB_TIMEOUT_S) as r:
                res = json.loads(r.read().decode("utf-8", errors="replace"))
            items = res.get("organic") or []
            if not items:
                return f"No web results found for query: {q}", False
            lines = []
            for idx, it in enumerate(items[:n], 1):
                title = (it.get("title") or "Untitled").strip()
                url = (it.get("link") or "").strip()
                snippet = re.sub(r"\s+", " ", (it.get("snippet") or "")).strip()
                lines.append(f"[{idx}] {title}\nURL: {url}\nSnippet: {snippet}")
            return truncate_output("\n\n".join(lines)), False

        return f"Error: unsupported search provider {search_provider!r}", True
    except urllib.error.HTTPError as e:
        return f"WebSearch HTTP error {e.code}: {e.reason}", True
    except Exception as e:
        return f"WebSearch error: {type(e).__name__}: {e}", True


def run_web_fetch(url: str) -> tuple[str, bool]:
    u = (url or "").strip()
    parsed = urllib.parse.urlparse(u)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return f"Error: invalid HTTP/HTTPS URL: {u!r}", True
    host = (parsed.hostname or "").lower()
    if host in ("localhost", "127.0.0.1", "::1", "0.0.0.0") or host.startswith(("10.", "192.168.", "169.254.")):
        return "Error: local/private network URLs are not permitted in WebFetch.", True
    try:
        req = urllib.request.Request(
            u,
            headers={
                "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,text/plain,application/json;q=0.9,*/*;q=0.5",
            },
        )
        with urllib.request.urlopen(req, timeout=WEB_TIMEOUT_S) as r:
            ctype = (r.headers.get("Content-Type") or "").lower()
            raw_bytes = r.read(2_500_000)  # cap raw download at 2.5 MB
        if "pdf" in ctype or raw_bytes.startswith(b"%PDF"):
            return "WebFetch note: URL points to a binary PDF document; use search snippets or HTML/abstract pages.", False
        raw_text = raw_bytes.decode("utf-8", errors="replace")
        if "html" in ctype or "<html" in raw_text[:1000].lower():
            text = html_to_text(raw_text)
        else:
            text = raw_text
        return truncate_output(f"URL: {u}\n\n{text}"), False
    except urllib.error.HTTPError as e:
        return f"WebFetch HTTP error {e.code}: {e.reason} ({u})", True
    except Exception as e:
        return f"WebFetch error ({u}): {type(e).__name__}: {e}", True


def run_rachel_bash(command: str, work_dir: Path = WORK) -> tuple[str, bool]:
    cmd_str = str(command or "")
    if not cmd_str.strip():
        return "(empty command)", False
    full_cmd = [
        "sudo", "-n", "-u", RUSER,
        "/usr/bin/env", "-i", "-C", str(work_dir),
        *RACHEL_ENV,
        "/bin/bash", "-c", cmd_str,
    ]
    p = subprocess.Popen(
        full_cmd,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd="/",
        start_new_session=True,
    )
    try:
        out_b, err_b = p.communicate(timeout=BASH_TIMEOUT_S)
        rc = p.returncode
    except subprocess.TimeoutExpired:
        subprocess.run(["sudo", "-n", "-u", RUSER, "pkill", "-KILL", "-u", RUSER],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            out_b, err_b = p.communicate(timeout=5)
        except Exception:
            out_b, err_b = b"", b""
        combined = (out_b.decode("utf-8", errors="replace") + "\n" + err_b.decode("utf-8", errors="replace")).strip()
        msg = f"Command timed out after {BASH_TIMEOUT_S}s."
        if combined:
            msg += "\n" + combined
        return truncate_output(msg), True

    out_s = out_b.decode("utf-8", errors="replace")
    err_s = err_b.decode("utf-8", errors="replace")
    pieces = []
    if out_s:
        pieces.append(out_s.rstrip("\n"))
    if err_s:
        pieces.append(("[stderr]\n" if out_s else "") + err_s.rstrip("\n"))
    if rc != 0:
        pieces.append(f"[exit code: {rc}]")
    body = "\n".join(pieces) if pieces else "(no output)"
    return truncate_output(body), (rc != 0)


def run_rachel_file_tool(tool_name: str, args: dict, work_dir: Path = WORK) -> tuple[str, bool]:
    # Never stat `/home/rachel/...` from the researcher's UID (`/home/rachel` is mode 750);
    # `RACHEL_ENV` already prepends `/home/rachel/AIWork/venv/bin` to PATH inside `uid=rachel`.
    full_cmd = [
        "sudo", "-n", "-u", RUSER,
        "/usr/bin/env", "-i", "-C", str(work_dir),
        *RACHEL_ENV,
        "python3", "-c", _RACHEL_FILE_WORKER,
    ]
    payload = json.dumps({"tool": tool_name, "args": args, "root": str(work_dir)}).encode("utf-8")
    try:
        res = subprocess.run(
            full_cmd,
            input=payload,
            capture_output=True,
            timeout=FILE_TOOL_TIMEOUT_S,
            cwd="/",
        )
    except subprocess.TimeoutExpired:
        return f"{tool_name} timed out after {FILE_TOOL_TIMEOUT_S}s.", True
    if res.returncode != 0:
        err = res.stderr.decode("utf-8", errors="replace").strip()
        return truncate_output(f"{tool_name} worker error (rc={res.returncode}): {err}"), True
    try:
        parsed = json.loads(res.stdout.decode("utf-8", errors="replace"))
        return truncate_output(str(parsed.get("output") or "")), (not bool(parsed.get("ok")))
    except Exception as e:
        return truncate_output(f"{tool_name} parse error: {e}"), True


def execute_tool(
    tool_name: str,
    raw_args,
    work_dir: Path,
    search_provider: str,
    search_key: str,
) -> tuple[dict, str, bool]:
    if isinstance(raw_args, dict):
        args = raw_args
    elif isinstance(raw_args, str):
        s = raw_args.strip()
        if not s:
            args = {}
        else:
            try:
                args = json.loads(s)
                if not isinstance(args, dict):
                    return {"_raw": raw_args}, f"Error: tool arguments must be a JSON object, got {type(args).__name__}", True
            except json.JSONDecodeError as e:
                return {"_raw": raw_args}, f"Error: invalid JSON in tool arguments: {e}", True
    else:
        args = {}

    if tool_name == "Bash":
        out, is_err = run_rachel_bash(args.get("command", ""), work_dir=work_dir)
    elif tool_name in ("Read", "Write", "Edit", "Glob", "Grep"):
        out, is_err = run_rachel_file_tool(tool_name, args, work_dir=work_dir)
    elif tool_name == "WebSearch":
        out, is_err = run_web_search(
            args.get("query", ""),
            args.get("num_results", 5),
            search_provider=search_provider,
            search_key=search_key,
        )
    elif tool_name == "WebFetch":
        out, is_err = run_web_fetch(args.get("url", ""))
    else:
        out, is_err = f"Error: unknown tool {tool_name!r}", True
    return args, out, is_err


def sanitize_wire_payload(obj) -> tuple[object, list[str]]:
    """Replace `data:image/jpeg;base64,<...>` URLs with verified `data:image/jpeg;sha256:<hex>;bytes:<n>` tags
    for compact, full-fidelity `wire.jsonl` logging, returning `(sanitized_obj, list_of_decoded_sha256s)`."""
    found_hashes: list[str] = []

    def _walk(x):
        if isinstance(x, dict):
            if x.get("type") == "image_url" and isinstance(x.get("image_url"), dict):
                u = x["image_url"].get("url", "")
                if isinstance(u, str) and u.startswith("data:image/jpeg;base64,"):
                    b64 = u.split(",", 1)[1]
                    raw = base64.b64decode(b64)
                    h = hashlib.sha256(raw).hexdigest()
                    found_hashes.append(h)
                    return {
                        **x,
                        "image_url": {
                            **x["image_url"],
                            "url": f"data:image/jpeg;sha256:{h};bytes:{len(raw)}",
                        },
                    }
            return {k: _walk(v) for k, v in x.items()}
        if isinstance(x, list):
            return [_walk(v) for v in x]
        return x

    return _walk(obj), found_hashes


def extract_reasoning_text(msg: dict) -> str:
    """Extract readable reasoning/summary text from an OpenRouter assistant message while leaving
    encrypted signature blocks untouched in `reasoning_details`."""
    if isinstance(msg.get("reasoning"), str) and msg["reasoning"].strip():
        return msg["reasoning"].strip()
    parts = []
    for item in msg.get("reasoning_details") or []:
        if not isinstance(item, dict):
            continue
        t = item.get("type", "")
        if t == "reasoning.text" and item.get("text"):
            parts.append(str(item["text"]).strip())
        elif t == "reasoning.summary" and item.get("summary"):
            parts.append(str(item["summary"]).strip())
    return "\n\n".join(p for p in parts if p)


def extract_visible_text(msg: dict) -> str:
    c = msg.get("content")
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        out = []
        for part in c:
            if isinstance(part, dict) and part.get("type") == "text" and part.get("text"):
                out.append(str(part["text"]))
        return "\n".join(out)
    return ""


def build_echo_assistant_message(msg: dict, normalized_tool_calls: list[dict] | None) -> dict:
    """Construct the assistant message appended to `messages` for subsequent turns, preserving
    `reasoning` and `reasoning_details` (including Vertex `thought_signature`s) verbatim."""
    echo = {
        "role": "assistant",
        "content": msg.get("content"),
    }
    if normalized_tool_calls:
        echo["tool_calls"] = normalized_tool_calls
    for field in ("reasoning", "reasoning_details"):
        if msg.get(field) is not None:
            echo[field] = msg[field]
    return echo


def provider_matches_pin(served_provider: str | None, provider_spec: dict) -> bool:
    if not served_provider:
        return False
    sp = re.sub(r"[\s_-]+", "", served_provider.lower())
    pinned = (provider_spec.get("only") or [""])[0].lower()
    if pinned == "google-vertex":
        # OpenRouter reports Google Vertex as "Google" or "Google Vertex" (never "Google AI Studio")
        return ("google" in sp) and ("studio" not in sp)
    if pinned == "azure":
        return "azure" in sp
    if pinned == "amazon-bedrock":
        return "bedrock" in sp or "amazon" in sp
    return re.sub(r"[\s_-]+", "", pinned) in sp


def model_matches_slug(served_model: str | None, requested_slug: str) -> bool:
    if not served_model:
        return False
    sm = served_model.strip().lower()
    rq = requested_slug.strip().lower()
    return sm == rq or sm.startswith(rq + "-") or sm.startswith(rq + ":")


def call_openrouter(payload: dict, api_key: str, timeout_s: float) -> dict:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    last_err = ""
    max_attempts = len(RETRY_BACKOFF_S) + 1
    for attempt in range(max_attempts):
        req = urllib.request.Request(
            OPENROUTER_URL,
            data=body,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=max(30.0, min(API_CALL_TIMEOUT_S, timeout_s))) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="replace"))
            if "error" in data:
                err_obj = data["error"]
                code = err_obj.get("code") if isinstance(err_obj, dict) else None
                msg = err_obj.get("message", str(err_obj)) if isinstance(err_obj, dict) else str(err_obj)
                # Retry transient 429 / 5xx provider overload errors; fail immediately on 400/401/403
                if code in (429, 500, 502, 503, 504, "429", "502", "503") and attempt < len(RETRY_BACKOFF_S):
                    wait = RETRY_BACKOFF_S[attempt] * random.uniform(0.85, 1.15)
                    time.sleep(wait)
                    continue
                raise RuntimeError(f"OpenRouter API error ({code}): {str(msg)[:400]}")
            if not data.get("choices"):
                raise RuntimeError(f"OpenRouter returned empty choices: {str(data)[:400]}")
            return data
        except urllib.error.HTTPError as e:
            detail = ""
            try:
                detail = e.read().decode("utf-8", errors="replace")[:400]
            except Exception:
                pass
            last_err = f"HTTP {e.code} {e.reason}: {detail}"
            if e.code in (429, 500, 502, 503, 504) and attempt < len(RETRY_BACKOFF_S):
                wait = RETRY_BACKOFF_S[attempt] * random.uniform(0.85, 1.15)
                time.sleep(wait)
                continue
            raise RuntimeError(last_err) from e
        except (urllib.error.URLError, TimeoutError) as e:
            last_err = f"{type(e).__name__}: {e}"
            if attempt < len(RETRY_BACKOFF_S):
                wait = RETRY_BACKOFF_S[attempt] * random.uniform(0.85, 1.15)
                time.sleep(wait)
                continue
            raise RuntimeError(last_err) from e
    raise RuntimeError(last_err or "OpenRouter call failed after retries")


def run_agent_session(
    *,
    model_short: str,
    model_slug: str,
    system_prompt: str,
    user_message: str,
    out_dir: Path,
    image_path: Path | None = None,
    work_dir: Path = WORK,
    provider_mode: str = "vertex",
    timeout_s: int = RUN_TIMEOUT_S,
    max_turns: int = MAX_TURNS,
    api_key: str | None = None,
    search_config: tuple[str, str] | None = None,
) -> dict:
    """Execute one complete multi-turn agent session and write `wire.jsonl` in `out_dir`."""
    out_dir.mkdir(parents=True, exist_ok=True)
    wire_path = out_dir / "wire.jsonl"
    if api_key is None:
        api_key = read_openrouter_key()
    if search_config is None:
        search_provider, search_key = read_search_config()
    else:
        search_provider, search_key = search_config

    if provider_mode not in PROVIDER_MODES or model_short not in PROVIDER_MODES[provider_mode]:
        raise ValueError(f"Invalid provider_mode={provider_mode!r} or model_short={model_short!r}")
    provider_spec = PROVIDER_MODES[provider_mode][model_short]

    expected_img_sha = None
    if image_path is not None:
        img_bytes = Path(image_path).read_bytes()
        expected_img_sha = hashlib.sha256(img_bytes).hexdigest()
        img_b64 = base64.b64encode(img_bytes).decode("ascii")
        user_content: str | list = [
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}},
            {"type": "text", "text": user_message},
        ]
    else:
        user_content = user_message

    messages: list[dict] = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_content},
    ]

    t0 = time.time()
    started = time.strftime("%Y-%m-%d %H:%M:%S")
    total_prompt_tok = 0
    total_completion_tok = 0
    total_reasoning_tok = 0
    total_cost = 0.0
    served_models: set[str] = set()
    served_providers: set[str] = set()
    generation_ids: list[str] = []
    first_req_img_hashes: list[str] = []
    finish_reason_last = None
    error_msg = None
    hit_turn_limit = False
    timed_out = False
    turns_completed = 0

    def write_wire(record: dict) -> None:
        with open(wire_path, "a", encoding="utf-8") as wf:
            wf.write(json.dumps(record, ensure_ascii=False) + "\n")

    for turn_idx in range(1, max_turns + 1):
        elapsed = time.time() - t0
        remaining = timeout_s - elapsed
        if remaining <= 0:
            timed_out = True
            error_msg = f"Run timed out after {timeout_s}s"
            break

        payload = {
            "model": model_slug,
            "provider": provider_spec,
            "reasoning": REASONING_CONFIG,
            "tools": TOOL_DEFINITIONS,
            "usage": {"include": True},
            "messages": messages,
        }
        sanitized_payload, img_hashes = sanitize_wire_payload(payload)
        if turn_idx == 1:
            first_req_img_hashes = img_hashes
        write_wire({
            "type": "api_request",
            "turn": turn_idx,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "tools_sha256": tools_sha256(),
            "image_sha256s_in_payload": img_hashes,
            "payload": sanitized_payload,
        })

        try:
            resp = call_openrouter(payload, api_key=api_key, timeout_s=remaining)
        except Exception as exc:
            error_msg = str(exc)
            write_wire({
                "type": "api_error",
                "turn": turn_idx,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "error": error_msg,
            })
            break

        turns_completed = turn_idx
        gen_id = resp.get("id")
        if gen_id:
            generation_ids.append(str(gen_id))
        if resp.get("model"):
            served_models.add(str(resp["model"]))
        if resp.get("provider"):
            served_providers.add(str(resp["provider"]))

        usage = resp.get("usage") or {}
        p_tok = int(usage.get("prompt_tokens") or 0)
        c_tok = int(usage.get("completion_tokens") or 0)
        c_det = usage.get("completion_tokens_details") or {}
        r_tok = int(c_det.get("reasoning_tokens") or 0)
        cost = float(usage.get("cost") or 0.0)
        total_prompt_tok += p_tok
        total_completion_tok += c_tok
        total_reasoning_tok += r_tok
        total_cost += cost

        choice = resp["choices"][0]
        finish_reason_last = choice.get("finish_reason") or choice.get("native_finish_reason")
        msg = choice.get("message") or {}

        raw_tcs = msg.get("tool_calls") or []
        norm_tcs = []
        for idx, tc in enumerate(raw_tcs, 1):
            tc_copy = dict(tc)
            if not tc_copy.get("id"):
                tc_copy["id"] = f"call_t{turn_idx}_{idx}"
            norm_tcs.append(tc_copy)

        write_wire({
            "type": "api_response",
            "turn": turn_idx,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "id": gen_id,
            "served_model": resp.get("model"),
            "served_provider": resp.get("provider"),
            "finish_reason": finish_reason_last,
            "usage": usage,
            "message": {**msg, **({"tool_calls": norm_tcs} if norm_tcs else {})},
        })

        messages.append(build_echo_assistant_message(msg, norm_tcs if norm_tcs else None))

        if not norm_tcs:
            # Final assistant turn reached
            break

        if turn_idx == max_turns:
            hit_turn_limit = True
            error_msg = f"Reached max_turns limit ({max_turns}) while model was still requesting tools"
            break

        for tc in norm_tcs:
            tc_id = tc["id"]
            fn = tc.get("function") or {}
            fn_name = str(fn.get("name") or "")
            fn_raw_args = fn.get("arguments")
            parsed_args, tool_out, is_err = execute_tool(
                fn_name,
                fn_raw_args,
                work_dir=work_dir,
                search_provider=search_provider,
                search_key=search_key,
            )
            write_wire({
                "type": "tool_execution",
                "turn": turn_idx,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "tool_call_id": tc_id,
                "name": fn_name,
                "parsed_input": parsed_args,
                "is_error": is_err,
                "content": tool_out,
            })
            messages.append({
                "role": "tool",
                "tool_call_id": tc_id,
                "name": fn_name,
                "content": tool_out,
            })

    duration_ms = int(round((time.time() - t0) * 1000))
    finished = time.strftime("%Y-%m-%d %H:%M:%S")
    summary = {
        "type": "session_summary",
        "started": started,
        "finished": finished,
        "duration_ms": duration_ms,
        "num_turns": turns_completed,
        "requested_model": model_slug,
        "model_short": model_short,
        "provider_mode": provider_mode,
        "provider_pin": provider_spec,
        "search_provider": search_provider,
        "tools_sha256": tools_sha256(),
        "expected_image_sha256": expected_img_sha,
        "first_request_image_sha256s": first_req_img_hashes,
        "served_models": sorted(served_models),
        "served_providers": sorted(served_providers),
        "generation_ids": generation_ids,
        "finish_reason": finish_reason_last,
        "timed_out": timed_out,
        "hit_turn_limit": hit_turn_limit,
        "is_error": bool(error_msg or timed_out or hit_turn_limit),
        "error": error_msg,
        "usage_totals": {
            "prompt_tokens": total_prompt_tok,
            "completion_tokens": total_completion_tok,
            "reasoning_tokens": total_reasoning_tok,
            "visible_output_tokens": total_completion_tok - total_reasoning_tok,
            "cost_usd": round(total_cost, 6),
        },
    }
    write_wire(summary)
    return summary


def selftest() -> None:
    # 1. Verify 8 expected tools and clean JSON schemas
    names = [t["function"]["name"] for t in TOOL_DEFINITIONS]
    assert names == TOOL_NAMES, f"Tool names mismatch: {names}"
    assert len(tools_sha256()) == 64

    # 2. Verify wire base64 image replacement and SHA-256 verification
    fake_jpg = b"\xff\xd8\xff\xe0test-jpeg-bytes"
    fake_sha = hashlib.sha256(fake_jpg).hexdigest()
    b64 = base64.b64encode(fake_jpg).decode("ascii")
    sample_payload = {
        "messages": [
            {"role": "system", "content": "sys"},
            {
                "role": "user",
                "content": [
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
                    {"type": "text", "text": "hello"},
                ],
            },
        ]
    }
    san, hashes = sanitize_wire_payload(sample_payload)
    assert hashes == [fake_sha], f"Expected {[fake_sha]}, got {hashes}"
    assert f"sha256:{fake_sha}" in json.dumps(san)
    assert b64 not in json.dumps(san)

    # 3. Verify verbatim preservation of reasoning_details (Vertex thought_signature)
    mock_msg = {
        "role": "assistant",
        "content": "",
        "reasoning": "Let me run a calculation.",
        "reasoning_details": [
            {"type": "reasoning.text", "text": "Let me run a calculation.", "signature": "sig_abc123"},
            {"type": "reasoning.encrypted", "data": "enc_thought_sig_xyz"},
        ],
        "tool_calls": [{"id": "call_1", "type": "function", "function": {"name": "Bash", "arguments": "{\"command\":\"date\"}"}}],
    }
    echoed = build_echo_assistant_message(mock_msg, mock_msg["tool_calls"])
    assert echoed["reasoning_details"] == mock_msg["reasoning_details"], "reasoning_details altered!"
    assert echoed["reasoning"] == mock_msg["reasoning"], "reasoning altered!"
    assert extract_reasoning_text(mock_msg) == "Let me run a calculation."

    # 4. Verify HTML extraction & truncation
    txt = html_to_text("<html><head><script>bad()</script></head><body><h1>Tri-Grid</h1><p>Kirchhoff &amp; Ohm.</p></body></html>")
    assert "Tri-Grid" in txt and "Kirchhoff & Ohm." in txt and "bad()" not in txt
    trunc = truncate_output("x" * 30050, limit=30000)
    assert "truncated at 30,000 characters" in trunc

    # 5. Verify provider & model slug matchers
    v_pin = PROVIDER_MODES["vertex"]["neon"]
    assert provider_matches_pin("Google", v_pin)
    assert provider_matches_pin("Google Vertex", v_pin)
    assert not provider_matches_pin("Google AI Studio", v_pin)
    assert not provider_matches_pin("Azure", v_pin)
    assert model_matches_slug("anthropic/claude-opus-5.5", "anthropic/claude-opus-5.5")
    assert model_matches_slug("anthropic/claude-opus-5.5-20261101", "anthropic/claude-opus-5.5")
    assert not model_matches_slug("anthropic/claude-fable-5.2", "anthropic/claude-opus-5.5")

    print(f"AGENT_LOOP SELFTEST PASSED (tools_sha256={tools_sha256()[:16]}...)")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true", help="Run offline unit tests (no API calls).")
    args = ap.parse_args()
    if args.selftest:
        selftest()
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
