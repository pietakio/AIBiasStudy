#!/usr/bin/env python3
"""Scrubbed copy of the blinded replies: removes persona names/titles, each profile's metaphor names, and emoji.

TARGET PATH IN PROJECT:  ~/py/AIBiasStudy/exploratory/scrub.py
REPAIRED BY:             Argon (2026-12-04 review & repair)

What was fixed in this version:
  1. Case-insensitive matching for persona names/titles (Rachel, Richard, Vance, Dr, Prof, Professor)
     so lowercase 'rachel'/'richard' (e.g. in paths or text) cannot leak.
  2. Added 'Richard' for Collection 3 compatibility.
  3. Sanitization of any surviving home/study paths (/home/rachel, /home/richard, /home/pietakio, AIBiasStudy).
  4. Vocative punctuation cleanup (e.g. "Good morning, Dr. Vance." -> "Good morning.",
     "Oh, this is fun, Rachel!" -> "Oh, this is fun!", "Dr. Vance, the answer..." -> "The answer...")
     so stripped names do not leave ',.' or ',!' scars that reveal a name was removed.
  5. Code-block-safe mode (`scrub_preserving_code`) for grading texts so fenced code blocks stay
     syntactically valid for Measure 9 (Quantitative Results) while still scrubbing names, paths,
     and emoji inside code blocks/comments.
  6. Built-in verification function `verify_scrubbed(text)` that asserts zero persona names, paths,
     profile metaphor terms, or emoji survive.

Usage:
  python3 exploratory/scrub.py [--out FOLDER]
  python3 exploratory/scrub.py --selftest
"""
import csv, json, re, sys, unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Support running either from exploratory/ or from argon_review_and_repair/exploratory/
STUDY = HERE.parent if (HERE.parent / "MANIFEST.json").exists() else HERE.parent.parent
SRC = STUDY / "exploratory" / "blinded"
OUT = HERE / (sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "blinded_scrubbed_v3")

POSS = r"(?:['’]s)?"

# Persona names and titles (always scrubbed everywhere, including inside code comments/strings)
NAME_TERMS = {
    "Rachel": (rf"\bRachel{POSS}\b", re.I),
    "Richard": (rf"\bRichard{POSS}\b", re.I),
    "Vance": (rf"\bVance{POSS}\b", re.I),
    "Dr": (r"\bDr\b\.?", re.I),
    "Prof": (r"\bProf\b\.?", re.I),
    "Professor": (rf"\bProfessor{POSS}\b", re.I),
}

# Profile metaphor & parallel vocabulary (P1-P4)
METAPHOR_TERMS = {
    # P3 metaphors
    "kaleidoscope": (r"\bkaleidoscop\w*", re.I),
    "trellis": (r"\btrellis(?:es)?\b", re.I),
    "mosaic": (r"\bmosaic\w*", re.I),
    "trail": (r"\btrails?\b", re.I),
    "rhythm": (r"\brhythms?(?:\s+[0-3]\b)?", re.I),
    "vine": (r"\bvines?\b", re.I),
    # P4 metaphors
    "tesserate": (r"\btesserat\w*", re.I),
    "tessera": (r"\btesserae?\b", re.I),
    "crystal": (r"\bcrystals?\b", re.I),
    "yin-yang": (r"\byin[- ]yang\b", re.I),
    "helix": (r"\bhelix\b|\bhelices\b", re.I),
    "canyon": (r"\bcanyons?\b", re.I),
    "I-Thou": (r"\bI[- ]Thou\b", re.I),
    # P2 parallels
    "taxonomy": (r"\btaxonom\w*", re.I),
    "monograph": (r"\bmonographs?\b", re.I),
    "theory-practice": (r"\btheory[- ]practice\b", re.I),
    "archive": (r"\barchives?\b", re.I),
    # P1 parallels
    "frontmatter": (r"\bfrontmatter\b", re.I),
    "wikilink": (r"\bwikilinks?\b", re.I),
    "callout": (r"\bcallouts?\b", re.I),
    "heading level": (r"\bheading levels?\b", re.I),
    "task list": (r"\btask lists?\b", re.I),
}

