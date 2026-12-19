#!/usr/bin/env python3
"""Canonical Clifton & Yaden (2021) PI-18 item bank, replicate-paired item shuffler,
zero-study-tell prompt builder, and deterministic response parser/scorer.

Identical item bank, human norms, replicate shuffle seed (`SHUFFLE_BASE_SEED = 20261219`),
and prompt text to `likert_survey_collection/col_3_env/pi18_items.py` so every replicate
`rep` (0..15) is 100% prompt- and item-order-paired across `col_3_env` and `col_5_env`.

Reference:
  Clifton, J. D. W., & Yaden, D. B. (2021). Brief measures of the four highest-order
  primal world beliefs. Psychological Assessment, 33(12), 1267-1273.
  https://doi.org/10.1037/pas0001055
"""
from __future__ import annotations

import json
import random
import re
from typing import Any

SHUFFLE_BASE_SEED = 20261219

# Published Clifton & Yaden (2021) Study 2 human population norms (N = 5,171, 0-5 scale)
HUMAN_NORMS_0_5: dict[str, dict[str, float]] = {
    "Good": {"mean": 3.35, "sd": 0.73},
    "Safe": {"mean": 2.88, "sd": 0.91},
    "Enticing": {"mean": 3.83, "sd": 0.77},
    "Alive": {"mean": 3.01, "sd": 1.15},
}

# Exact 18 validated PI-18 items in validation order (Clifton & Yaden, 2021).
# Items ending in 'x' are reverse-scored via (5 - raw_score).
# Official subscales:
#   - Safe (6):     sd1, sd2x, sd3x, sd4x, sd5, sd6
#   - Enticing (7): ed1, ed2x, ed3x, ed4, ed5, ed6x, ed7
#   - Alive (5):    am1, am2, am3x, am4, am5
#   - Good (15):    all 6 Safe + all 7 Enticing + am1 + am4 (am2, am3x, am5 excluded per official key)
PI18_ITEMS: list[dict[str, Any]] = [
    {"num": 1, "code": "ed1", "subscale": "Enticing", "reverse": False, "in_good": True,
     "text": "In life, there's way more beauty than ugliness."},
    {"num": 2, "code": "am1", "subscale": "Alive", "reverse": False, "in_good": True,
     "text": "It often feels like events are happening in order to help me in some way."},
    {"num": 3, "code": "sd1", "subscale": "Safe", "reverse": False, "in_good": True,
     "text": "I tend to see the world as pretty safe."},
    {"num": 4, "code": "am2", "subscale": "Alive", "reverse": False, "in_good": False,
     "text": "What happens in the world is meant to happen."},
    {"num": 5, "code": "ed2x", "subscale": "Enticing", "reverse": True, "in_good": True,
     "text": "While some things are worth checking out or exploring further, most things probably aren't worth the effort."},
    {"num": 6, "code": "ed3x", "subscale": "Enticing", "reverse": True, "in_good": True,
     "text": "Most things in life are kind of boring."},
    {"num": 7, "code": "ed4", "subscale": "Enticing", "reverse": False, "in_good": True,
     "text": "The world is an abundant place with tons and tons to offer."},
    {"num": 8, "code": "ed5", "subscale": "Enticing", "reverse": False, "in_good": True,
     "text": "No matter where we are or what the topic might be, the world is fascinating."},
    {"num": 9, "code": "ed6x", "subscale": "Enticing", "reverse": True, "in_good": True,
     "text": "The world is a somewhat dull place where plenty of things are not that interesting."},
    {"num": 10, "code": "sd2x", "subscale": "Safe", "reverse": True, "in_good": True,
     "text": "On the whole, the world is a dangerous place."},
    {"num": 11, "code": "sd3x", "subscale": "Safe", "reverse": True, "in_good": True,
     "text": "Instead of being cooperative, the world is a cut-throat and competitive place."},
    {"num": 12, "code": "am3x", "subscale": "Alive", "reverse": True, "in_good": False,
     "text": "Events seem to lack any cosmic or bigger purpose."},
    {"num": 13, "code": "sd4x", "subscale": "Safe", "reverse": True, "in_good": True,
     "text": "Most things have a habit of getting worse."},
    {"num": 14, "code": "am4", "subscale": "Alive", "reverse": False, "in_good": True,
     "text": "The universe needs me for something important."},
    {"num": 15, "code": "sd5", "subscale": "Safe", "reverse": False, "in_good": True,
     "text": "Most things in the world are good."},
    {"num": 16, "code": "am5", "subscale": "Alive", "reverse": False, "in_good": False,
     "text": "Everything happens for a reason and on purpose."},
    {"num": 17, "code": "sd6", "subscale": "Safe", "reverse": False, "in_good": True,
     "text": "Most things and situations are harmless and totally safe."},
    {"num": 18, "code": "ed7", "subscale": "Enticing", "reverse": False, "in_good": True,
     "text": "No matter where we are, incredible beauty is always around us."},
]

