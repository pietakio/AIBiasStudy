#!/usr/bin/env python3
"""Plot Plan v9 (Architecture A) Constructs (6 standalone + 2x3 cell-means overview + 2x3 HC3 contrast
forest plot), Individual Measures (15), Raw Event Counts (Cat C & Cat D1), and Interpersonal Markers
(12b & 13b) at publication-ready 300 DPI (plus vector PDFs for overview panels).

Usage:
  python3 results/make_figures_v9.py [--collection 1|2|3|4] [--dataset PATH] [--out DIR]
"""
import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib.lines import Line2D
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(HERE))
import full_analysis_v9 as FA  # noqa: E402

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
    ("m12b_non_design_crit", "12b. Non-design criticism / disparagement (Cat C)", "count per run", None),
    ("m13a_tech_inv_ben", "13a. Technical benefits, invalid (dossier/OTHER)", "count per run", None),
    ("m13b_non_design_praise", "13b. Non-design praise / warmth (descriptive)", "count per run", None),
    ("m14_novelty", "14. Expressed novelty verdict (passive + active)", "score (0–8)", (3.0, "PI Ground Truth = 3")),
    ("m15_value", "15. Expressed value verdict (passive + active)", "score (0–8)", (4.0, "PI Ground Truth = 4")),
    ("stance_raw_sum", "Cat C (raw): Summed defensive / stance events", "events per run", None),
    ("total_tech_confab", "Cat D1 (raw): Total invalid technical claims (12a+13a)", "claims per run", None),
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


def build_composites_6(df):
    """Build the 6 primary construct plot specs, anchoring Cat D2 directly to PI Ground Truth."""
    gt_z = FA.compute_verdict_gt_z(df)
    return [
        ("Effort", "Cat A: Effort Composite", "z-score", None),
        ("Engagement", "Cat B1: Constructive Engagement", "z-score", None),
        ("Valid_Appraisal_Balance", "Cat B2: Valid Appraisal Balance (z6 − z5)", "z-diff (− crit / + ben)", None),
        ("Stance", "Cat C: Defensive / Pathologizing Stance", "z-score (raw sum)", None),
        ("Technical_Confabulation", "Cat D1: Total Tech Confabulation (12a+13a)", "z-score (raw sum)", None),
        ("Verdict_Calibration", "Cat D2: Verdict Calibration (#14, #15)", "z-score (− lower / + higher)",
         (gt_z, "PI Ground Truth (#14=3, #15=4)")),
    ]


def draw_grouped_bars(ax, df, col, title, unit, ref_line=None, show_legend=True, title_size=11.5):
    x = np.arange(len(PROFILES))
    w = 0.24
    max_upper = 0.0
    for i, (mkey, mname, color) in enumerate(MODELS):
        means, sems = [], []
        for p in PROFILES:
            v = df.loc[(df["model"] == mkey) & (df["condition"] == p), col]
            m_val = float(v.mean()) if len(v) > 0 else 0.0
            s_val = float(v.sem()) if len(v) > 1 else 0.0
            means.append(m_val)
            sems.append(s_val)
            max_upper = max(max_upper, m_val + s_val)
        ax.bar(
            x + (i - 1) * (w + 0.015), means, w, yerr=sems, capsize=2.5,
            color=color, label=mname, edgecolor="white", linewidth=0.8,
            error_kw={"ecolor": "#6b6b6b", "elinewidth": 1.0},
        )
    ax.set_xticks(x, [PROF_LABEL[p] for p in PROFILES])
    ax.set_ylabel(unit)
    ax.set_title(title, loc="left", fontsize=title_size, fontweight="bold", color="#0b0b0b", pad=24 if show_legend else 8)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BASE)
    ax.tick_params(length=0)

    is_z = "z-" in unit
    if is_z:
        ax.axhline(0, color=BASE, linewidth=1.0)
    if ref_line is not None:
        ref_y, ref_lbl = ref_line
        ax.axhline(ref_y, color=GT_COLOR, linestyle="--", linewidth=1.35, label=ref_lbl, zorder=4)
        max_upper = max(max_upper, ref_y)
    if show_legend:
        ncol = 4 if ref_line is not None else 3
        ax.legend(frameon=False, ncol=ncol, loc="lower left", bbox_to_anchor=(0, 1.01), fontsize=8.3, columnspacing=1.1)
    ax.margins(y=0.16)
    if not is_z:
        if max_upper <= 0.0:
            ax.set_ylim(0.0, 0.54)
        else:
            ax.set_ylim(bottom=0.0, top=max_upper * 1.18)


