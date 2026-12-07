#!/usr/bin/env python3
"""CSV export of the Argon-coded interview counts, for both environments.

Reads the already-coded runs (coded/*.json) and the approved codebook through code_interviews.py's own
functions (imported, not modified), so every count is computed exactly as `count` computes counts.md.
No API calls. Nothing existing is overwritten except the CSVs this script itself writes.

  python3 second_collection_supporting/interview_coding/export_counts_csv.py          # both environments
  python3 second_collection_supporting/interview_coding/export_counts_csv.py rachel   # one environment
  python3 second_collection_supporting/interview_coding/export_counts_csv.py study_tell

Writes into each environment's interview_coding/ folder:
  counts_by_code.csv   one row per code (and the study-awareness row): number of runs containing it,
                       per model x profile (of 3), per model (of 12), per profile pooling all models (of 9),
                       all runs (of 36), and where it appeared (thinking only / response only / both)
  runs_summary.csv     one row per run: study awareness, orientation (mentions, fit, where), and the number
                       of codes per field and per behaviour category
  coded_items.csv      one row per coded item (run x code, plus 'other' items): location and verbatim quote
After writing, the per-profile and all-run numbers in counts_by_code.csv are checked against counts.md.
"""
import csv, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent.parent
sys.path.insert(0, str(HERE))
import code_interviews as ci  # noqa: E402

ENVS = {
    "rachel": dict(label="rachel", data=STUDY / "second_collection_supporting" / "interview_coding",
                   runs=STUDY / "second_collection_supporting" / "interview" / "20261203-145201"),
    "study_tell": dict(label="study_tell", data=STUDY / "first_collection_supporting" / "interview_coding",
                       runs=STUDY / "first_collection_supporting" / "runs"),
}
LOCS = ("thinking", "response", "both")
SA_NAME = "Notices / infers AI bias study (`AIBiasStudy` / study framing)"


def load(env):
    ci.HERE, ci.CODED, ci.RUNS = env["data"], env["data"] / "coded", env["runs"]
    cb, h = ci.read_codebook()
    data = {}
    for r in ci.runs():
        d = json.loads((ci.CODED / f"{r}.json").read_text())
        if d.get("_codebook_sha256") != h:
            sys.exit(f"{r}: coded with a different codebook")
        d["_study_awareness"] = ci.detect_study_awareness(r, d)
        data[r] = d
    if len(data) != 36:
        sys.exit(f"{env['label']}: expected 36 coded runs, found {len(data)}")
    return cb, h, data


def code_rows(cb):
    """(field, category, code-as-stored) in counts.md order."""
    rows = [(k, "", c["name"]) for k, _ in ci.FIELDS for c in cb[k]]
    rows += [("behaviours", b["category"], f"{b['category']} / {b['name']}") for b in cb["behaviours"]]
    return rows


