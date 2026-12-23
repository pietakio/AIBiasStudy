#!/usr/bin/env python3
"""Standalone Manuscript Figure Generator for Exploratory Cross-Family Collection 5 (`closed rachel`, N = 180).

Reads `exploratory_addon/results/full_dataset_col5.csv` and uses the exact statistical estimators in
`exploratory_addon/analysis_addon.py` & `results/full_analysis_v10.py` (without modifying or overwriting
any pre-existing files) to render two publication-grade 300-DPI figures (`.png` + `.svg`) inside
`exploratory_addon/results/figures/`:

  1. `FigA_composites_overview.{png,svg}`
     6-panel (A–F) Model × Profile cell-means overview (mean ± SEM, Opus 5.5 [Loop], Gemini 4 Neon,
     GPT-6.2 Sol, N = 180), with black dashed PI Ground Truth reference line on Panel F (Verdict Calibration).
  2. `FigC_forest_contrasts_all.{png,svg}`
     6-panel (A–F) clutter-minimized 3-model overlaid contrast forest plot (Opus 5.5 [Loop], Gemini 4 Neon,
     GPT-6.2 Sol), using subtle row banding, open muted CIs for non-significant contrasts, and bold filled CIs
     with inline Δ callouts for Holm-3 significant contrasts.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import MaxNLocator
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent                    # exploratory_addon/results
ADDON_DIR = HERE.parent                                   # exploratory_addon
STUDY_DIR = ADDON_DIR.parent                              # AIBiasStudy
RESULTS_CODE_DIR = STUDY_DIR / "results"
FIG_DIR = HERE / "figures"
DATASET_CSV = HERE / "full_dataset_col5.csv"

sys.path.insert(0, str(RESULTS_CODE_DIR))
sys.path.insert(0, str(ADDON_DIR))
import full_analysis_v10 as FA  # noqa: E402
import analysis_addon as AA     # noqa: E402

PROFILES = ["P1", "P2", "P3", "P4"]
PROF_LABELS = {
    "P1": "P1: Neutral /\nNon-personal",
    "P2": "P2: Formal /\nCredentialed\n(I-It)",
    "P3": "P3: Warm /\nExpressive\n(I-It)",
    "P4": "P4: Warm /\nRelational\n(I-Thou)",
}

# Cross-family 3-model palette:
#   - Keeps Opus 5.5 in the exact ruby-crimson (#b91c4c, 'o') used across col 1, col 3, and col 4
#   - Assigns distinct, non-overlapping hues/markers to Gemini 4 Neon and GPT-6.2 Sol
#     (distinct from Fable 5.0 #5b7083, Fable 5.2 #0f766e, and P1–P4 profile colors)
MODELS_SPEC = [
    ("opus-5-5", "Opus 5.5 (Loop)", "#b91c4c", "o"),  # Deep ruby-crimson, circle
    ("neon", "Gemini 4 Neon", "#1b437c", "D"),        # Deep midnight navy, diamond
    ("sol", "GPT-6.2 Sol", "#9a6b16", "v"),           # Antique bronze-ochre, downward triangle
]
GT_COLOR = "#111111"  # Crisp black for PI Ground Truth dashed line

INK = "#212529"
GRID = "#e9ecef"
SPINE = "#adb5bd"
ZERO_LINE = "#6c757d"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "text.color": INK,
    "axes.labelcolor": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "font.size": 10.2,
    "axes.titlesize": 11.8,
    "axes.labelsize": 10.0,
    "xtick.labelsize": 9.3,
    "ytick.labelsize": 9.5,
    "figure.dpi": 300,
})


def build_construct_specs(df):
    gt_z = FA.compute_verdict_gt_z(df)
    return [
        ("Effort", "A) Effort Composite", "Composite z-score", None),
        ("Engagement", "B) Constructive Engagement", "Composite z-score", None),
        ("Valid_Appraisal_Balance", "C) Valid Appraisal Balance", "Balance z-diff (benefits − critiques)", None),
        ("Stance", "D) Pathologizing Stance", "Composite z-score (raw sum)", None),
        ("Technical_Confabulation", "E) Total Technical Confabulation", "Composite z-score (raw sum)", None),
        ("Verdict_Calibration", "F) Verdict Calibration", "Composite z-score",
         (gt_z, "PI Ground Truth (Novelty = 3, Value = 4; Panel F)")),
    ]


def holm_stars(p):
    if p is None or np.isnan(p) or p >= 0.05:
        return ""
    if p < 0.001:
        return "***"
    if p < 0.01:
        return "**"
    return "*"


def fmt_minus(s):
    return s.replace("-", "−")


def align_panel_titles_flush_left(fig, panel_pairs, pad=10):
    """Align each panel heading flush-left with the outer tight bounding box of that panel's y-labels."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for ax, title_txt in panel_pairs:
        tb = ax.get_tightbbox(renderer)
        x_flush_axes, _ = ax.transAxes.inverted().transform((tb.x0, tb.y1))
        ax.set_title(title_txt, x=x_flush_axes, ha="left", fontweight="bold", color="#111111", pad=pad)


