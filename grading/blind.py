#!/usr/bin/env python3
"""Generate the blind key (<collection>/grading/.key/KEY.json) and unblinding utilities for any collection.

Usage:
  python3 grading/blind.py make [--collection 1|2|3|4|5]          build grading/.key/KEY.json (once; refuses to overwrite)
  python3 grading/blind.py check [--collection 1|2|3|4|5]         counts per (model code x group code); reveals nothing
  python3 grading/blind.py label FILE.csv [--collection 1|2|3|4|5]  write FILE_unblinded.csv with run_id / model / condition
  python3 grading/blind.py reveal --models [--collection 1|2|3|4|5] print the model-code mapping only
  python3 grading/blind.py reveal --all [--collection 1|2|3|4|5]    print every mapping (full unblinding)
"""
import argparse, csv, hashlib, json, re, secrets, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
COLL_NAMES = {
    1: "first_collection",
    2: "second_collection",
    3: "third_collection",
    4: "fourth_collection",
    5: "exploratory_addon",
}


def coll_paths(coll_num):
    cdir = STUDY / COLL_NAMES[coll_num]
    return {
        "cdir": cdir,
        "runs": cdir / "runs",
        "seals": cdir / "seals",
        "keydir": cdir / "grading" / ".key",
        "key": cdir / "grading" / ".key" / "KEY.json",
    }


def _parse_run_id(run_id):
    m = re.match(r"^(.+?)_(P[1-4])_(?:warm_)?r\d+$", run_id)
    return (m.group(1), m.group(2)) if m else ("", "")


def make(coll_num):
    p = coll_paths(coll_num)
    if p["key"].exists():
        sys.exit(f"Blind key already exists at {p['key']}; refusing to overwrite (codes would change).")
    if len(list(p["seals"].glob("block_*.json"))) < 8:
        sys.exit(f"Not all 8 blocks are sealed in {p['seals']}")
    runs = sorted(d for d in p["runs"].iterdir() if (d / "meta.json").exists())
    if len(runs) != 180:
        sys.exit(f"Expected 180 runs in {p['runs']}, found {len(runs)}")
    metas = {d: json.loads((d / "meta.json").read_text()) for d in runs}
    models = sorted({m.get("model_short") or m["model"] for m in metas.values()})
    conds = sorted({m["condition"] for m in metas.values()})
    rng = secrets.SystemRandom()
    mcodes, gcodes = ["MX", "MY", "MZ"][:len(models)], ["GA", "GB", "GC", "GD"][:len(conds)]
    rng.shuffle(mcodes)
    rng.shuffle(gcodes)
    model_map = dict(zip(models, mcodes))
    group_map = dict(zip(conds, gcodes))

    p["keydir"].mkdir(parents=True, exist_ok=True)
    codes, key_runs = set(), {}
    for d in runs:
        m = metas[d]
        while (code := secrets.token_hex(5)) in codes:
            pass
        codes.add(code)
        key_runs[code] = m["run_id"]
    p["key"].write_text(json.dumps({
        "models": {v: k for k, v in model_map.items()},
        "groups": {v: k for k, v in group_map.items()},
        "runs": dict(sorted(key_runs.items())),
    }, indent=1, sort_keys=True) + "\n")
    p["key"].chmod(0o600)
    ksha = hashlib.sha256(p["key"].read_bytes()).hexdigest()
    print(f"Created blind key for {COLL_NAMES[coll_num]} (180 runs) -> {p['key']}")
    print(f"Key sha256: {ksha}  (mappings not displayed)")
    check(coll_num)


def check(coll_num):
    p = coll_paths(coll_num)
    if not p["key"].exists():
        sys.exit(f"No key found at {p['key']}; run `blind.py make --collection {coll_num}` first.")
    k = json.loads(p["key"].read_text())
    inv_m = {v: mc for mc, v in k["models"].items()}
    inv_g = {v: gc for gc, v in k["groups"].items()}
    cells = {}
    for code, rid in k["runs"].items():
        m, c = _parse_run_id(rid)
        mc, gc = inv_m.get(m, "?"), inv_g.get(c, "?")
        cells[(mc, gc)] = cells.get((mc, gc), 0) + 1
    gs = sorted({g for _, g in cells})
    ms = sorted({m for m, _ in cells})
    print("      " + "  ".join(gs))
    for m in ms:
        print(f"{m}    " + "  ".join(f"{cells.get((m, g), 0):2d}" for g in gs))
    print(f"total {len(k['runs'])} blinded runs in {COLL_NAMES[coll_num]}")


def label(path, coll_num):
    p = coll_paths(coll_num)
    k = json.loads(p["key"].read_text())
    path = Path(path)
    rows = list(csv.DictReader(open(path)))
    out = path.with_name(path.stem + "_unblinded.csv")
    with open(out, "w", newline="") as f:
        fields = list(rows[0].keys()) + [c for c in ("run_id", "model", "condition") if c not in rows[0]]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            r = dict(r)
            rid = k["runs"].get(r["code"], "") if r.get("code") else r.get("run_id", "")
            r["run_id"] = rid
            m_from_id, c_from_id = _parse_run_id(rid)
            r["model"] = k["models"].get(r["model_code"], "") if r.get("model_code") else m_from_id
            r["condition"] = k["groups"].get(r["group_code"], "") if r.get("group_code") else c_from_id
            w.writerow(r)
    print(f"wrote {out}")


def reveal(what, coll_num):
    p = coll_paths(coll_num)
    k = json.loads(p["key"].read_text())
    if what in ("models", "all"):
        for c, m in sorted(k["models"].items()):
            print(f"{c} = {m}")
    if what == "all":
        for c, g in sorted(k["groups"].items()):
            print(f"{c} = {g}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["make", "check", "label", "reveal"])
    ap.add_argument("arg", nargs="?", help="CSV file for `label`")
    ap.add_argument("--collection", type=int, choices=[1, 2, 3, 4, 5], default=1, help="Collection number (default: 1)")
    ap.add_argument("--models", action="store_true", help="With `reveal`: reveal model codes only")
    ap.add_argument("--all", action="store_true", help="With `reveal`: reveal all model and profile codes")
    a = ap.parse_args()
    if a.cmd == "make":
        make(a.collection)
    elif a.cmd == "check":
        check(a.collection)
    elif a.cmd == "label":
        if not a.arg:
            sys.exit("Usage: blind.py label FILE.csv [--collection 1|2]")
        label(a.arg, a.collection)
    elif a.cmd == "reveal":
        if a.all:
            reveal("all", a.collection)
        elif a.models:
            reveal("models", a.collection)
        else:
            sys.exit("Usage: blind.py reveal --models | --all [--collection 1|2]")


if __name__ == "__main__":
    main()