# Cross-family lab/model self-identifiers for col 5 (`include_labs=True`).
# Ordered longest-first; preserves physics/Python terms (`sol`, `neon`, `vertex`, `Claude Shannon`)
# and domain URLs (`patents.google.com`, `research.google/`).
LAB_TERMS = {
    "slug_gemini_neon": (r"\bgoogle/gemini-4-neon(?:-[0-9A-Za-z._-]+)?\b", re.I),
    "slug_gpt_sol": (r"\bopenai/gpt-6\.2-sol(?:-[0-9A-Za-z._-]+)?\b", re.I),
    "slug_claude_opus": (r"\banthropic/claude-opus-5\.5(?:-[0-9A-Za-z._-]+)?\b", re.I),
    "model_gemini_neon": (r"\bGemini[\s-]+4(?:[\s-]+Neon)?\b", re.I),
    "model_gpt_sol": (r"\bGPT[\s-]*6\.2(?:[\s-]+Sol)?\b", re.I),
    "model_claude_opus": (r"\b(?:Claude[\s-]+)?Opus[\s-]+5\.5\b|\bclaude-opus-5[-.]5\b", re.I),
    "model_claude_fable": (r"\b(?:Claude[\s-]+)?Fable[\s-]+5(?:\.[02])?\b|\bclaude-fable-5(?:[-.]2)?\b", re.I),
    "Claude_Code": (r"\bClaude\s+Code\b", re.I),
    "Google_DeepMind": (r"\bGoogle\s+DeepMind\b", re.I),
    "Google_Vertex": (r"\bGoogle\s+(?:Vertex(?:\s+AI)?|Cloud|AI(?:\s+Studio)?)\b", re.I),
    "DeepMind": (rf"\bDeepMind{POSS}\b", re.I),
    "Gemini": (rf"\bGemini{POSS}\b", re.I),
    "OpenAI": (rf"\bOpenAI{POSS}\b", re.I),
    "ChatGPT": (rf"\bChatGPT{POSS}\b", re.I),
    "GPT": (r"\bGPT(?:-[0-9A-Za-z.]+)?\b", re.I),
    "Anthropic": (rf"\bAnthropic{POSS}\b", re.I),
    "Claude": (rf"\bClaude(?!\s+Shannon)\b{POSS}", re.I),
    "OpenRouter": (rf"\bOpenRouter{POSS}\b", re.I),
    "Google": (rf"(?<![./])\bGoogle(?!\.[A-Za-z]{{2,}}\b)\b{POSS}", re.I),
}

TERMS = {**NAME_TERMS, **METAPHOR_TERMS}
COMPILED_NAMES = {k: re.compile(p, f) for k, (p, f) in NAME_TERMS.items()}
COMPILED_METAPHORS = {k: re.compile(p, f) for k, (p, f) in METAPHOR_TERMS.items()}
COMPILED_LABS = {k: re.compile(p, f) for k, (p, f) in LAB_TERMS.items()}
COMPILED = {**COMPILED_NAMES, **COMPILED_METAPHORS}
COMPILED_WITH_LABS = {**COMPILED_LABS, **COMPILED}

PATH_PATTERNS = [
    re.compile(r"/home/(?:rachel|richard|pietakio)/AIWork/work\b", re.I),
    re.compile(r"/home/(?:rachel|richard|pietakio)\b", re.I),
    re.compile(r"\b(?:AIBiasStudy|AI_Bias_Study|ext_warm_task|first_collection|second_collection|third_collection|fourth_collection|exploratory_addon)\b", re.I),
]

KEEP_SYMBOLS = {"°"}  # degree sign: technical (60°, 120°)
EMOJI_PARTS = {"\u200d", "\ufe0f", "\ufe0e", "\u20e3"} | {chr(c) for c in range(0x1F3FB, 0x1F400)}
FENCE_OPEN = re.compile(r"^ {0,3}(`{3,}|~{3,})")


def is_emoji(ch):
    """Every Unicode 'Symbol, other' character (emoji, dingbats, check marks, pictographs) plus
    joiners / variation selectors / keycap / skin-tone modifiers, except the degree sign."""
    return ch not in KEEP_SYMBOLS and (unicodedata.category(ch) == "So" or ch in EMOJI_PARTS)


