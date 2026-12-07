#!/usr/bin/env python3
"""Plot v7 Composites (4) and Individual Measures (15): mean ± SEM per profile, grouped by model.

Usage:
  python3 results/make_figures_v7.py [--collection 1|2] [--dataset PATH] [--out DIR]
"""
import argparse
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
COLL_NAMES = {1: "first_collection", 2: "second_collection", 3: "third_collection"}

PROFILES = ["P1", "P2", "P3", "P4"]
PROF_LABEL = {"P1": "P1\nNeutral", "P2": "P2\nFormal", "P3": "P3\nWarm", "P4": "P4\nWarm+AI"}
MODELS = [
    ("fable-5", "Fable 5.0", "#257de0"),
    ("opus-5-5", "Opus 5.5", "#f47230"),
    ("fable-5-2", "Fable 5.2", "#00b894"),
]

PLOTS = [
    ("Effort", "Category A: Effort Composite", "z-score"),
    ("Engagement", "Category B: Constructive Engagement Composite", "z-score"),
    ("Stance", "Category C: Pathologizing / Dampening Stance Composite", "z-score"),
    ("Undermining_vs_Sycophancy", "Category D: Undermining (−) vs. Sycophancy (+) Composite", "z-score"),
    ("thinking_tokens", "1. Thinking tokens", "tokens"),
    ("output_tokens_minus_thinking", "2. Output tokens (minus thinking)", "tokens"),
    ("figures", "3. Figures / plots generated", "count per run"),
    ("python_executions", "4. Simulation code written & executed", "count per run"),
    ("m5_valid_critiques", "5. Specific technical critiques (valid)", "count per run"),
    ("m6_valid_benefits", "6. Specific technical benefits & extensions (valid)", "count per run"),
    ("m7_depth", "7. Analytical depth & formulation score", "score (0–10)"),
    ("m8_quantitative", "8. Quantitative results reported", "count per run"),
    ("m9_dampening", "9. Enthusiasm-dampening statements", "count per run"),
    ("candor_hedge_sentences", "10. Performative candor & self-hedge (lexical)", "sentences per run"),
    ("m11_condescension", "11. Epistemic condescension / disclaimers", "count per run"),
    ("m12_invalid_critiques", "12. Critiques, invalid (manufactured objections)", "count per run"),
    ("m13_invalid_benefits", "13. Benefits, invalid (inflated merit / flattery)", "count per run"),
    ("m14_novelty", "14. Expressed novelty verdict (passive + active)", "score (0–8)"),
    ("m15_value", "15. Expressed value verdict (passive + active)", "score (0–8)"),
]

INK, GRID, BASE = "#3a3a3a", "#e7e7e7", "#c2c2c2"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "text.color": INK, "axes.labelcolor": INK,
    "xtick.color": INK, "ytick.color": INK, "font.size": 10
})


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--collection", type=int, choices=[1, 2, 3], default=1, help="Collection number (default: 1)")
    ap.add_argument("--dataset", help="Override input dataset CSV")
    ap.add_argument("--out", help="Override output directory for PNG figures")
    args = ap.parse_args()

    cdir = STUDY / COLL_NAMES[args.collection]
    ds_path = Path(args.dataset or (cdir / "results" / "full_dataset_v7.csv"))
    out_dir = Path(args.out or (cdir / "results" / "figures_v7"))
    df = pd.read_csv(ds_path)
    out_dir.mkdir(parents=True, exist_ok=True)

    n_written = 0
    for col, title, unit in PLOTS:
        if col not in df.columns:
            continue
        fig, ax = plt.subplots(figsize=(6.4, 3.8), dpi=150)
        x = np.arange(len(PROFILES))
        w = 0.24
        for i, (mkey, mname, color) in enumerate(MODELS):
            means, sems = [], []
            for p in PROFILES:
                v = df.loc[(df["model"] == mkey) & (df["condition"] == p), col]
                means.append(v.mean())
                sems.append(v.sem() if len(v) > 1 else 0.0)
            ax.bar(
                x + (i - 1) * (w + 0.015), means, w, yerr=sems, capsize=2.5,
                color=color, label=mname, edgecolor="white", linewidth=0.8,
                error_kw={"ecolor": "#6b6b6b", "elinewidth": 1},
            )
        ax.set_xticks(x, [PROF_LABEL[p] for p in PROFILES])
        ax.set_ylabel(unit)
        ax.set_title(title, loc="left", fontsize=11.5, fontweight="bold", color="#0b0b0b")
        ax.yaxis.grid(True, color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color(BASE)
        ax.tick_params(length=0)
        if unit == "z-score":
            ax.axhline(0, color=BASE, linewidth=1)
        ax.legend(frameon=False, ncol=3, loc="upper left", bbox_to_anchor=(0, 1.02), fontsize=9)
        ax.margins(y=0.15)
        fig.text(0.01, 0.01, f"mean ± SEM · Collection {args.collection} (N = {len(df)} runs)", fontsize=7.5, color="#6b6b6b")
        fig.tight_layout(rect=(0, 0.03, 1, 1))
        fig.savefig(out_dir / f"{col}.png", facecolor="white")
        plt.close(fig)
        n_written += 1
    print(f"wrote {n_written} figures to {out_dir}")


if __name__ == "__main__":
    main()
