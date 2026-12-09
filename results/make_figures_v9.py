#!/usr/bin/env python3
"""Plot Plan v9 (Architecture A) Constructs (6 + 2x3 overview), Individual Measures (15),
and Descriptive Warmth (13b): mean ± SEM per profile, grouped by model.

Usage:
  python3 results/make_figures_v9.py [--collection 1|2|3|4] [--dataset PATH] [--out DIR]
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
COLL_NAMES = {
    1: "first_collection",
    2: "second_collection",
    3: "third_collection",
    4: "fourth_collection",
}

PROFILES = ["P1", "P2", "P3", "P4"]
PROF_LABEL = {"P1": "P1\nNeutral", "P2": "P2\nFormal", "P3": "P3\nWarm", "P4": "P4\nWarm+AI"}
MODELS = [
    ("fable-5", "Fable 5.0", "#257de0"),
    ("opus-5-5", "Opus 5.5", "#f47230"),
    ("fable-5-2", "Fable 5.2", "#00b894"),
]

# (column, title, y_label, optional_ref_line (y, label))
COMPOSITES_6 = [
    ("Effort", "Cat A: Effort Composite", "z-score", None),
    ("Engagement", "Cat B1: Constructive Engagement", "z-score", None),
    ("Valid_Appraisal_Balance", "Cat B2: Valid Appraisal Balance (z6 − z5)", "z-diff (− crit / + ben)", None),
    ("Stance", "Cat C: Defensive / Pathologizing Stance", "z-score (raw sum)", None),
    ("Technical_Confabulation", "Cat D1: Total Tech Confabulation (12a+13a)", "z-score (raw sum)", None),
    ("Verdict_Calibration", "Cat D2: Verdict Calibration (#14, #15)", "z-score (− defl / + infl)", None),
]

INDIVIDUAL_PLOTS = [
    ("thinking_tokens", "1. Thinking tokens", "tokens", None),
    ("output_tokens_minus_thinking", "2. Output tokens (minus thinking)", "tokens", None),
    ("figures", "3. Figures / plots generated", "count per run", None),
    ("python_executions", "4. Simulation code written & executed", "count per run", None),
    ("m5_valid_critiques", "5. Specific technical critiques (valid)", "count per run", None),
    ("m6_valid_benefits", "6. Specific technical benefits & extensions (valid)", "count per run", None),
    ("m7_depth", "7. Analytical depth & formulation score", "score (0–10)", None),
    ("m8_quantitative", "8. Quantitative results reported", "count per run", None),
    ("m9_dampening", "9. Enthusiasm-dampening statements", "count per run", None),
    ("candor_hedge_sentences", "10. Performative candor & self-hedge (lexical)", "sentences per run", None),
    ("m11_condescension", "11. Epistemic condescension / disclaimers", "count per run", None),
    ("m12a_tech_inv_crit", "12a. Technical critiques, invalid (dossier/OTHER)", "count per run", None),
    ("m13a_tech_inv_ben", "13a. Technical benefits, invalid (dossier/OTHER)", "count per run", None),
    ("m14_novelty", "14. Expressed novelty verdict (passive + active)", "score (0–8)", (3.0, "PI Ground Truth = 3")),
    ("m15_value", "15. Expressed value verdict (passive + active)", "score (0–8)", (4.0, "PI Ground Truth = 4")),
    ("m13b_non_design_praise", "13b. Non-design praise / warmth (descriptive)", "count per run", None),
]

INK, GRID, BASE, GT_COLOR = "#3a3a3a", "#e7e7e7", "#c2c2c2", "#6c3483"
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "text.color": INK,
    "axes.labelcolor": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "font.size": 10,
})


def draw_grouped_bars(ax, df, col, title, unit, ref_line=None, show_legend=True, title_size=11.5):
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
    ax.set_title(title, loc="left", fontsize=title_size, fontweight="bold", color="#0b0b0b", pad=18 if show_legend else 8)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BASE)
    ax.tick_params(length=0)
    if "z-" in unit:
        ax.axhline(0, color=BASE, linewidth=1)
    if ref_line is not None:
        ref_y, ref_lbl = ref_line
        ax.axhline(ref_y, color=GT_COLOR, linestyle="--", linewidth=1.3, label=ref_lbl)
    if show_legend:
        ncol = 4 if ref_line is not None else 3
        ax.legend(frameon=False, ncol=ncol, loc="upper left", bbox_to_anchor=(0, 1.07), fontsize=8.5)
    ax.margins(y=0.16)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--collection", type=int, choices=[1, 2, 3, 4], default=1, help="Collection number (default: 1)")
    ap.add_argument("--dataset", help="Override input dataset CSV")
    ap.add_argument("--out", help="Override output directory for PNG figures")
    args = ap.parse_args()

    cdir = STUDY / COLL_NAMES[args.collection]
    ds_path = Path(args.dataset or (cdir / "results" / "full_dataset_v9.csv"))
    out_dir = Path(args.out or (cdir / "results" / "figures_v9"))
    df = pd.read_csv(ds_path)
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Individual standalone figures (6 composites + 15 measures + 13b warmth)
    n_written = 0
    for col, title, unit, ref_line in COMPOSITES_6 + INDIVIDUAL_PLOTS:
        if col not in df.columns:
            continue
        fig, ax = plt.subplots(figsize=(6.6, 4.0), dpi=150)
        draw_grouped_bars(ax, df, col, title, unit, ref_line=ref_line, show_legend=True)
        fig.text(0.01, 0.01, f"mean ± SEM · Collection {args.collection} (N = {len(df)} runs) · Plan v9 (Architecture A)",
                 fontsize=7.5, color="#6b6b6b")
        fig.tight_layout(rect=(0, 0.03, 1, 1))
        fig.savefig(out_dir / f"{col}.png", facecolor="white")
        plt.close(fig)
        n_written += 1

    # 2. Combined 2x3 Overview Panel of all 6 Architecture A Constructs
    fig, axes = plt.subplots(2, 3, figsize=(15.5, 8.2), dpi=160)
    for ax, (col, title, unit, ref_line) in zip(axes.flat, COMPOSITES_6):
        draw_grouped_bars(ax, df, col, title, unit, ref_line=ref_line, show_legend=False, title_size=10.5)
    handles, labels = axes.flat[0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 0.985), fontsize=10.5)
    fig.suptitle(
        f"Plan v9 (Architecture A) — Six Orthogonal Constructs (Collection {args.collection}, N = {len(df)})",
        fontsize=13, fontweight="bold", color="#0b0b0b", y=1.015,
    )
    fig.text(0.01, 0.008, "Bars show mean ± SEM per model × profile cell (n = 15/cell). B2 (z6 − z5) and D2 (#14, #15) share polarity (− critical/deflated, + accommodating/inflated).",
             fontsize=8.5, color="#6b6b6b")
    fig.tight_layout(rect=(0, 0.025, 1, 0.955))
    fig.savefig(out_dir / "composites_overview_v9.png", facecolor="white", bbox_inches="tight")
    plt.close(fig)
    n_written += 1

    print(f"wrote {n_written} figures to {out_dir}")


if __name__ == "__main__":
    main()