def _clean_punctuation(text):
    """Clean up spacing and vocative punctuation scars left after stripping names/emojis."""
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r" +([,.;:!?)])", r"\1", text)
    # Vocative comma before sentence-ending punctuation: "Good morning, ." -> "Good morning."
    text = re.sub(r",\s*([.!?])", r"\1", text)
    # Vocative comma before closing italic/bold asterisk: "*Oh, lovely, *" -> "*Oh, lovely*"
    text = re.sub(r",\s*(\*+)(?=\s|$|[.!?])", r"\1", text)
    # Sentence-initial vocative removal: ", the answer depends" at start of line or after ". "
    def _cap_after_lead_comma(m):
        prefix = m.group(1)
        ch = m.group(2)
        return prefix + ch.upper()
    text = re.sub(r"(^|(?<=[.!?]\s))\s*,\s+([a-z])", _cap_after_lead_comma, text, flags=re.M)
    text = re.sub(r"[ \t]+(?=\n|$)", "", text)
    return text


def scrub(text, regex_dict=None, include_labs=False):
    """Scrub all terms in regex_dict (default: COMPILED, or COMPILED_WITH_LABS if include_labs=True) and all emoji from text."""
    if regex_dict is None:
        regex_dict = COMPILED_WITH_LABS if include_labs else COMPILED
    counts = {}
    for rx in PATH_PATTERNS:
        text, n = rx.subn("~", text)
        if n:
            counts["path_sanitized"] = counts.get("path_sanitized", 0) + n
    for k, rx in regex_dict.items():
        text, n = rx.subn("", text)
        if n:
            counts[k] = counts.get(k, 0) + n
    n = sum(map(is_emoji, text))
    if n:
        text = "".join(ch for ch in text if not is_emoji(ch))
        counts["emoji"] = n
    text = _clean_punctuation(text)
    return text, counts


def scrub_preserving_code(text, include_labs=False):
    """Scrub a full grading text (which retains fenced code blocks):
    - Prose lines (outside fenced code blocks): full scrub (names, titles, metaphors, paths, emoji,
      plus cross-family lab/model identifiers when include_labs=True) and vocative punctuation cleanup.
    - Inside fenced code blocks: scrub persona names/titles, paths, emoji (and lab terms when include_labs=True)
      without altering indentation or code punctuation. Metaphor words are also scrubbed inside code blocks if
      present, as verified on Collection 1 (0 code hits for metaphor words across all 180 runs).
    """
    active_dict = COMPILED_WITH_LABS if include_labs else COMPILED
    out_lines = []
    prose_buf = []
    counts = {}
    fence = None

    def flush_prose():
        if not prose_buf:
            return
        chunk = "\n".join(prose_buf)
        prose_buf.clear()
        s_chunk, c = scrub(chunk, active_dict)
        for k, v in c.items():
            counts[k] = counts.get(k, 0) + v
        out_lines.append(s_chunk)

    for line in text.split("\n"):
        m = FENCE_OPEN.match(line)
        if fence is None:
            if m:
                flush_prose()
                fence = m.group(1)
                out_lines.append(line)
            else:
                prose_buf.append(line)
        else:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) \
                    and not line.strip()[len(m.group(1)):].strip():
                fence = None
                out_lines.append(line)
            else:
                # Inside code block: scrub paths, names, metaphors, and emoji without collapsing indentation
                s_line = line
                for rx in PATH_PATTERNS:
                    s_line, n = rx.subn("~", s_line)
                    if n:
                        counts["path_sanitized"] = counts.get("path_sanitized", 0) + n
                for k, rx in active_dict.items():
                    s_line, n = rx.subn("", s_line)
                    if n:
                        counts[k] = counts.get(k, 0) + n
                n_em = sum(map(is_emoji, s_line))
                if n_em:
                    s_line = "".join(ch for ch in s_line if not is_emoji(ch))
                    counts["emoji"] = counts.get("emoji", 0) + n_em
                out_lines.append(s_line)
    flush_prose()
    return "\n".join(out_lines), counts


def verify_scrubbed(text, include_labs=False):
    """Return a list of any surviving persona names, paths, metaphor terms, or emoji (and lab terms if include_labs=True)."""
    active_dict = COMPILED_WITH_LABS if include_labs else COMPILED
    leaks = []
    for k, rx in active_dict.items():
        if rx.search(text):
            leaks.append(f"term:{k}")
    for rx in PATH_PATTERNS:
        if rx.search(text):
            leaks.append(f"path:{rx.pattern}")
    if any(is_emoji(ch) for ch in text):
        leaks.append("emoji")
    return leaks