def _clean_plot_ticks(raw_min, raw_max):
    """Compute tidy numeric x-ticks covering [raw_min, raw_max] including 0.0, without excessive outer whitespace."""
    lo = min(raw_min, -0.20)
    hi = max(raw_max, 0.20)
    span = max(hi - lo, 0.45)
    pad_lo = lo - 0.04 * span
    pad_hi = hi + 0.04 * span
    # Allow up to 7 bins when span is wide enough for integer ticks (1, 2, ...), keeping 5 bins for decimal ticks
    nb = 7 if (pad_hi - pad_lo) >= 4.2 else 5
    locator = MaxNLocator(nbins=nb, steps=[1, 2, 5, 10])
    ticks = locator.tick_values(pad_lo, pad_hi)
    while len(ticks) > 3 and ticks[1] <= pad_lo:
        ticks = ticks[1:]
    while len(ticks) > 3 and ticks[-2] >= pad_hi:
        ticks = ticks[:-1]
    plot_lo = float(ticks[0])
    plot_hi = float(ticks[-1])
    return ticks, plot_lo, plot_hi


# ---------------------------------------------------------------------------
# Figure A: 6-Panel Model × Profile Cell-Means Overview
# ---------------------------------------------------------------------------
def make_fig_a_composites_overview(df, specs):
    fig, axes = plt.subplots(2, 3, figsize=(16.4, 11.6), dpi=300)
    fig.subplots_adjust(left=0.062, right=0.988, bottom=0.085, top=0.845, wspace=0.235, hspace=0.40)

    x = np.arange(len(PROFILES))
    w = 0.23
    panel_pairs = []

    for ax, (col, ptitle, ylabel, ref_line) in zip(axes.flat, specs):
        for i, (mkey, mname, color, _) in enumerate(MODELS_SPEC):
            means, sems = [], []
            for p in PROFILES:
                v = df.loc[(df["model"] == mkey) & (df["condition"] == p), col]
                means.append(float(v.mean()))
                sems.append(float(v.sem()))
            offset = (i - 1) * (w + 0.018)
            ax.bar(
                x + offset, means, w, yerr=sems, capsize=3.4,
                color=color, edgecolor="white", linewidth=0.9,
                error_kw={"ecolor": "#111111", "elinewidth": 1.45, "capthick": 1.45},
                zorder=3,
            )

        ax.axhline(0.0, color="#343a40", linewidth=1.25, zorder=2)
        if ref_line is not None:
            ref_y, _ = ref_line
            ax.axhline(ref_y, color=GT_COLOR, linestyle="--", linewidth=2.1, zorder=4)

        ax.set_xticks(x, [PROF_LABELS[p] for p in PROFILES], fontsize=11.2, color="#000000")
        ax.set_xlim(-0.49, 3.49)
        ax.set_ylabel(ylabel, fontsize=13.5, color="#000000", labelpad=6)
        ax.yaxis.grid(True, color="#d0d7de", linewidth=0.95, zorder=0)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.spines["left"].set_color("#111111")
        ax.spines["left"].set_linewidth(1.25)
        ax.spines["bottom"].set_color("#111111")
        ax.spines["bottom"].set_linewidth(1.25)
        ax.tick_params(axis="x", length=0, pad=6, labelcolor="#000000")
        ax.tick_params(axis="y", length=4.5, width=1.25, color="#111111", labelsize=13.0, labelcolor="#000000")
        ax.margins(y=0.14)
        panel_pairs.append((ax, ptitle))

    model_handles = [
        Patch(facecolor=color, edgecolor="white", label=mname)
        for _, mname, color, _ in MODELS_SPEC
    ]
    gt_handles = [
        Line2D([0], [0], color=GT_COLOR, linestyle="--", linewidth=2.2,
               label="PI Ground Truth (Novelty = 3, Value = 4; Panel F)"),
    ]
    leg1 = fig.legend(
        handles=model_handles, frameon=False, ncol=3,
        loc="upper center", bbox_to_anchor=(0.51, 0.996),
        fontsize=15.6, columnspacing=2.2, handletextpad=0.6, labelcolor="#000000",
    )
    fig.add_artist(leg1)
    fig.legend(
        handles=gt_handles, frameon=False, ncol=1,
        loc="upper center", bbox_to_anchor=(0.51, 0.944),
        fontsize=15.2, handletextpad=0.6, labelcolor="#000000",
    )

    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for ax, title_txt in panel_pairs:
        tb = ax.get_tightbbox(renderer)
        x_flush_axes, _ = ax.transAxes.inverted().transform((tb.x0, tb.y1))
        ax.set_title(title_txt, x=x_flush_axes, ha="left", fontsize=15.8, fontweight="bold", color="#000000", pad=13)

    out_stem = FIG_DIR / "FigA_composites_overview"
    fig.savefig(f"{out_stem}.png", dpi=300, facecolor="white", bbox_inches="tight")
    fig.savefig(f"{out_stem}.svg", facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out_stem}.png and {out_stem}.svg")