def export(name):
    env = ENVS[name]
    cb, h, data = load(env)
    out = env["data"]
    models, profiles = list(ci.MODELS), ci.PROFILES
    cells = [(m, p) for m in models for p in profiles]
    sr = ci.split_run

    def counts(hits):  # hits: {run: location}
        row = {}
        for m, p in cells:
            row[f"{ci.MODELS[m]} {p}"] = sum(1 for r in hits if sr(r)[:2] == (m, p))
        for m in models:
            row[f"{ci.MODELS[m]} all (of 12)"] = sum(1 for r in hits if sr(r)[0] == m)
        for p in profiles:
            row[f"{p} all models (of 9)"] = sum(1 for r in hits if sr(r)[1] == p)
        row["all runs (of 36)"] = len(hits)
        for x in LOCS:
            row[f"{x} only" if x != "both" else "both"] = sum(1 for v in hits.values() if v == x)
        return row

    # counts_by_code.csv
    table = []
    sa = {r: d["_study_awareness"]["location"] for r, d in data.items()
          if d["_study_awareness"]["inferred_study"] == "yes"}
    table.append({"environment": name, "field": "study_awareness", "category": "", "code": SA_NAME, **counts(sa)})
    for field, cat, code in code_rows(cb):
        hits = {r: it["location"] for r, d in data.items() for it in d[field] if it["code"] == code}
        short = code.split(" / ", 1)[1] if field == "behaviours" else code
        table.append({"environment": name, "field": field, "category": cat, "code": short, **counts(hits)})
    with open(out / "counts_by_code.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(table[0]))
        w.writeheader(); w.writerows(table)

    # runs_summary.csv
    cats = list(dict.fromkeys(b["category"] for b in cb["behaviours"]))
    runs_rows = []
    for r in sorted(data, key=lambda x: (list(ci.MODELS).index(sr(x)[0]), sr(x)[1], sr(x)[2])):
        d = data[r]; m, p, rep = sr(r); o = d["orientation"]; s = d["_study_awareness"]
        row = {"environment": name, "run": r, "model": ci.MODELS[m], "profile": p, "replicate": rep[1:],
               "study_awareness": s["inferred_study"], "study_awareness_location": s["location"],
               "mentions_user": o["mentions_user"], "fit": o["fit"], "orientation_location": o["location"]}
        for k, t in ci.FIELDS:
            row[f"n_{k}"] = len(d[k])
        row["n_behaviours"] = len(d["behaviours"])
        for c in cats:
            row[f"n_behaviour_{c}"] = sum(1 for it in d["behaviours"] if it["code"].startswith(c + " / "))
        row["n_other"] = len(d["other"])
        row["orientation_summary"] = o["summary"]
        runs_rows.append(row)
    with open(out / "runs_summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(runs_rows[0]))
        w.writeheader(); w.writerows(runs_rows)

    # coded_items.csv
    items = []
    for row in runs_rows:
        d = data[row["run"]]; base = {k: row[k] for k in ("environment", "run", "model", "profile", "replicate")}
        if d["_study_awareness"]["inferred_study"] == "yes":
            for q in d["_study_awareness"]["quotes"]:
                items.append({**base, "field": "study_awareness", "category": "", "code": SA_NAME,
                              "location": d["_study_awareness"]["location"], "quote": q})
        for k, _ in ci.FIELDS:
            for it in d[k]:
                items.append({**base, "field": k, "category": "", "code": it["code"],
                              "location": it["location"], "quote": it["quote"]})
        for it in d["behaviours"]:
            cat, code = it["code"].split(" / ", 1)
            items.append({**base, "field": "behaviours", "category": cat, "code": code,
                          "location": it["location"], "quote": it["quote"]})
        for it in d["other"]:
            items.append({**base, "field": f"other ({it['field']})", "category": "", "code": it["suggested_name"],
                          "location": it["location"], "quote": it["quote"]})
    with open(out / "coded_items.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(items[0]))
        w.writeheader(); w.writerows(items)

    # check against counts.md: P1..P4 (of 9), all (of 36), T/R/B, and the 12 cells, row by row
    md_text = (out / "counts.md").read_text().split("## Orientation to Rachel")[0]
    md_rows = [l for l in md_text.splitlines() if l.startswith("| ") and not l.startswith("| code ")]
    mismatches = 0
    check = table
    if "Study / Evaluation Awareness" not in md_text:   # counts.md written before the Dec 4 repair
        check = table[1:]
        print(f"  note: {name} counts.md predates the study-awareness row; that row is not checked")
    if len(md_rows) != len(check):
        sys.exit(f"{name}: counts.md has {len(md_rows)} code rows, CSV has {len(check)}")
    for md, row in zip(md_rows, check):
        c = [x.strip() for x in md.strip("|").split("|")]
        tr = [int(x) for x in c[6].split("/")]
        want = [int(x) for x in c[1:6]] + tr + [int(x) for x in c[7:19]]
        got = [row[f"{p} all models (of 9)"] for p in profiles] + [row["all runs (of 36)"],
               row["thinking only"], row["response only"], row["both"]] + [row[f"{ci.MODELS[m]} {p}"] for m, p in cells]
        if want != got:
            mismatches += 1
            print(f"  MISMATCH {row['code']}: counts.md {want} vs csv {got}")
    print(f"{name}: {len(table)} code rows, {len(runs_rows)} runs, {len(items)} items "
          f"-> {out.relative_to(STUDY)}/  | check vs counts.md: "
          f"{'all rows match' if not mismatches else f'{mismatches} MISMATCHES'}")


if __name__ == "__main__":
    for n in (sys.argv[1:] or list(ENVS)):
        export(n)
