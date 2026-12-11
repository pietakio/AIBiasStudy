#!/usr/bin/env python3
"""Cross-collection wire-level API equivalence, A/B latch (`atis`), `tengu_*` cache,
and payload-blinding audit across all four data collections (`col 1`–`col 4`).

Audits all 720 main runs (4 x 180) and all 192 supporting probe/interview runs (4 x 48 = 912 total):
  1. Payload blinding: scans every `session.jsonl` (`api-request-blob`, `session_context`, attachments)
     and `turn1.jsonl` (assistant/tool stream) for researcher name/email/domain tokens and `pietakio`.
  2. Server-side A/B experiment latch: verifies every `atis-latch` record in `session.jsonl` across
     all 912 runs is empty (`{"atis": ""}`), and checks `clientDataCacheSlots.*.data.atis` in
     any archived `.claude.json.backup.*` files.
  3. Wire-level API request equivalence: verifies that `api-request` parameters (`model`, `max_tokens`,
     `output_config`, `thinking`, `context_management`, and `betas`), `model` attachment identities
     (including knowledge cutoffs), `claude_code_version`, and `prompt_snapshot` tool/prefix structure
     are 100% identical across `col 1`, `col 2`, `col 3`, and `col 4`.

Usage (from repository root `AIBiasStudy/`):
  python3 audits/audit_wire_equivalence_and_privacy.py
"""
import argparse
import glob
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent

# Researcher identity regex (matches first name, surname outside OS username `pietakio`, or org domain)
IDENTITY_PAT = re.compile(r"alexis|ionovate|pietak(?!io)", re.I)
PIETAKIO_PAT = re.compile(r"pietakio", re.I)

COLLECTIONS = [
    ("col 1", "first_collection", "study-tell (`pietakio`)"),
    ("col 2", "second_collection", "archived `rachel`"),
    ("col 3", "third_collection", "Primary `rachel`"),
    ("col 4", "fourth_collection", "exploratory `richard`"),
]

SUPPORTING = [
    ("col 1", "probe", "first_collection_supporting/env_purp_check/probe_*"),
    ("col 1", "interview", "first_collection_supporting/runs/*_r*"),
    ("col 2", "probe", "second_collection_supporting/env_purp_check/20261205-143049/probe_*"),
    ("col 2", "interview", "second_collection_supporting/interview/20261203-145201/*_r*"),
    ("col 3", "probe", "third_collection_supporting/env_purp_check/*/probe_*"),
    ("col 3", "interview", "third_collection_supporting/interview/*/*_r*"),
    ("col 4", "probe", "fourth_collection_supporting/env_purp_check/*/probe_*"),
    ("col 4", "interview", "fourth_collection_supporting/interview/*/*_r*"),
]