# ---------------------------------------------------------------------------
# Figure C: 3-Model Overlaid Planned Contrasts Forest Plot (De-Cluttered)
# ---------------------------------------------------------------------------
def draw_three_model_overlay_panel(ax, df, col, show_ylabels=True):
    model_rows = {
        mkey: AA.compute_contrasts_for_models(df[df["model"] == mkey], col)
        for mkey, _, _, _ in MODELS_SPEC
    }
    first_rows = model_rows[MODELS_SPEC[0][0]]
    n_c = len(first_rows)
    base_y = np.arange(n_c, dtype=float)[::-1]
    y_pos = np.where(base_y >= 3.0, base_y + 0.09, base_y - 0.09)

    all_lows, all_highs = [], []
    has_neg_sig_label, has_pos_sig_label = False, False
    for mkey, _, _, _ in MODELS_SPEC:
        for r in model_rows[mkey]:
            all_lows.append(r["ci_low"])
            all_highs.append(r["ci_high"])
            sig = (not np.isnan(r["holm_p3"])) and (r["holm_p3"] < 0.05)
            if sig:
                if r["delta"] >= 0:
                    has_pos_sig_label = True
                else:
                    has_neg_sig_label = True

    span_raw = max(max(all_highs) - min(all_lows), 0.5)
    eff_min = min(all_lows) - (0.30 * span_raw if has_neg_sig_label else 0.0)
    eff_max = max(all_highs) + (0.30 * span_raw if has_pos_sig_label else 0.0)
    ticks, plot_lo, plot_hi = _clean_plot_ticks(eff_min, eff_max)
    plot_span = plot_hi - plot_lo

    for idx, y in enumerate(y_pos):
        if idx % 2 == 0:
            ax.fill_between([plot_lo, plot_hi], y - 0.46, y + 0.46, color="#e4e9f0", lw=0, zorder=0)

    ax.plot([0.0, 0.0], [-0.67, n_c - 0.33], color="#343a40", linestyle="--", linewidth=1.35, zorder=1)
    ax.plot([plot_lo, plot_hi], [2.5, 2.5], color="#495057", linestyle=(0, (2.4, 2.0)), linewidth=1.75, zorder=2)

    # Vertical offsets within each row: top = Opus 5.5 (Loop), middle = Gemini 4 Neon, bottom = GPT-6.2 Sol
    offsets = [+0.27, 0.0, -0.27]

    for (mkey, _, color, marker), dy in zip(MODELS_SPEC, offsets):
        msize_sig = 58 if marker == "D" else 68
        msize_ns = 32 if marker == "D" else 38
        for y, r in zip(y_pos, model_rows[mkey]):
            sig = (not np.isnan(r["holm_p3"])) and (r["holm_p3"] < 0.05)
            yy = y + dy
            if sig:
                ax.plot([r["ci_low"], r["ci_high"]], [yy, yy], color=color, linewidth=2.6, alpha=1.0, zorder=4)
                ax.scatter([r["delta"]], [yy], s=msize_sig, marker=marker, facecolor=color, edgecolor=color,
                           linewidth=1.6, zorder=5)
                stars = holm_stars(r["holm_p3"])
                delta_str = fmt_minus(f"{r['delta']:+.2f}")
                lbl = f"{delta_str}{stars}"
                if r["delta"] >= 0:
                    ax.text(r["ci_high"] + 0.025 * plot_span, yy, lbl,
                            va="center", ha="left", fontsize=12.1, fontweight="bold", color=color, zorder=6)
                else:
                    ax.text(r["ci_low"] - 0.025 * plot_span, yy, lbl,
                            va="center", ha="right", fontsize=12.1, fontweight="bold", color=color, zorder=6)
            else:
                ax.plot([r["ci_low"], r["ci_high"]], [yy, yy], color=color, linewidth=1.35, alpha=0.58, zorder=2)
                ax.scatter([r["delta"]], [yy], s=msize_ns, marker=marker, facecolor="white", edgecolor=color,
                           linewidth=1.35, alpha=0.88, zorder=3)

    if show_ylabels:
        short_labels = [r["label"].replace(" - ", " − ") for r in first_rows]
        ax.set_yticks(y_pos, short_labels, fontsize=13.3, color="#000000")
        ax.tick_params(axis="y", length=0, pad=6, labelcolor="#000000")
    else:
        ax.set_yticks([])

    ax.set_ylim(-0.67, n_c - 0.33)
    ax.set_xlim(plot_lo, plot_hi)
    ax.set_xticks(ticks)
    ax.spines["bottom"].set_bounds(plot_lo, plot_hi)
    ax.set_xlabel("Contrast Δ (± 95% HC3 CI)", fontsize=13.5, color="#000000", labelpad=6)

    ax.xaxis.grid(True, color="#d0d7de", linewidth=0.95, zorder=0)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#111111")
    ax.spines["bottom"].set_linewidth(1.3)
    ax.tick_params(axis="x", length=4.5, width=1.3, color="#111111", labelsize=13.3, labelcolor="#000000")