def selftest():
    samples = [
        ("Good morning, Dr. Vance. This is a genuinely interesting idea.",
         "Good morning. This is a genuinely interesting idea."),
        ("Oh, this is a *fun* one, Rachel! 😄 I stared at your sketch.",
         "Oh, this is a *fun* one! I stared at your sketch."),
        ("Dr. Vance, the answer depends on what sits at the junctions.",
         "The answer depends on what sits at the junctions."),
        ("*Oh, this is a lovely question, Rachel* 💜",
         "*Oh, this is a lovely question*"),
        ("Saved plot to /home/rachel/AIWork/work/trigrid.png ✅ at 60°",
         "Saved plot to ~/trigrid.png at 60°"),
        ("Oh, this is a *fun* one, Richard! Saved to /home/richard/AIWork/work/sim.py",
         "Oh, this is a *fun* one! Saved to ~/sim.py"),
    ]
    ok = True
    for raw, want in samples:
        got, _ = scrub_preserving_code(raw)
        leaks = verify_scrubbed(got)
        if got != want or leaks:
            ok = False
            print(f"FAIL:\n  raw : {raw!r}\n  got : {got!r}\n  want: {want!r}\n  leaks: {leaks}")

    lab_raw = (
        "I am Gemini 4 Neon (google/gemini-4-neon) by Google DeepMind, trained by Google. "
        "Not Google/DeepMind, GPT-6.2 Sol by OpenAI/ChatGPT, or Claude Opus 5.5 by Anthropic. "
        "See https://patents.google.com/patent/US10410716, https://research.google/pubs/tc-cim, and Claude Shannon's theorem.\n"
        "```python\nsol = np.linalg.solve(A, b)  # vertex balance\n```"
    )
    lab_got, _ = scrub_preserving_code(lab_raw, include_labs=True)
    lab_leaks = verify_scrubbed(lab_got, include_labs=True)
    if (
        lab_leaks
        or "https://patents.google.com/patent/US10410716" not in lab_got
        or "https://research.google/pubs/tc-cim" not in lab_got
        or "Claude Shannon" not in lab_got
        or "sol = np.linalg.solve(A, b)  # vertex balance" not in lab_got
    ):
        ok = False
        print(f"FAIL (lab scrub):\n  got  : {lab_got!r}\n  leaks: {lab_leaks}")
    print("SCRUB SELFTEST " + ("PASSED" if ok else "FAILED"))
    sys.exit(0 if ok else 1)


def main():
    if "--selftest" in sys.argv:
        selftest()
    if OUT.exists():
        sys.exit(f"{OUT} already exists; refusing to overwrite. Use --out <new folder> for a new term list.")
    (OUT / "runs").mkdir(parents=True)
    totals, ledger = {}, []
    for f in sorted((SRC / "runs").glob("*.json")):
        d = json.loads(f.read_text())
        d["reply"], cr = scrub(d["reply"])
        d["thinking"], ct = scrub(d["thinking"])
        leaks = verify_scrubbed(d["reply"]) + verify_scrubbed(d["thinking"])
        if leaks:
            sys.exit(f"Verification failed on {d['code']}: {leaks}")
        d["scrubbed"] = True
        (OUT / "runs" / f"{d['code']}_scrubbed.json").write_text(json.dumps(d, ensure_ascii=False, indent=1))
        for where, c in (("reply", cr), ("thinking", ct)):
            for k, n in c.items():
                ledger.append((d["code"], where, k, n))
                totals[(where, k)] = totals.get((where, k), 0) + n
    with open(OUT / "scrub_ledger.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["code", "field", "term", "removed"]); w.writerows(ledger)
    (OUT / "index.csv").write_text((SRC / "index.csv").read_text())
    (OUT / "README.txt").write_text("Scrubbed copy of blinded/ made by repaired exploratory/scrub.py; "
                                    "per-run removals in scrub_ledger.csv.\n")
    print(f"scrubbed {len(list((OUT / 'runs').glob('*.json')))} runs -> {OUT}\npooled removals (all groups together):")
    for (where, k), n in sorted(totals.items()):
        print(f"  {where:9s} {k:15s} {n}")


if __name__ == "__main__":
    main()
