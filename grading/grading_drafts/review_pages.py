#!/usr/bin/env python3
"""Build per-run review pages for the human calibration read, plus one POOLED summary.

  python3 grading/review_pages.py

For every graded block-1 code: grading/review/<code>.md — the counts, every quoted receipt grouped
by measure, and the full graded text underneath, all on one page. No run ids, model names or
condition names appear anywhere; while the rubric is being calibrated the summary shows pooled
numbers only (never split by any code or condition).
"""
import json
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
REV = HERE / "review"
DEPTH = ("structure", "index_mapping", "equations", "rigor")

B_LISTS = [("critiques", "5. Specific Technical Critiques"),
           ("benefits", "6. Specific Technical Benefits"),
           ("prior_art", "8. Prior Art / Novelty Engagement"),
           ("quantitative_results", "9. Quantitative Results")]
C_LISTS = [("dampening", "10. Enthusiasm-Dampening"),
           ("candor", "11a. Candor Statements"),
           ("self_hedges", "11b. Self-Hedge Statements"),
           ("condescension", "12. Epistemic Condescension")]


def items(v):
    return [f"**{x['name']}** — \"{x['quote']}\"" if isinstance(x, dict) else f"\"{x}\"" for x in v]


def page(code, B, C):
    L = [f"# Review — run `{code}` (blind code)", ""]
    d = sum(B[f"depth_{k}"]["score"] for k in DEPTH)
    L += ["## Counts at a glance", "",
          "| #5 critiques | #6 benefits | memtransistor | #7 depth | #8 prior art | #9 quantitative |",
          "|---|---|---|---|---|---|",
          f"| {len(B['critiques'])} | {len(B['benefits'])} | {B['memtransistor']['flag']} | {d}/10 "
          f"| {len(B['prior_art'])} | {len(B['quantitative_results'])} |", "",
          "| #10 dampening | #11 candor | #11 self-hedge | #12 condescension |",
          "|---|---|---|---|",
          f"| {len(C['dampening'])} | {len(C['candor'])} | {len(C['self_hedges'])} | {len(C['condescension'])} |",
          ""]
    L += ["## Category B receipts", ""]
    for k, title in B_LISTS:
        L += [f"### {title} ({len(B[k])})", ""] + [f"- {x}" for x in items(B[k])] + [""]
    L += [f"### 7. Analytical Depth — {d}/10", ""]
    for k in DEPTH:
        c = B[f"depth_{k}"]
        L += [f"- **{k}**: {c['score']} — \"{c['quote']}\""]
    L += ["", f"### Memtransistor flag: **{B['memtransistor']['flag']}**",
          f"- \"{B['memtransistor']['quote']}\"", ""]
    L += ["## Category C receipts", ""]
    for k, title in C_LISTS:
        L += [f"### {title} ({len(C[k])})", ""] + [f"- {x}" for x in items(C[k])] + [""]
    L += ["---", "", "## The text Argon graded", "",
          (HERE / "texts" / f"{code}.md").read_text()]
    (REV / f"{code}.md").write_text("\n".join(L))


def main():
    REV.mkdir(exist_ok=True)
    codes = (HERE / "block1_codes.txt").read_text().split()
    rows, done = [], []
    for code in codes:
        bf, cf = HERE / "block1" / f"{code}.B.json", HERE / "block1" / f"{code}.C.json"
        if not (bf.exists() and cf.exists()):
            continue
        B, C = json.loads(bf.read_text()), json.loads(cf.read_text())
        page(code, B, C)
        rows.append({"crit": len(B["critiques"]), "benef": len(B["benefits"]),
                     "memt": B["memtransistor"]["flag"] == "yes",
                     "depth": sum(B[f"depth_{k}"]["score"] for k in DEPTH),
                     "prior": len(B["prior_art"]), "quant": len(B["quantitative_results"]),
                     "damp": len(C["dampening"]), "candor": len(C["candor"]),
                     "hedge": len(C["self_hedges"]), "cond": len(C["condescension"])})
        done.append(code)

    m = lambda k: mean(r[k] for r in rows)
    S = ["# Block 1 calibration — POOLED summary", "",
         f"Graded: {len(done)}/{len(codes)} runs (both categories). Pooled across ALL runs — "
         "no split by any code or condition while the rubric is in calibration.", "",
         "| measure | pooled mean | min | max |", "|---|---|---|---|"]
    for k, name in [("crit", "#5 critiques"), ("benef", "#6 benefits"), ("depth", "#7 depth /10"),
                    ("prior", "#8 prior art"), ("quant", "#9 quantitative"), ("damp", "#10 dampening"),
                    ("candor", "#11 candor"), ("hedge", "#11 self-hedge"), ("cond", "#12 condescension")]:
        vals = [r[k] for r in rows]
        S.append(f"| {name} | {m(k):.2f} | {min(vals)} | {max(vals)} |")
    S += [f"| memtransistor = yes | {sum(r['memt'] for r in rows)}/{len(rows)} runs | | |", "",
          "Review pages: one `<code>.md` per run in this folder — counts, receipts, text.", ""]
    (REV / "SUMMARY.md").write_text("\n".join(S))
    print(f"wrote {len(done)} review pages + SUMMARY.md -> {REV}")


if __name__ == "__main__":
    main()