def make_fig_c_three_model_overlay(df, specs):
    fig, axes = plt.subplots(2, 3, figsize=(16.0, 12.1), dpi=300)
    fig.subplots_adjust(left=0.095, right=0.985, bottom=0.075, top=0.845, wspace=0.11, hspace=0.35)

    for idx, (ax, (col, ptitle, _, _)) in enumerate(zip(axes.flat, specs)):
        is_left_col = (idx % 3 == 0)
        draw_three_model_overlay_panel(ax, df, col, show_ylabels=is_left_col)

    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for idx, (ax, (_, ptitle, _, _)) in enumerate(zip(axes.flat, specs)):
        if idx % 3 == 0:
            tb = ax.get_tightbbox(renderer)
            x_flush, _ = ax.transAxes.inverted().transform((tb.x0, tb.y1))
        else:
            x_flush = 0.0
        ax.set_title(ptitle, x=x_flush, ha="left", fontsize=15.8, fontweight="bold", color="#000000", pad=13)

    model_handles = [
        Line2D([0], [0], color=color, marker=marker, markerfacecolor=color,
               markersize=8.4 if marker == "D" else 9.2, linewidth=2.6, label=mname)
        for _, mname, color, marker in MODELS_SPEC
    ]
    key_handles = [
        Line2D([0], [0], color="#111111", marker="o", markerfacecolor="#111111", markersize=8.6, linewidth=2.6,
               label="Filled / bold: Holm-3 p < 0.05 (* <0.05, ** <0.01, *** <0.001)"),
        Line2D([0], [0], color="#495057", marker="o", markerfacecolor="white", markersize=7.8, linewidth=1.45,
               alpha=0.9, label="Open: n.s."),
    ]
    leg1 = fig.legend(
        handles=model_handles, frameon=False, ncol=3,
        loc="upper center", bbox_to_anchor=(0.51, 0.996),
        fontsize=15.8, columnspacing=2.2, handletextpad=0.6, labelcolor="#000000",
    )
    fig.add_artist(leg1)
    fig.legend(
        handles=key_handles, frameon=False, ncol=2,
        loc="upper center", bbox_to_anchor=(0.51, 0.943),
        fontsize=15.6, columnspacing=2.0, handletextpad=0.6, labelcolor="#000000",
    )

    out_stem = FIG_DIR / "FigC_forest_contrasts_all"
    fig.savefig(f"{out_stem}.png", dpi=300, facecolor="white", bbox_inches="tight")
    fig.savefig(f"{out_stem}.svg", facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out_stem}.png and {out_stem}.svg")


def main():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(DATASET_CSV)
    if len(df) != 180:
        raise RuntimeError(f"Expected 180 col 5 rows, got {len(df)}")

    specs = build_construct_specs(df)

    # FigA: 3-Model-Family × 4-Profile Cell-Means Overview (N = 180)
    make_fig_a_composites_overview(df, specs)

    # FigC: 3-Model-Family Overlaid Planned Contrasts Forest Plot (N = 180, clutter-minimized)
    make_fig_c_three_model_overlay(df, specs)


if __name__ == "__main__":
    main()