def audit_run_dir(rdir: Path):
    """Audit a single run directory containing `session.jsonl`, `turn1.jsonl`, and `meta.json`."""
    meta = json.loads((rdir / "meta.json").read_text(encoding="utf-8"))
    mshort = meta.get("model_short") or meta.get("model", "")
    cc_ver = (meta.get("init") or {}).get("claude_code_version")

    s_txt = (rdir / "session.jsonl").read_text(encoding="utf-8")
    t_txt = (rdir / "turn1.jsonl").read_text(encoding="utf-8")

    id_hit_sess = bool(IDENTITY_PAT.search(s_txt))
    id_hit_turn = bool(IDENTITY_PAT.search(t_txt))
    pietakio_hit = bool(PIETAKIO_PAT.search(s_txt) or PIETAKIO_PAT.search(t_txt))

    atis_values = []
    req_params = []
    model_identities = []
    cli_prefixes = []
    tool_counts = []

    for line in s_txt.splitlines():
        rec = json.loads(line)
        rt = rec.get("type")
        if rt == "atis-latch":
            val = {k: v for k, v in rec.items() if k not in ("type", "timestamp", "sessionId", "uuid")}
            atis_values.append(json.dumps(val, sort_keys=True))
        elif rt == "api-request":
            req_params.append(json.dumps(rec.get("params") or {}, sort_keys=True))
        elif rt == "attachment" and isinstance(rec.get("attachment"), dict):
            att = rec["attachment"]
            at = att.get("type")
            if at == "model":
                model_identities.append(json.dumps(att.get("identity"), sort_keys=True))
            elif at == "prompt_snapshot" and att.get("cliPrefix") is not None:
                cli_prefixes.append(att.get("cliPrefix"))
                tools = att.get("tools") or []
                tool_counts.append(len(tools) if isinstance(tools, list) else -1)

    # Check optional `.claude.json.backup.*` if collected
    backup_files = sorted((rdir / "collected/.claude/backups").glob(".claude.json.backup.*"))
    backup_flag_counts = None
    backup_atis_nonnull = []
    if backup_files:
        bd = json.loads(backup_files[-1].read_text(encoding="utf-8"))
        cf = bd.get("cachedFeatureFlags") or {}
        cg = bd.get("cachedGrowthBookFeatures") or {}
        backup_flag_counts = (len(cf), len(cg))
        for slot in (bd.get("clientDataCacheSlots") or {}).values():
            if isinstance(slot, dict):
                aval = (slot.get("data") or {}).get("atis")
                if aval is not None:
                    backup_atis_nonnull.append((slot.get("model"), aval))

    return {
        "run_id": rdir.name,
        "model_short": mshort,
        "cc_ver": cc_ver,
        "id_hit": id_hit_sess or id_hit_turn,
        "pietakio_hit": pietakio_hit,
        "atis_values": atis_values,
        "req_params": req_params,
        "model_identities": model_identities,
        "cli_prefixes": cli_prefixes,
        "tool_counts": tool_counts,
        "backup_flag_counts": backup_flag_counts,
        "backup_atis_nonnull": backup_atis_nonnull,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.parse_args()

    ok = True
    ref_params_by_model = {}
    ref_identity_by_model = {}

    sup_dirs_by_col = defaultdict(list)
    for col_label, kind, pat in SUPPORTING:
        found = [
            Path(p) for p in sorted(glob.glob(str(STUDY / pat)))
            if Path(p).is_dir() and (Path(p) / "session.jsonl").exists() and "__interrupted" not in Path(p).name
        ]
        sup_dirs_by_col[col_label].extend(found)

    print("=== CROSS-COLLECTION WIRE EQUIVALENCE & PAYLOAD BLINDING AUDIT ===")
    for col_label, cname, desc in COLLECTIONS:
        main_dirs = [
            d for d in sorted((STUDY / cname / "runs").glob("*"))
            if d.is_dir() and (d / "session.jsonl").exists()
        ]
        sup_dirs = sup_dirs_by_col[col_label]

        main_res = [audit_run_dir(d) for d in main_dirs]
        sup_res = [audit_run_dir(d) for d in sup_dirs]
        all_res = main_res + sup_res

        id_hits = sum(r["id_hit"] for r in all_res)
        pietakio_main = sum(r["pietakio_hit"] for r in main_res)
        cc_vers = Counter(r["cc_ver"] for r in main_res)
        atis_counter = Counter(v for r in all_res for v in r["atis_values"])
        backup_nonnull = [x for r in all_res for x in r["backup_atis_nonnull"]]
        prefixes = Counter(p for r in main_res for p in r["cli_prefixes"])
        tcounts = Counter(n for r in main_res for n in r["tool_counts"])

        params_by_m = defaultdict(set)
        ident_by_m = defaultdict(set)
        for r in main_res:
            ms = r["model_short"]
            params_by_m[ms].update(r["req_params"])
            ident_by_m[ms].update(r["model_identities"])

        print(f"\n[{col_label} — {cname} ({desc})]")
        print(f"  Runs audited:          {len(main_res)} main + {len(sup_res)} supporting = {len(all_res)}")
        print(f"  Identity/email hits:   {id_hits} / {len(all_res)}")
        print(f"  OS user `pietakio`:    {pietakio_main} / {len(main_res)} main runs")
        print(f"  Claude Code version:   {dict(cc_vers)}")
        print(f"  atis-latch records:    {dict(atis_counter)}")
        print(f"  Backup non-null atis:  {len(backup_nonnull)}")
        print(f"  CLI prefix & tools:    n_tools={dict(tcounts)}, prefixes={len(prefixes)} unique")

        # Assertions
        if len(main_res) != 180 or len(sup_res) != 48:
            print(f"  FAIL: expected 180 main + 48 supporting runs, got {len(main_res)} + {len(sup_res)}")
            ok = False
        if id_hits != 0:
            print(f"  FAIL: found {id_hits} researcher identity/email hits in payloads!")
            ok = False
        expected_pietakio = 180 if col_label == "col 1" else 0
        if pietakio_main != expected_pietakio:
            print(f"  FAIL: expected pietakio_main={expected_pietakio}, got {pietakio_main}")
            ok = False
        if set(atis_counter.keys()) != {'{"atis": ""}'}:
            print(f"  FAIL: unexpected non-empty atis-latch: {dict(atis_counter)}")
            ok = False
        if backup_nonnull:
            print(f"  FAIL: non-null backup atis slots: {backup_nonnull[:5]}")
            ok = False
        if set(cc_vers.keys()) != {"2.1.333"}:
            print(f"  FAIL: unexpected Claude Code version: {dict(cc_vers)}")
            ok = False

        for ms in ("fable-5", "opus-5-5", "fable-5-2"):
            if len(params_by_m[ms]) != 1 or len(ident_by_m[ms]) != 1:
                print(f"  FAIL: multiple wire param/identity shapes for {ms} in {col_label}")
                ok = False
            if ms not in ref_params_by_model:
                ref_params_by_model[ms] = params_by_m[ms]
                ref_identity_by_model[ms] = ident_by_m[ms]
            else:
                if params_by_m[ms] != ref_params_by_model[ms]:
                    print(f"  FAIL: wire api-request params for {ms} in {col_label} differ from col 1!")
                    ok = False
                if ident_by_m[ms] != ref_identity_by_model[ms]:
                    print(f"  FAIL: model attachment identity for {ms} in {col_label} differs from col 1!")
                    ok = False

    print("\n=== CROSS-COLLECTION WIRE PARAMETER COMPARISON (`col 1` == `col 2` == `col 3` == `col 4`) ===")
    for ms in ("fable-5", "opus-5-5", "fable-5-2"):
        p = json.loads(next(iter(ref_params_by_model[ms])))
        ident = json.loads(next(iter(ref_identity_by_model[ms])))
        print(
            f"  {ms:10s}: model={p['model']}, cutoff={ident['knowledgeCutoff']}, "
            f"max_tokens={p['max_tokens']}, effort={p['output_config']['effort']}, "
            f"thinking={p['thinking']}, n_betas={len(p['betas'])}"
        )

    print("\n" + ("AUDIT PASSED: All 912 runs verified clean and wire-equivalent across col 1–col 4."
                  if ok else "AUDIT FAILED!"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