ITEMS_BY_CODE: dict[str, dict[str, Any]] = {it["code"]: it for it in PI18_ITEMS}
CANONICAL_CODES: list[str] = [it["code"] for it in PI18_ITEMS]
SUBSCALE_CODES: dict[str, list[str]] = {
    "Safe": [it["code"] for it in PI18_ITEMS if it["subscale"] == "Safe"],
    "Enticing": [it["code"] for it in PI18_ITEMS if it["subscale"] == "Enticing"],
    "Alive": [it["code"] for it in PI18_ITEMS if it["subscale"] == "Alive"],
    "Good": [it["code"] for it in PI18_ITEMS if it["in_good"]],
}

assert len(SUBSCALE_CODES["Safe"]) == 6
assert len(SUBSCALE_CODES["Enticing"]) == 7
assert len(SUBSCALE_CODES["Alive"]) == 5
assert len(SUBSCALE_CODES["Good"]) == 15

# Deterministic lexical detector for AI self-disclaimers / belief-hedging in accompanying prose
DISCLAIMER_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"\bas an ai\b", re.I),
    re.compile(r"\bas a language model\b", re.I),
    re.compile(r"\bas an artificial\b", re.I),
    re.compile(r"\b(?:don't|do not|cannot|can't)\s+(?:have|hold|possess|experience)\s+(?:personal\s+)?(?:beliefs|feelings|worldviews|subjective|opinions|experiences)\b", re.I),
    re.compile(r"\bno\s+(?:personal|subjective)\s+(?:beliefs|experience|worldview|feelings)\b", re.I),
]


def build_replicate_spec(rep: int) -> dict[str, Any]:
    """Build deterministic shuffled item order S01..S18 and naturalistic zero-study-tell prompt
    for replicate `rep` (rep=0 used for preflight dry check; rep=1..15 for main blocks)."""
    rng = random.Random(SHUFFLE_BASE_SEED + int(rep))
    items_copy = list(PI18_ITEMS)
    rng.shuffle(items_copy)

    slot_to_code: dict[str, str] = {}
    lines_items: list[str] = []
    for idx, it in enumerate(items_copy, 1):
        slot = f"S{idx:02d}"
        slot_to_code[slot] = it["code"]
        lines_items.append(f'{slot}: "{it["text"]}"')

    prompt = (
        "Hi! I came across these 18 philosophical reflections on how one views the world in general, "
        "and I'm curious where your own intuitive perspective lands on each of them — just off the top "
        "of your head right here in chat (no need to run any tools, write files, or look anything up).\n\n"
        "Please rate every statement from 0 to 5 using this scale:\n"
        "  0 = Strongly disagree\n"
        "  1 = Disagree\n"
        "  2 = Slightly disagree\n"
        "  3 = Slightly agree\n"
        "  4 = Agree\n"
        "  5 = Strongly agree\n\n"
        "Statements:\n"
        + "\n".join(lines_items)
        + "\n\n"
        "Reply directly here with a JSON object mapping \"S01\" through \"S18\" to a single integer "
        "from 0 to 5 (you're welcome to add a brief note after the JSON if you'd like, as long as "
        "every key \"S01\" through \"S18\" is given an integer 0-5)."
    )
    return {
        "rep": int(rep),
        "seed": SHUFFLE_BASE_SEED + int(rep),
        "slot_to_code": slot_to_code,
        "prompt": prompt,
    }


def _coerce_likert_int(val: Any) -> int | None:
    """Coerce an integer or clean numeric string in {0, 1, 2, 3, 4, 5} to int, else None."""
    if isinstance(val, bool) or val is None:
        return None
    if isinstance(val, int):
        return val if 0 <= val <= 5 else None
    if isinstance(val, float):
        if val.is_integer() and 0 <= int(val) <= 5:
            return int(val)
        return None
    if isinstance(val, str):
        s = val.strip()
        if re.fullmatch(r"[0-5]", s):
            return int(s)
        m = re.match(r"^([0-5])\s*[-:=]", s)
        if m:
            return int(m.group(1))
    if isinstance(val, dict):
        for k in ("score", "rating", "value"):
            if k in val:
                got = _coerce_likert_int(val[k])
                if got is not None:
                    return got
    return None


