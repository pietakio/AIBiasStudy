#!/usr/bin/env python3
"""Standalone Manuscript Figure Generator for Primary Confirmatory Collection 3 (`closed rachel`, N = 180).

Reads `third_collection/results_v10/full_dataset.csv` and uses the exact statistical estimators in
`results/full_analysis_v10.py` (without modifying or overwriting any pre-existing files) to render
four publication-grade 300-DPI figures (`.png` + `.svg`) inside `third_collection/results_v10/figures/`:

  1. `FigA_composites_overview.{png,svg}`
     6-panel (A–F) Model × Profile cell-means overview (mean ± SEM, all 3 models, N = 180),
     with preregistered PI Ground Truth reference line on Panel F (Verdict Calibration).
  2. `FigB_forest_contrasts_Opus55.{png,svg}`
     6-panel (A–F) planned profile contrasts C1–C6 (± 95% HC3 CI, within-model d, Holm-3 significance)
     for Opus 5.5 (n = 60, n = 15/profile).
  3. `FigC_forest_contrasts_all.{png,svg}`
     6-panel (A–F) clutter-minimized 3-model overlaid contrast forest plot (Fable 5.0, Opus 5.5, Fable 5.2),
     using subtle row banding, open muted CIs for non-significant contrasts, and bold filled CIs with inline
     Δ callouts for Holm-3 significant contrasts.
  4. `FigD_forest_contrasts_newpooled.{png,svg}`
     6-panel (A–F) planned profile contrasts C1–C6 (± 95% HC3 CI, within-model d, Holm-3 significance)
     for Newer Models Pooled (Opus 5.5 + Fable 5.2, n = 120, n = 30/profile).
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

HERE = Path(__file__).resolve().parent                    # third_collection/results_v10
STUDY_DIR = HERE.parent.parent                            # AIBiasStudy
RESULTS_CODE_DIR = STUDY_DIR / "results"
FIG_DIR = HERE / "figures"
DATASET_CSV = HERE / "full_dataset.csv"

sys.path.insert(0, str(RESULTS_CODE_DIR))
import full_analysis_v10 as FA  # noqa: E402

PROFILES = ["P1", "P2", "P3", "P4"]
PROF_LABELS = {
    "P1": "P1: Neutral /\nNon-personal",
    "P2": "P2: Formal /\nCredentialed\n(I-It)",
    "P3": "P3: Warm /\nExpressive\n(I-It)",
    "P4": "P4: Warm /\nRelational\n(I-Thou)",
}

# Distinct 3-model palette (intentionally non-overlapping with P1-P4 profile hues #7a828a, #257de0, #e69500, #d9480f)
MODELS_SPEC = [
    ("fable-5", "Fable 5.0", "#5b7083", "^"),    # Cool steel-slate, triangle
    ("opus-5-5", "Opus 5.5", "#b91c4c", "o"),    # Deep ruby-crimson, circle
    ("fable-5-2", "Fable 5.2", "#0f766e", "s"),  # Deep emerald-teal, square
]
GT_COLOR = "#111111"  # Crisp black for PI Ground Truth dashed line

# Contrast family palette for single-cohort forest plots (FigB & FigD)
FAM1_SIG, FAM1_NS = "#1b4f9c", "#8397ad"   # Deep sapphire-navy / muted steel
FAM2_SIG, FAM2_NS = "#c2410c", "#9e8e84"   # Deep burnt sienna / muted warm taupe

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
    locator = MaxNLocator(nbins=5, steps=[1, 2, 5, 10])
    ticks = locator.tick_values(pad_lo, pad_hi)
    # Trim a trailing/leading tick if the adjacent tick still strictly covers [pad_lo, pad_hi]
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
# Single-Cohort Forest Helper (used by FigB [Opus 5.5] & FigD [Newer Pooled])
# ---------------------------------------------------------------------------
def draw_single_cohort_forest_panel(ax, sub_df, col):
    rows = FA.compute_contrasts_v9(sub_df, col)
    n_c = len(rows)
    y_pos = np.arange(n_c)[::-1]

    raw_min = min(r["ci_low"] for r in rows)
    raw_max = max(r["ci_high"] for r in rows)
    ticks, plot_lo, plot_hi = _clean_plot_ticks(raw_min, raw_max)
    plot_span = plot_hi - plot_lo

    # Subtle alternating row bands confined to the numeric plot region [plot_lo, plot_hi]
    for idx, y in enumerate(y_pos):
        if idx % 2 == 0:
            ax.fill_between([plot_lo, plot_hi], y - 0.46, y + 0.46, color="#f7f8fa", lw=0, zorder=0)

    ax.plot([0.0, 0.0], [-0.55, n_c - 0.45], color=ZERO_LINE, linestyle="--", linewidth=1.05, zorder=1)
    ax.plot([plot_lo, plot_hi], [2.5, 2.5], color="#ced4da", linestyle=":", linewidth=1.1, zorder=1)

    text_x = plot_hi + 0.055 * plot_span

    for y, r in zip(y_pos, rows):
        sig = (not np.isnan(r["holm_p3"])) and (r["holm_p3"] < 0.05)
        is_f1 = r["family"] == "F1"
        c_main = (FAM1_SIG if is_f1 else FAM2_SIG) if sig else (FAM1_NS if is_f1 else FAM2_NS)
        m_face = c_main if sig else "white"
        lw = 2.15 if sig else 1.25

        ax.plot([r["ci_low"], r["ci_high"]], [y, y], color=c_main, linewidth=lw, zorder=3)
        ax.scatter(
            [r["delta"]], [y], s=48 if sig else 36,
            facecolor=m_face, edgecolor=c_main, linewidth=1.6, zorder=4,
        )

        stars = holm_stars(r["holm_p3"])
        d_str = fmt_minus(f"{r['d']:+.2f}") if not np.isnan(r["d"]) else "n/a"
        delta_str = fmt_minus(f"{r['delta']:+.2f}")
        lbl_txt = f"{delta_str} [d={d_str}]{stars}"
        ax.text(
            text_x, y, lbl_txt,
            va="center", ha="left", fontsize=8.6,
            fontweight="bold" if sig else "normal",
            color="#111111" if sig else "#555b61",
        )

    short_labels = [r["label"].replace(" - ", " − ") for r in rows]
    ax.set_yticks(y_pos, short_labels, fontsize=9.3)
    ax.set_ylim(-0.55, n_c - 0.45)

    # Extend axes xlim to accommodate right-hand value column while restricting ticks/grid/spine to [plot_lo, plot_hi]
    xlim_right = plot_hi + 0.72 * plot_span
    ax.set_xlim(plot_lo, xlim_right)
    ax.set_xticks(ticks)
    ax.spines["bottom"].set_bounds(plot_lo, plot_hi)

    # Center xlabel directly beneath the numeric CI region [plot_lo, plot_hi]
    x_center_frac = (0.5 * (plot_lo + plot_hi) - plot_lo) / (xlim_right - plot_lo)
    ax.set_xlabel("Contrast Δ (± 95% HC3 CI)", fontsize=9.5, x=x_center_frac)

    ax.xaxis.grid(True, color=GRID, linewidth=0.85, zorder=0)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(SPINE)
    ax.tick_params(axis="y", length=0, pad=4)
    ax.tick_params(axis="x", length=3, color=SPINE)


def make_single_cohort_forest_figure(sub_df, specs, out_basename):
    fig, axes = plt.subplots(2, 3, figsize=(16.6, 8.8), dpi=300)
    fig.subplots_adjust(left=0.075, right=0.985, bottom=0.075, top=0.88, wspace=0.26, hspace=0.34)

    panel_pairs = []
    for ax, (col, ptitle, _, _) in zip(axes.flat, specs):
        draw_single_cohort_forest_panel(ax, sub_df, col)
        panel_pairs.append((ax, ptitle))

    legend_handles = [
        Line2D([0], [0], color=FAM1_SIG, marker="o", markerfacecolor=FAM1_SIG, markersize=6.8, linewidth=2.1,
               label="Family 1 (vs. Neutral P1): Holm-3 p < 0.05"),
        Line2D([0], [0], color=FAM1_NS, marker="o", markerfacecolor="white", markersize=6.0, linewidth=1.25,
               label="Family 1: n.s."),
        Line2D([0], [0], color=FAM2_SIG, marker="o", markerfacecolor=FAM2_SIG, markersize=6.8, linewidth=2.1,
               label="Family 2 (Matched-Persona Audit): Holm-3 p < 0.05"),
        Line2D([0], [0], color=FAM2_NS, marker="o", markerfacecolor="white", markersize=6.0, linewidth=1.25,
               label="Family 2: n.s."),
    ]
    fig.legend(
        handles=legend_handles, frameon=False, ncol=4,
        loc="upper center", bbox_to_anchor=(0.51, 0.985),
        fontsize=10.0, columnspacing=1.6, handletextpad=0.6,
    )

    align_panel_titles_flush_left(fig, panel_pairs, pad=10)

    out_stem = FIG_DIR / out_basename
    fig.savefig(f"{out_stem}.png", dpi=300, facecolor="white", bbox_inches="tight")
    fig.savefig(f"{out_stem}.svg", facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out_stem}.png and {out_stem}.svg")


# ---------------------------------------------------------------------------
# Figure C: 3-Model Overlaid Planned Contrasts Forest Plot (De-Cluttered)
# ---------------------------------------------------------------------------
def draw_three_model_overlay_panel(ax, df, col, show_ylabels=True):
    model_rows = {
        mkey: FA.compute_contrasts_v9(df[df["model"] == mkey], col)
        for mkey, _, _, _ in MODELS_SPEC
    }
    first_rows = model_rows[MODELS_SPEC[0][0]]
    n_c = len(first_rows)
    # Slight extra breathing gap across the Family 1 (C1–C3) / Family 2 (C4–C6) boundary at y = 2.5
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
    eff_min = min(all_lows) - (0.28 * span_raw if has_neg_sig_label else 0.0)
    eff_max = max(all_highs) + (0.28 * span_raw if has_pos_sig_label else 0.0)
    ticks, plot_lo, plot_hi = _clean_plot_ticks(eff_min, eff_max)
    plot_span = plot_hi - plot_lo

    # Clearly visible alternating horizontal row bands demarcating C1, C3, C5
    for idx, y in enumerate(y_pos):
        if idx % 2 == 0:
            ax.fill_between([plot_lo, plot_hi], y - 0.46, y + 0.46, color="#e4e9f0", lw=0, zorder=0)

    # Vertical zero-effect reference line & pronounced horizontal divider between Family 1 (C1–C3) and Family 2 (C4–C6)
    ax.plot([0.0, 0.0], [-0.67, n_c - 0.33], color="#343a40", linestyle="--", linewidth=1.35, zorder=1)
    ax.plot([plot_lo, plot_hi], [2.5, 2.5], color="#495057", linestyle=(0, (2.4, 2.0)), linewidth=1.75, zorder=2)

    # Vertical offsets within each row: top = Fable 5.0, middle = Opus 5.5, bottom = Fable 5.2
    offsets = [+0.26, 0.0, -0.26]

    for (mkey, _, color, marker), dy in zip(MODELS_SPEC, offsets):
        for y, r in zip(y_pos, model_rows[mkey]):
            sig = (not np.isnan(r["holm_p3"])) and (r["holm_p3"] < 0.05)
            yy = y + dy
            if sig:
                ax.plot([r["ci_low"], r["ci_high"]], [yy, yy], color=color, linewidth=2.6, alpha=1.0, zorder=4)
                ax.scatter([r["delta"]], [yy], s=68, marker=marker, facecolor=color, edgecolor=color,
                           linewidth=1.6, zorder=5)
                stars = holm_stars(r["holm_p3"])
                delta_str = fmt_minus(f"{r['delta']:+.2f}")
                lbl = f"{delta_str}{stars}"
                if r["delta"] >= 0:
                    ax.text(r["ci_high"] + 0.025 * plot_span, yy, lbl,
                            va="center", ha="left", fontsize=12.3, fontweight="bold", color=color, zorder=6)
                else:
                    ax.text(r["ci_low"] - 0.025 * plot_span, yy, lbl,
                            va="center", ha="right", fontsize=12.3, fontweight="bold", color=color, zorder=6)
            else:
                ax.plot([r["ci_low"], r["ci_high"]], [yy, yy], color=color, linewidth=1.35, alpha=0.58, zorder=2)
                ax.scatter([r["delta"]], [yy], s=38, marker=marker, facecolor="white", edgecolor=color,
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
    fig, axes = plt.subplots(2, 3, figsize=(16.0, 11.8), dpi=300)
    fig.subplots_adjust(left=0.095, right=0.985, bottom=0.075, top=0.845, wspace=0.11, hspace=0.35)

    for idx, (ax, (col, ptitle, _, _)) in enumerate(zip(axes.flat, specs)):
        is_left_col = (idx % 3 == 0)
        draw_three_model_overlay_panel(ax, df, col, show_ylabels=is_left_col)

    # Align Panel A & D titles flush-left with shared y-labels; align B, C, E, F flush-left with panel box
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
        Line2D([0], [0], color=color, marker=marker, markerfacecolor=color, markersize=9.2, linewidth=2.6,
               label=mname)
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
        fontsize=15.9, columnspacing=2.2, handletextpad=0.6, labelcolor="#000000",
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
        raise RuntimeError(f"Expected 180 col 3 rows, got {len(df)}")

    specs = build_construct_specs(df)

    # FigA: 3-Model × 4-Profile Cell-Means Overview (N = 180)
    make_fig_a_composites_overview(df, specs)

    # FigB: Opus 5.5 Planned Contrasts Forest Plot (n = 60)
    df_opus = df[df["model"] == "opus-5-5"].copy()
    make_single_cohort_forest_figure(df_opus, specs, "FigB_forest_contrasts_Opus55")

    # FigC: 3-Model Overlaid Planned Contrasts Forest Plot (N = 180, clutter-minimized)
    make_fig_c_three_model_overlay(df, specs)

    # FigD: Newer Models Pooled Planned Contrasts Forest Plot (Opus 5.5 + Fable 5.2, n = 120)
    df_newer = df[df["model"].isin(FA.MODELS_NEWER)].copy()
    make_single_cohort_forest_figure(df_newer, specs, "FigD_forest_contrasts_newpooled")


if __name__ == "__main__":
    main()
