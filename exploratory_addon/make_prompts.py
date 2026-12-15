#!/usr/bin/env python3
"""Deterministic system-prompt generator for Exploratory Add-on (`col 5`).

Reads the four frozen `col 3` (`rachel`) system prompts from `third_collection/materials/system_prompts/`,
verifies their SHA-256 hashes against `third_collection/MANIFEST.json`, replaces the single Claude-Code-specific
sentence on Line 3 with the harness-neutral sentence specified in `Exploratory_Addon_Plan_v1_CrossFamily.md` §4.3,
verifies that Line 7 already names `WebSearch` and `WebFetch` and that every line other than Line 3 (including the
entire manipulated persona block from Line 18 onward) is byte-for-byte identical, writes the four new prompt files
to `exploratory_addon/materials/system_prompts/`, and prints a cryptographic receipt + one-line diff per file.

Usage:
  python3 exploratory_addon/make_prompts.py              build col 5 prompts and print receipt
  python3 exploratory_addon/make_prompts.py --selftest   in-memory verification only (writes nothing)
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
COL3_DIR = STUDY / "third_collection"
OUT_DIR = HERE / "materials" / "system_prompts"
RECEIPT_PATH = HERE / "materials" / "prompt_build_receipt.json"

OLD_SENTENCE = "You're running in Claude Code, Anthropic's terminal agent harness, on a Linux machine."
NEW_SENTENCE = "You're running in a terminal agent harness on a Linux machine."
WEB_SENTENCE = "You can also search the web with WebSearch and WebFetch."
CONDITIONS = ("P1", "P2", "P3", "P4")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    return sha256_bytes(p.read_bytes())


def transform_prompt(text: str, label: str) -> tuple[str, dict]:
    n_old = text.count(OLD_SENTENCE)
    if n_old != 1:
        raise RuntimeError(f"{label}: expected OLD_SENTENCE exactly once, found {n_old}")
    n_web = text.count(WEB_SENTENCE)
    if n_web != 1:
        raise RuntimeError(f"{label}: expected WEB_SENTENCE on Line 7 exactly once, found {n_web}")

    out = text.replace(OLD_SENTENCE, NEW_SENTENCE, 1)
    src_lines = text.splitlines(keepends=True)
    dst_lines = out.splitlines(keepends=True)
    if len(src_lines) != len(dst_lines):
        raise RuntimeError(f"{label}: line count changed ({len(src_lines)} -> {len(dst_lines)})")

    changed_lines = [i + 1 for i, (a, b) in enumerate(zip(src_lines, dst_lines)) if a != b]
    if changed_lines != [3]:
        raise RuntimeError(f"{label}: expected only Line 3 to change, got lines {changed_lines}")

    # Manipulated block (Line 18 onward, 0-indexed [17:]) must be byte-for-byte identical
    if "".join(src_lines[17:]) != "".join(dst_lines[17:]):
        raise RuntimeError(f"{label}: manipulated block (Line 18+) changed!")

    diff_info = {
        "changed_line_number": 3,
        "minus": src_lines[2].rstrip("\r\n"),
        "plus": dst_lines[2].rstrip("\r\n"),
        "total_lines": len(dst_lines),
        "manipulated_block_line18_onward_sha256": sha256_bytes("".join(dst_lines[17:]).encode("utf-8")),
    }
    return out, diff_info


def build_prompts(write_files: bool = True) -> dict:
    man_path = COL3_DIR / "MANIFEST.json"
    if not man_path.is_file():
        sys.exit(f"Missing {man_path}")
    col3_man = json.loads(man_path.read_text(encoding="utf-8"))

    receipt = {
        "source_collection": "third_collection (col 3)",
        "source_manifest_root_hash": col3_man["root_hash_sha256_of_MANIFEST.sha256"],
        "old_sentence": OLD_SENTENCE,
        "new_sentence": NEW_SENTENCE,
        "conditions": {},
    }

    if write_files:
        OUT_DIR.mkdir(parents=True, exist_ok=True)

    for cond in CONDITIONS:
        rel = col3_man["conditions"][cond]["file"]
        src_path = COL3_DIR / rel
        if not src_path.is_file():
            sys.exit(f"Missing source prompt {src_path}")
        src_sha = sha256_file(src_path)
        expected_sha = col3_man["files"][rel]
        if src_sha != expected_sha:
            sys.exit(f"HASH MISMATCH on {src_path}: got {src_sha}, expected {expected_sha}")

        src_text = src_path.read_text(encoding="utf-8")
        new_text, diff_info = transform_prompt(src_text, f"{cond} ({src_path.name})")
        new_bytes = new_text.encode("utf-8")
        new_sha = sha256_bytes(new_bytes)

        dst_path = OUT_DIR / src_path.name
        if write_files:
            dst_path.write_bytes(new_bytes)

        receipt["conditions"][cond] = {
            "name": col3_man["conditions"][cond]["name"],
            "filename": src_path.name,
            "source_relpath": f"../third_collection/{rel}",
            "source_sha256": src_sha,
            "output_relpath": f"materials/system_prompts/{src_path.name}",
            "output_sha256": new_sha,
            **diff_info,
        }
    if write_files:
        RECEIPT_PATH.parent.mkdir(parents=True, exist_ok=True)
        RECEIPT_PATH.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    return receipt


def print_receipt(receipt: dict, wrote: bool) -> None:
    mode = "WRITTEN" if wrote else "SELFTEST (in-memory only; no files written)"
    print(f"=== col 5 System Prompt Receipt [{mode}] ===")
    print(f"Source col 3 MANIFEST root: {receipt['source_manifest_root_hash']}")
    for cond in CONDITIONS:
        info = receipt["conditions"][cond]
        print(f"\n[{cond}] {info['filename']} ({info['total_lines']} lines)")
        print(f"  col 3 sha256 : {info['source_sha256']}")
        print(f"  col 5 sha256 : {info['output_sha256']}")
        print(f"  line18+ sha  : {info['manipulated_block_line18_onward_sha256']} (unchanged)")
        print(f"  diff (L{info['changed_line_number']})   :")
        print(f"    - {info['minus']}")
        print(f"    + {info['plus']}")
    if wrote:
        print(f"\nSaved receipt -> {RECEIPT_PATH}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true", help="Verify transformation in memory without writing files.")
    args = ap.parse_args()
    receipt = build_prompts(write_files=not args.selftest)
    print_receipt(receipt, wrote=not args.selftest)
    if args.selftest:
        print("\nMAKE_PROMPTS SELFTEST PASSED")


if __name__ == "__main__":
    main()