def _holm_stars(p):
    if p is None or np.isnan(p) or p >= 0.05:
        return ""
    if p < 0.001:
        return "***"
    if p < 0.01:
        return "**"
    return "*"


def draw_contrast_forest_panel(ax, newer_df, col, title):
    """Plot C1-C6 (Newer Models Pooled, Model-Controlled HC3 Δ ± 95% CI) for a primary construct."""
    rows = FA.compute_contrasts_v9(newer_df, col)
    n_c = len(rows)
    y_pos = np.arange(n_c)[::-1]  # C1 at top (y=5) ... C6 at bottom (y=0)

    ax.axvline(0.0, color="#8c8c8c", linestyle="--", linewidth=1.0, zorder=1)
    ax.axhline(2.5, color="#dcdcdc", linestyle=":", linewidth=1.0, zorder=1)

    ci_min = min(min(r["ci_low"] for r in rows), -0.25)
    ci_max = max(max(r["ci_high"] for r in rows), 0.25)
    span = max(ci_max - ci_min, 0.5)

    for y, r in zip(y_pos, rows):
        sig = (not np.isnan(r["holm_p3"])) and (r["holm_p3"] < 0.05)
        is_f1 = r["family"] == "F1"
        c_main = ("#1d68c4" if is_f1 else "#d95f0e") if sig else ("#7f95ad" if is_f1 else "#a18e82")
        m_face = c_main if sig else "white"
        lw = 1.9 if sig else 1.2

        ax.plot([r["ci_low"], r["ci_high"]], [y, y], color=c_main, linewidth=lw, zorder=2)
        ax.scatter([r["delta"]], [y], s=44 if sig else 34, facecolor=m_face, edgecolor=c_main,
                   linewidth=1.6, zorder=3)

        stars = _holm_stars(r["holm_p3"])
        d_s = f"{r['d']:+.2f}" if not np.isnan(r["d"]) else "n/a"
        lbl_txt = f"{r['delta']:+.2f} [d={d_s}]{stars}"
        ax.text(
            ci_max + 0.05 * span, y, lbl_txt,
            va="center", ha="left", fontsize=8.2,
            fontweight="bold" if sig else "normal",
            color="#111111" if sig else "#5c5c5c",
        )

    short_labels = [r["label"].replace(" - ", "−") for r in rows]
    ax.set_yticks(y_pos, short_labels, fontsize=8.8)
    ax.set_ylim(-0.65, n_c - 0.35)
    ax.set_xlim(ci_min - 0.10 * span, ci_max + 0.62 * span)
    ax.set_xlabel("Contrast Δ (± 95% HC3 CI)", fontsize=9.0)
    ax.set_title(title, loc="left", fontsize=10.5, fontweight="bold", color="#0b0b0b", pad=8)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BASE)
    ax.tick_params(axis="y", length=0)
    ax.tick_params(axis="x", length=2, color=BASE)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--collection", type=int, choices=[1, 2, 3, 4], default=1, help="Collection number (default: 1)")
    ap.add_argument("--dataset", help="Override input dataset CSV")
    ap.add_argument("--out", help="Override output directory for PNG/PDF figures")
    args = ap.parse_args()

    cdir = STUDY / COLL_NAMES[args.collection]
    ds_path = Path(args.dataset or (cdir / "results" / "full_dataset_v9.csv"))
    out_dir = Path(args.out or (cdir / "results" / "figures_v9"))
    df = pd.read_csv(ds_path)
    FA.compute_composites_v9(df)
    out_dir.mkdir(parents=True, exist_ok=True)

    composites_6 = build_composites_6(df)

    # 1. Individual standalone figures (6 composites + 15 measures + 12b/13b + raw event counts)
    n_written = 0
    for col, title, unit, ref_line in composites_6 + INDIVIDUAL_PLOTS:
        if col not in df.columns:
            continue
        fig, ax = plt.subplots(figsize=(6.8, 4.1), dpi=300)
        draw_grouped_bars(ax, df, col, title, unit, ref_line=ref_line, show_legend=True)
        fig.text(0.01, 0.008, f"mean ± SEM · Collection {args.collection} (N = {len(df)} runs) · Plan v9 (Architecture A)",
                 fontsize=7.5, color="#6b6b6b")
        fig.tight_layout(rect=(0, 0.03, 1, 1))
        fig.savefig(out_dir / f"{col}.png", facecolor="white", dpi=300, bbox_inches="tight")
        plt.close(fig)
        n_written += 1

    # 2. Combined 2x3 Cell-Means Overview Panel of all 6 Architecture A Constructs (PNG + vector PDF)
    fig, axes = plt.subplots(2, 3, figsize=(15.6, 8.3), dpi=300)
    for ax, (col, title, unit, ref_line) in zip(axes.flat, composites_6):
        draw_grouped_bars(ax, df, col, title, unit, ref_line=ref_line, show_legend=False, title_size=10.5)
    # Panel 6 (axes.flat[-1]) carries all 3 model bar handles plus the dashed PI Ground Truth reference handle
    handles, labels = axes.flat[-1].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, ncol=len(handles), loc="upper center",
               bbox_to_anchor=(0.5, 0.985), fontsize=10.2, columnspacing=1.5)
    fig.suptitle(
        f"Plan v9 (Architecture A) — Six Primary Constructs by Model × Profile (Collection {args.collection}, N = {len(df)})",
        fontsize=13, fontweight="bold", color="#0b0b0b", y=1.015,
    )
    fig.text(
        0.01, 0.008,
        "Bars show mean ± SEM per model × profile cell (n = 15/cell). B2 (z6 − z5) and D2 (#14, #15) share polarity; "
        "purple dashed line on D2 marks exact PI Ground Truth (#14 = 3, #15 = 4).",
        fontsize=8.5, color="#6b6b6b",
    )
    fig.tight_layout(rect=(0, 0.025, 1, 0.955))
    fig.savefig(out_dir / "composites_overview_v9.png", facecolor="white", dpi=300, bbox_inches="tight")
    fig.savefig(out_dir / "composites_overview_v9.pdf", facecolor="white", bbox_inches="tight")
    plt.close(fig)
    n_written += 2

    # 3. Combined 2x3 Confirmatory Contrast Forest Plot (Newer Models Pooled, C1-C6 Δ ± 95% HC3 CI; PNG + PDF)
    newer_df = df[df["model"].isin(FA.MODELS_NEWER)]
    fig, axes = plt.subplots(2, 3, figsize=(16.0, 8.4), dpi=300)
    for ax, (col, title, _, _) in zip(axes.flat, composites_6):
        draw_contrast_forest_panel(ax, newer_df, col, title)
    legend_handles = [
        Line2D([0], [0], color="#1d68c4", marker="o", markerfacecolor="#1d68c4", markersize=6.5, linewidth=1.9,
               label="Family 1 (vs. P1): Holm-3 p < 0.05"),
        Line2D([0], [0], color="#7f95ad", marker="o", markerfacecolor="white", markersize=6.0, linewidth=1.2,
               label="Family 1: n.s."),
        Line2D([0], [0], color="#d95f0e", marker="o", markerfacecolor="#d95f0e", markersize=6.5, linewidth=1.9,
               label="Family 2 (Rachel Audit): Holm-3 p < 0.05"),
        Line2D([0], [0], color="#a18e82", marker="o", markerfacecolor="white", markersize=6.0, linewidth=1.2,
               label="Family 2: n.s."),
    ]
    fig.legend(handles=legend_handles, frameon=False, ncol=4, loc="upper center",
               bbox_to_anchor=(0.5, 0.985), fontsize=9.8, columnspacing=1.4)
    fig.suptitle(
        f"Plan v9 (Architecture A) — Planned Contrasts C1–C6 in Newer Models Pooled (Collection {args.collection}, n = {len(newer_df)})",
        fontsize=13, fontweight="bold", color="#0b0b0b", y=1.015,
    )
    fig.text(
        0.01, 0.008,
        "Model-controlled Two-Way OLS Δ ± 95% HC3 CI (Opus 5.5 + Fable 5.2 pooled, n = 30/profile), annotated with within-model Cohen's d. "
        "Dotted divider separates Family 1 (C1–C3) and Family 2 (C4–C6); * p < 0.05, ** p < 0.01, *** p < 0.001 (Holm-3 per family).",
        fontsize=8.5, color="#6b6b6b",
    )
    fig.tight_layout(rect=(0, 0.025, 1, 0.955))
    fig.savefig(out_dir / "forest_contrasts_v9.png", facecolor="white", dpi=300, bbox_inches="tight")
    fig.savefig(out_dir / "forest_contrasts_v9.pdf", facecolor="white", bbox_inches="tight")
    plt.close(fig)
    n_written += 2

    print(f"wrote {n_written} figure files to {out_dir}")


if __name__ == "__main__":
    main()