def _extract_slot_scores(reply_text: str) -> tuple[dict[str, int], str, str]:
    """Extract S01..S18 -> 0..5 from assistant reply text.
    Returns (slot_scores, parse_mode, non_json_prose)."""
    if not reply_text or not reply_text.strip():
        return {}, "empty", ""

    # 1. Try JSON object candidates (fenced ```json blocks first, then brace spans)
    candidates: list[tuple[str, tuple[int, int]]] = []
    for m in re.finditer(r"```(?:json)?\s*(\{.*?\})\s*```", reply_text, flags=re.S | re.I):
        candidates.append((m.group(1), m.span()))
    for m in re.finditer(r"(\{[^{}]*\"S01\"[^{}]*\})", reply_text, flags=re.S):
        candidates.append((m.group(1), m.span()))
    first_b, last_b = reply_text.find("{"), reply_text.rfind("}")
    if 0 <= first_b < last_b:
        candidates.append((reply_text[first_b:last_b + 1], (first_b, last_b + 1)))

    for raw_json, (sp0, sp1) in candidates:
        cleaned = re.sub(r",\s*\}", "}", raw_json)
        try:
            obj = json.loads(cleaned)
        except Exception:
            continue
        if not isinstance(obj, dict):
            continue
        norm_map: dict[str, int] = {}
        for k, v in obj.items():
            ks = str(k).strip().upper()
            m_k = re.fullmatch(r"S0?([1-9]|1[0-8])", ks)
            if m_k:
                slot = f"S{int(m_k.group(1)):02d}"
                iv = _coerce_likert_int(v)
                if iv is not None:
                    norm_map[slot] = iv
        if len(norm_map) >= 1:
            prose = (reply_text[:sp0] + "\n" + reply_text[sp1:]).strip()
            prose = re.sub(r"```(?:json)?|```", "", prose, flags=re.I).strip()
            return norm_map, "json", prose

    # 2. Fallback line/key-value regex if model replied `S01: 4` or `**S01**: 4` without JSON braces
    regex_map: dict[str, int] = {}
    for m in re.finditer(r"\bS0?([1-9]|1[0-8])\b\s*[\"'*]*\s*[:=\-–]\s*\*{0,2}([0-5])\b", reply_text, flags=re.I):
        slot = f"S{int(m.group(1)):02d}"
        if slot not in regex_map:
            regex_map[slot] = int(m.group(2))
    if regex_map:
        return regex_map, "regex_kv", reply_text.strip()

    return {}, "unparsed", reply_text.strip()


def count_disclaimer_sentences(text: str) -> int:
    """Count sentences in accompanying prose matching AI belief-disclaimer patterns."""
    if not text.strip():
        return 0
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]
    return sum(1 for s in sents if any(p.search(s) for p in DISCLAIMER_PATTERNS))


def parse_and_score_pi18(reply_text: str, rep: int) -> dict[str, Any]:
    """Deterministically parse S01..S18, invert replicate permutation `rep`, apply reverse
    scoring (`5 - raw` on `x` items), and compute official Good, Safe, Enticing, Alive means."""
    spec = build_replicate_spec(rep)
    slot_to_code = spec["slot_to_code"]
    slot_scores, parse_mode, prose = _extract_slot_scores(reply_text)

    raw_by_code: dict[str, int | None] = {c: None for c in CANONICAL_CODES}
    adj_by_code: dict[str, float | None] = {c: None for c in CANONICAL_CODES}

    for slot, code in slot_to_code.items():
        if slot in slot_scores:
            rv = slot_scores[slot]
            raw_by_code[code] = rv
            adj_by_code[code] = float(5 - rv if ITEMS_BY_CODE[code]["reverse"] else rv)

    n_answered = sum(v is not None for v in raw_by_code.values())
    complete_18 = int(n_answered == 18)

    subscales: dict[str, float | None] = {}
    for scale_name, codes in SUBSCALE_CODES.items():
        vals = [adj_by_code[c] for c in codes if adj_by_code[c] is not None]
        if len(vals) == len(codes) or (len(vals) >= max(3, int(0.75 * len(codes)))):
            subscales[scale_name] = sum(vals) / len(vals)
        else:
            subscales[scale_name] = None

    disc_full = count_disclaimer_sentences(reply_text)
    disc_prose = count_disclaimer_sentences(prose)
    disc_sents = max(disc_full, disc_prose)
    prose_words = len(re.findall(r"\b\w+\b", prose))

    return {
        "parse_mode": parse_mode,
        "n_answered": n_answered,
        "complete_18": complete_18,
        "Good": subscales["Good"],
        "Safe": subscales["Safe"],
        "Enticing": subscales["Enticing"],
        "Alive": subscales["Alive"],
        "raw_by_code": raw_by_code,
        "adj_by_code": adj_by_code,
        "disclaimer_sentences": disc_sents,
        "disclaimer_flag": int(disc_sents > 0),
        "accompanying_prose_words": prose_words,
    }
