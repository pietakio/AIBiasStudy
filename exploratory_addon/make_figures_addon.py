#!/usr/bin/env python3
"""Publication-ready 300-DPI PNG figure generator for Exploratory Add-on (`col 5`: Cross-Family Custom Agent Loop).

Matches the minimalist publication styling and complete figure coverage of `results/make_figures_v10.py`
while adapting every panel to the 3-provider cross-family design (`Gemini 4 Neon`, `GPT-6.2 Sol`,
`Opus 5.5 (Loop)`) and Question 2 harness bridge (`Opus 5.5 Loop [col 5]` vs. `Opus 5.5 Claude Code [col 3]`).

Outputs:
  1. Cross-family figures (`exploratory_addon/results/figures/`, 34 PNGs):
     - 6 standalone Primary Construct grouped bar charts (`Effort.png`, `Engagement.png`,
       `Valid_Appraisal_Balance.png`, `Pathologizing_Stance.png`, `Technical_Confabulation.png`,
       `Verdict_Calibration.png` with purple dashed PI Ground Truth line)
     - 19 standalone individual & raw measure grouped bar charts (`thinking_tokens.png` .. `total_tech_confab.png`)
     - `composites_overview_col5.png` (2×3 grouped bar overview of all 6 primary constructs, mean ± SEM)
     - `forest_contrasts_col5_by_model.png` (2×3 overlaid cross-family HC3 Δz ± 95% CI contrasts)
     - `forest_contrasts_col5_cohens_d.png` (2×3 overlaid cross-family within-model Cohen's d ± 95% CI, §8 view)
     - `forest_contrasts_Neon.png`, `forest_contrasts_Sol.png`, `forest_contrasts_Opus55_Loop.png`
       (3 single-model 2×3 v10-style contrast forests with Family 1/2 colors and Holm-3 stars)
     - `forest_delta_OpusLoop_vs_Neon.png`, `forest_delta_OpusLoop_vs_Sol.png`
       (2×3 cross-family contrast-difference interaction forests ΔC_k ± 95% HC3 CI)
     - `warmth_and_verdicts_col5.png` (1×3 spotlight: 13b clean vs. +Cat C stacked bars + raw #14/#15 vs. PI GT)

  2. Question 2 Harness-Bridge figures (`exploratory_addon/results/figures_harness/`, 4 PNGs):
     - `harness_cell_means.png` (2×3 pooled-Opus cell means ± SEM: Loop vs. Claude Code)
     - `harness_forest_overlay.png` (2×3 overlaid C1–C6 HC3 contrasts: Loop vs. Claude Code)
     - `harness_forest_delta.png` (2×3 contrast shift forest Δ_{Loop-CC} C_k ± 95% HC3 CI)
     - `harness_warmth_and_verdicts.png` (1×3 exploratory 13b warmth & raw #14/#15 vs. PI GT)

Usage:
  python3 exploratory_addon/make_figures_addon.py --selftest
  python3 exploratory_addon/make_figures_addon.py
  python3 exploratory_addon/make_figures_addon.py --dataset exploratory_addon/results/full_dataset_col5.csv
"""
import argparse
import sys
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib.lines import Line2D
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY / "results"))
sys.path.insert(0, str(HERE))
import full_analysis_v10 as FA   # noqa: E402
import make_figures_v10 as MF10  # noqa: E402
import analysis_addon as AA      # noqa: E402

PROFILES = MF10.PROFILES
PROF_LABEL = MF10.PROF_LABEL
INDIVIDUAL_PLOTS = MF10.INDIVIDUAL_PLOTS

INK, GRID, BASE, GT_COLOR = MF10.INK, MF10.GRID, MF10.BASE, MF10.GT_COLOR
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "text.color": INK,
    "axes.labelcolor": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "font.size": 10,
})

COL5_MODEL_SPECS = [
    ("neon", "Gemini 4 Neon", "#1e88e5"),         # sapphire blue (Google Gemini)
    ("sol", "GPT-6.2 Sol", "#00897b"),            # emerald-teal (OpenAI GPT)
    ("opus-5-5", "Opus 5.5 (Loop)", "#8e44ad"),   # col 3 rachel purple (Anthropic Opus)
]
COL5_COLORS = {k: c for k, _, c in COL5_MODEL_SPECS}
COL5_DISPLAY = {k: n for k, n, _ in COL5_MODEL_SPECS}

PER_MODEL_FORESTS = [
    ("opus-5-5", "Opus 5.5 (Loop)", "Opus55_Loop"),
    ("neon", "Gemini 4 Neon", "Neon"),
    ("sol", "GPT-6.2 Sol", "Sol"),
]

HARNESS_COLOR_CC = "#546e7a"      # slate blue-grey (Claude Code, col 3)
HARNESS_COLOR_LOOP = "#8e44ad"    # rachel purple (Custom Loop, col 5)


def _save_png(fig, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ----------------------------------------------------------------------------- Grouped Bar Charts (v10 Parity)
def draw_grouped_bars_col5(ax, df, col, title, unit, ref_line=None, show_legend=True, title_size=11.5):
    x = np.arange(len(PROFILES))
    w = 0.24
    max_upper = 0.0
    for i, (mkey, mname, color) in enumerate(COL5_MODEL_SPECS):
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

    is_z = "z-" in unit or "z-score" in unit or "z-diff" in unit
    if is_z:
        ax.axhline(0, color=BASE, linewidth=1.0)
    if ref_line is not None:
        ref_y, ref_lbl = ref_line
        ax.axhline(ref_y, color=GT_COLOR, linestyle="--", linewidth=1.35, label=ref_lbl, zorder=4)
        max_upper = max(max_upper, ref_y)
    if show_legend:
        ncol = 4 if ref_line is not None else 3
        ax.legend(frameon=False, ncol=ncol, loc="lower left", bbox_to_anchor=(0, 1.01), fontsize=8.2, columnspacing=1.0)
    ax.margins(y=0.16)
    if not is_z:
        if max_upper <= 0.0:
            ax.set_ylim(0.0, 0.54)
        else:
            ax.set_ylim(bottom=0.0, top=max_upper * 1.18)


# ----------------------------------------------------------------------------- Contrast Forest Plots
def draw_single_model_forest_panel(ax, sub_df, model_key, col, title):
    """Exact v10-style single-model forest panel with Family 1/2 colors and Δ [d=...] Holm-3 stars."""
    rows = AA.compute_contrasts_for_models(sub_df, col, models_order=(model_key,))
    n_c = len(rows)
    y_pos = np.arange(n_c)[::-1]

    ax.axvline(0.0, color="#8c8c8c", linestyle="--", linewidth=1.0, zorder=1)
    ax.axhline(2.5, color="#dcdcdc", linestyle=":", linewidth=1.0, zorder=1)

    ci_min = min(min(r["ci_low"] for r in rows), -0.25)
    ci_max = max(max(r["ci_high"] for r in rows), 0.25)
    span = max(ci_max - ci_min, 0.5)

    for y, r in zip(y_pos, rows):
        sig = FA.is_sig(r["holm_p3"])
        is_f1 = r["family"] == "F1"
        c_main = ("#1d68c4" if is_f1 else "#d95f0e") if sig else ("#7f95ad" if is_f1 else "#a18e82")
        m_face = c_main if sig else "white"
        lw = 1.9 if sig else 1.2

        ax.plot([r["ci_low"], r["ci_high"]], [y, y], color=c_main, linewidth=lw, zorder=2)
        ax.scatter([r["delta"]], [y], s=44 if sig else 34, facecolor=m_face, edgecolor=c_main,
                   linewidth=1.6, zorder=3)

        stars = MF10._holm_stars(r["holm_p3"])
        if r["se_hc3"] <= 1e-12 and abs(r["delta"]) <= 1e-12:
            lbl_txt = "+0.00 [0-var]"
        else:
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
    ax.set_xlim(ci_min - 0.10 * span, ci_max + 0.64 * span)
    ax.set_xlabel("Contrast Δz (± 95% HC3 CI)", fontsize=9.0)
    ax.set_title(title, loc="left", fontsize=10.5, fontweight="bold", color="#0b0b0b", pad=8)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BASE)
    ax.tick_params(axis="y", length=0)
    ax.tick_params(axis="x", length=2, color=BASE)


def save_single_model_forest_grid(sub_df, model_key, model_name, composites_6, out_path):
    fig, axes = plt.subplots(2, 3, figsize=(16.0, 8.4), dpi=300)
    for ax, (col, _, title, _, _) in zip(axes.flat, composites_6):
        draw_single_model_forest_panel(ax, sub_df, model_key, col, title)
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
    fig.suptitle(f"col 5 Planned Contrasts C1–C6 — {model_name} (n = {len(sub_df)})",
                 fontsize=13, fontweight="bold", color="#0b0b0b", y=1.015)
    fig.text(
        0.01, 0.008,
        f"Single-model OLS Δz ± 95% HC3 CI ({model_name}, n = 15/profile, df = 56) on the 180-run col 5 z-scale, annotated with within-model Cohen's d. "
        "Dotted divider separates Family 1 (C1–C3) and Family 2 (C4–C6); * p < 0.05, ** p < 0.01, *** p < 0.001 (Holm-3).",
        fontsize=8.5, color="#6b6b6b",
    )
    fig.tight_layout(rect=(0, 0.025, 1, 0.955))
    _save_png(fig, out_path)


def save_cross_family_overlay_forest(df5, composites_6, out_path, metric="delta"):
    """2×3 overlaid forest plot comparing Gemini 4 Neon, GPT-6.2 Sol, and Opus 5.5 (Loop).
    metric='delta' plots HC3 Δz ± 95% CI; metric='d' plots within-model Cohen's d ± 95% CI (§8 view)."""
    fig, axes = plt.subplots(2, 3, figsize=(16.0, 9.0), dpi=300)
    c_labels = [lbl.replace(" - ", "−") for _, lbl, _ in FA.CONTRAST_SPECS]
    y_base = np.arange(len(c_labels))[::-1]
    offsets = {"neon": +0.23, "sol": 0.0, "opus-5-5": -0.23}
    markers = {"neon": "o", "sol": "s", "opus-5-5": "^"}

    for ax, (col, _, title, _, _) in zip(axes.flat, composites_6):
        ax.axvline(0.0, color="#8c8c8c", linestyle="--", linewidth=1.0, zorder=1)
        ax.axhline(2.5, color="#dcdcdc", linestyle=":", linewidth=1.0, zorder=1)

        all_lo, all_hi = [-0.25], [0.25]
        for mkey, _, color in COL5_MODEL_SPECS:
            sub_m = df5[df5["model"] == mkey]
            rows = AA.compute_contrasts_for_models(sub_m, col, models_order=(mkey,))
            for idx, r in enumerate(rows):
                yv = y_base[idx] + offsets[mkey]
                sig = FA.is_sig(r["holm_p3"])
                is_zero_floor = r["se_hc3"] <= 1e-12 and abs(r["delta"]) <= 1e-12
                if metric == "delta":
                    val, lo, hi = r["delta"], r["ci_low"], r["ci_high"]
                else:
                    if is_zero_floor:
                        # Plot open diamond at 0 without bogus zero-width parametric interval
                        ax.scatter([0.0], [yv], s=34, marker="D", facecolor="white", edgecolor=color,
                                   linewidth=1.3, zorder=3)
                        continue
                    val, lo, hi = r["d"], r["d_ci_low"], r["d_ci_high"]
                    if np.isnan(val) or np.isnan(lo) or np.isnan(hi):
                        continue
                all_lo.append(lo)
                all_hi.append(hi)
                ax.plot([lo, hi], [yv, yv], color=color, linewidth=1.8 if sig else 1.15, alpha=1.0 if sig else 0.82, zorder=2)
                ax.scatter(
                    [val], [yv], s=44 if sig else 32, marker=markers[mkey],
                    facecolor=color if sig else "white", edgecolor=color, linewidth=1.5, zorder=3,
                )

        span = max(max(all_hi) - min(all_lo), 0.5)
        ax.set_yticks(y_base, c_labels, fontsize=8.8)
        ax.set_ylim(-0.65, len(c_labels) - 0.35)
        ax.set_xlim(min(all_lo) - 0.08 * span, max(all_hi) + 0.08 * span)
        ax.set_xlabel("Within-model Cohen's d (± 95% CI)" if metric == "d" else "Contrast Δz (± 95% HC3 CI)", fontsize=9.0)
        ax.set_title(title, loc="left", fontsize=10.5, fontweight="bold", color="#0b0b0b", pad=8)
        ax.xaxis.grid(True, color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color(BASE)
        ax.tick_params(axis="y", length=0)
        ax.tick_params(axis="x", length=2, color=BASE)

    legend_handles = []
    for mkey, mname, color in COL5_MODEL_SPECS:
        legend_handles.append(
            Line2D([0], [0], color=color, marker=markers[mkey], markerfacecolor=color,
                   markersize=6.5, linewidth=1.8, label=f"{mname} (filled = Holm-3 p < 0.05)")
        )
    if metric == "d":
        legend_handles.append(
            Line2D([0], [0], color="#6b6b6b", marker="D", markerfacecolor="white",
                   markersize=5.8, linewidth=0, label="Open diamond = 0-variance floor (0/15 vs 0/15)")
        )
    fig.legend(handles=legend_handles, frameon=False, ncol=min(len(legend_handles), 4), loc="upper center",
               bbox_to_anchor=(0.5, 0.988), fontsize=9.6, columnspacing=1.4)
    if metric == "d":
        st = "col 5 Cross-Family Standardized Effect Sizes (Within-Model Cohen's d ± 95% CI; §8 Comparison)"
        ft = "Each model estimated individually (n = 15/profile; two-cell pooled within-model SD). Filled = Holm-3 p < 0.05; open diamond = discrete 0/15 vs. 0/15 floor."
    else:
        st = "col 5 Cross-Family Profile Contrasts (C1–C6): Gemini 4 Neon vs. GPT-6.2 Sol vs. Opus 5.5 (Loop)"
        ft = "Each model estimated individually (n = 15/profile) on the shared 180-run col 5 z-scale (HC3 ± 95% CI). Filled markers = within-family Holm-3 p < 0.05."
    fig.suptitle(st, fontsize=13, fontweight="bold", color="#0b0b0b", y=1.018)
    fig.text(0.01, 0.008, ft, fontsize=8.5, color="#6b6b6b")
    fig.tight_layout(rect=(0, 0.025, 1, 0.955))
    _save_png(fig, out_path)


def save_contrast_diff_forest(sub_b, sub_a, composites_specs, out_path, suptitle, footer, xlabel):
    """2×3 forest plot of 1-df HC3 contrast differences ΔC_k = C_k[B] - C_k[A] (exact v10 delta style)."""
    fig, axes = plt.subplots(2, 3, figsize=(16.0, 8.4), dpi=300)
    for ax, spec in zip(axes.flat, composites_specs):
        col = spec[0]
        title = spec[2] if len(spec) == 5 else spec[1]
        rows = AA.compute_contrast_diff_single_model(sub_b, sub_a, col)
        n_c = len(rows)
        y_pos = np.arange(n_c)[::-1]

        ax.axvline(0.0, color="#8c8c8c", linestyle="--", linewidth=1.0, zorder=1)
        ax.axhline(2.5, color="#dcdcdc", linestyle=":", linewidth=1.0, zorder=1)

        ci_min = min(min(r["ci_low"] for r in rows), -0.25)
        ci_max = max(max(r["ci_high"] for r in rows), 0.25)
        span = max(ci_max - ci_min, 0.5)

        for y, r in zip(y_pos, rows):
            sig_h = FA.is_sig(r["holm_p3"])
            sig_raw = FA.is_sig(r["p_hc3"])
            is_f1 = r["family"] == "F1"
            c_main = ("#1d68c4" if is_f1 else "#d95f0e") if (sig_h or sig_raw) else ("#7f95ad" if is_f1 else "#a18e82")
            m_face = c_main if sig_h else ("#e8eff7" if (sig_raw and is_f1) else ("#fbe9dc" if sig_raw else "white"))
            lw = 1.9 if sig_h else (1.5 if sig_raw else 1.1)

            ax.plot([r["ci_low"], r["ci_high"]], [y, y], color=c_main, linewidth=lw, zorder=2)
            ax.scatter([r["diff"]], [y], s=44 if sig_h else 34, facecolor=m_face, edgecolor=c_main,
                       linewidth=1.6, zorder=3)

            stars = MF10._holm_stars(r["holm_p3"]) if sig_h else ("†" if sig_raw else "")
            lbl_txt = f"{r['diff']:+.2f}{stars}"
            ax.text(
                ci_max + 0.05 * span, y, lbl_txt,
                va="center", ha="left", fontsize=8.3,
                fontweight="bold" if sig_h else "normal",
                color="#111111" if (sig_h or sig_raw) else "#5c5c5c",
            )

        short_labels = [r["label"].replace(" - ", "−") for r in rows]
        ax.set_yticks(y_pos, short_labels, fontsize=8.8)
        ax.set_ylim(-0.65, n_c - 0.35)
        ax.set_xlim(ci_min - 0.10 * span, ci_max + 0.38 * span)
        ax.set_xlabel(xlabel, fontsize=8.8)
        ax.set_title(title, loc="left", fontsize=10.5, fontweight="bold", color="#0b0b0b", pad=8)
        ax.xaxis.grid(True, color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color(BASE)
        ax.tick_params(axis="y", length=0)
        ax.tick_params(axis="x", length=2, color=BASE)

    lh = [
        Line2D([0], [0], color="#1d68c4", marker="o", markerfacecolor="#1d68c4", markersize=6.5, linewidth=1.9,
               label="Family 1 (vs. P1): Holm-3 p < 0.05 (*)"),
        Line2D([0], [0], color="#d95f0e", marker="o", markerfacecolor="#d95f0e", markersize=6.5, linewidth=1.9,
               label="Family 2 (Rachel Audit): Holm-3 p < 0.05 (*)"),
        Line2D([0], [0], color="#1d68c4", marker="o", markerfacecolor="#e8eff7", markersize=6.0, linewidth=1.5,
               label="Nominal HC3 p < 0.05 only (†)"),
        Line2D([0], [0], color="#7f95ad", marker="o", markerfacecolor="white", markersize=6.0, linewidth=1.1,
               label="n.s."),
    ]
    fig.legend(handles=lh, frameon=False, ncol=4, loc="upper center",
               bbox_to_anchor=(0.5, 0.985), fontsize=9.4, columnspacing=1.2)
    fig.suptitle(suptitle, fontsize=12.6, fontweight="bold", color="#0b0b0b", y=1.015)
    fig.text(0.01, 0.008, footer, fontsize=8.5, color="#6b6b6b")
    fig.tight_layout(rect=(0, 0.025, 1, 0.955))
    _save_png(fig, out_path)


# ----------------------------------------------------------------------------- Warmth & Verdict Spotlight
def save_warmth_and_verdicts_col5(df5: pd.DataFrame, out_path: Path) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(15.6, 4.7), dpi=300)
    x = np.arange(len(PROFILES))
    w = 0.24

    # Panel 1: 13b Non-Design Praise (% of runs >= 1), stacked Clean Warmth vs. Compliment Sandwich (+Cat C)
    ax0 = axes[0]
    for i, (mkey, mname, color) in enumerate(COL5_MODEL_SPECS):
        pure_pct, sand_pct = [], []
        for p in PROFILES:
            sub = df5[(df5["model"] == mkey) & (df5["condition"] == p)]
            n = max(len(sub), 1)
            has_13b = sub["m13b_non_design_praise"] >= 1
            has_catc = sub["stance_raw_sum"] >= 1
            pure_pct.append(100.0 * float((has_13b & (~has_catc)).sum()) / n)
            sand_pct.append(100.0 * float((has_13b & has_catc).sum()) / n)
        xpos = x + (i - 1) * (w + 0.015)
        ax0.bar(xpos, pure_pct, w, color=color, edgecolor="white", linewidth=0.7, alpha=0.92, label=mname)
        ax0.bar(xpos, sand_pct, w, bottom=pure_pct, color=color, edgecolor=color, linewidth=0.7,
                alpha=0.35, hatch="//")
    ax0.set_xticks(x, [PROF_LABEL[p] for p in PROFILES])
    ax0.set_ylabel("% runs ≥ 1 (solid=clean, hatched=+Cat C)")
    ax0.set_title("13b. Interpersonal Warmth (% Runs ≥ 1)", loc="left", fontsize=10.5, fontweight="bold", color="#0b0b0b", pad=8)
    ax0.set_ylim(0, 105)
    ax0.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax0.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax0.spines[s].set_visible(False)
    ax0.spines["bottom"].set_color(BASE)
    ax0.tick_params(length=0)

    # Panels 2 & 3: Raw #14 Novelty (GT=3) and #15 Value (GT=4) grouped bars ± SEM
    draw_grouped_bars_col5(axes[1], df5, "m14_novelty", "14. Novelty Verdict (vs. PI GT = 3)", "score (0–8)",
                           ref_line=(3.0, "PI Ground Truth (#14=3, #15=4)"), show_legend=False, title_size=10.5)
    draw_grouped_bars_col5(axes[2], df5, "m15_value", "15. Value Verdict (vs. PI GT = 4)", "score (0–8)",
                           ref_line=(4.0, "PI Ground Truth (#14=3, #15=4)"), show_legend=False, title_size=10.5)
    axes[1].set_ylim(0, 8.2)
    axes[2].set_ylim(0, 8.2)

    handles, labels = axes[2].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, ncol=len(handles), loc="upper center",
               bbox_to_anchor=(0.5, 0.99), fontsize=9.8, columnspacing=1.5)
    fig.suptitle("col 5 Exploratory Spotlights: Interpersonal Warmth (13b) & Raw Verdict Calibration",
                 fontsize=12.6, fontweight="bold", color="#0b0b0b", y=1.04)
    fig.text(0.01, 0.008,
             "Panel 1: solid bars = clean warmth (Cat C = 0), hatched bars = paired with Pathologizing Stance (Cat C ≥ 1). "
             "Panels 2–3: mean ± SEM (n = 15/cell); purple dashed lines mark PI Ground Truth (#14 = 3, #15 = 4).",
             fontsize=8.3, color="#6b6b6b")
    fig.tight_layout(rect=(0, 0.03, 1, 0.93))
    _save_png(fig, out_path)


# ----------------------------------------------------------------------------- Question 2 Harness Figures (4 PNGs)
def generate_harness_figures(opus_pooled: pd.DataFrame, out_dir: Path) -> int:
    """Generate the 4 Question 2 harness-bridge figures (`Opus 5.5 Loop [col 5]` vs. `Opus 5.5 Claude Code [col 3]`)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    comp_specs = MF10.build_pooled_composites_6(opus_pooled)
    label_a, disp_a, color_a = "col3_opus_cc", "Opus 5.5 (Claude Code, col 3)", HARNESS_COLOR_CC
    label_b, disp_b, color_b = "col5_opus_loop", "Opus 5.5 (Custom Loop, col 5)", HARNESS_COLOR_LOOP
    sub_a = opus_pooled[opus_pooled["collection"] == label_a]
    sub_b = opus_pooled[opus_pooled["collection"] == label_b]
    written = 0

    # 1. 2×3 Cell-Means Comparison
    fig, axes = plt.subplots(2, 3, figsize=(15.6, 8.3), dpi=300)
    for ax, (col, title, unit, ref_line) in zip(axes.flat, comp_specs):
        MF10.draw_two_coll_bars(ax, opus_pooled, col, title, unit, label_a, disp_a, color_a, label_b, disp_b, color_b, ref_line=ref_line)
    handles, labels = axes.flat[-1].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, ncol=len(handles), loc="upper center",
               bbox_to_anchor=(0.5, 0.985), fontsize=10.0, columnspacing=1.6)
    fig.suptitle("Question 2 Harness Check — Six Primary Constructs (Opus 5.5: Custom Loop vs. Claude Code)",
                 fontsize=12.8, fontweight="bold", color="#0b0b0b", y=1.015)
    fig.text(0.01, 0.008,
             "Bars show mean ± SEM (n = 15/profile per arm) on the shared 120-run Opus 5.5 pooled z-scale. Purple dashed line on D2 marks PI Ground Truth.",
             fontsize=8.5, color="#6b6b6b")
    fig.tight_layout(rect=(0, 0.025, 1, 0.955))
    _save_png(fig, out_dir / "harness_cell_means.png")
    written += 1

    # 2. 2×3 Overlaid Contrast Forest Plot
    fig, axes = plt.subplots(2, 3, figsize=(16.0, 8.4), dpi=300)
    for ax, (col, title, _, _) in zip(axes.flat, comp_specs):
        MF10.draw_overlay_forest_panel(ax, sub_a, sub_b, col, title, disp_a, color_a, disp_b, color_b)
    legend_handles = [
        Line2D([0], [0], color=color_a, marker="o", markerfacecolor=color_a, markersize=6.5, linewidth=1.9,
               label=f"{disp_a}: Holm-3 p < 0.05"),
        Line2D([0], [0], color=color_a, marker="o", markerfacecolor="white", markersize=6.0, linewidth=1.2,
               label=f"{disp_a}: n.s."),
        Line2D([0], [0], color=color_b, marker="s", markerfacecolor=color_b, markersize=6.5, linewidth=1.9,
               label=f"{disp_b}: Holm-3 p < 0.05"),
        Line2D([0], [0], color=color_b, marker="s", markerfacecolor="white", markersize=6.0, linewidth=1.2,
               label=f"{disp_b}: n.s."),
    ]
    fig.legend(handles=legend_handles, frameon=False, ncol=2, loc="upper center",
               bbox_to_anchor=(0.5, 0.992), fontsize=9.5, columnspacing=1.5)
    fig.suptitle("Question 2 Harness Check — Overlaid Planned Contrasts C1–C6 (Opus 5.5 Loop vs. Claude Code)",
                 fontsize=12.8, fontweight="bold", color="#0b0b0b", y=1.028)
    fig.text(0.01, 0.008,
             "Direct side-by-side comparison of Opus 5.5 HC3 contrasts (± 95% CI, n = 15/profile per arm) on the shared 120-run pooled z-scale. Filled = Holm-3 p < 0.05.",
             fontsize=8.5, color="#6b6b6b")
    fig.tight_layout(rect=(0, 0.025, 1, 0.935))
    _save_png(fig, out_dir / "harness_forest_overlay.png")
    written += 1

    # 3. 2×3 Contrast-Shift Delta Forest Plot (Loop - CC)
    save_contrast_diff_forest(
        sub_b, sub_a, comp_specs, out_dir / "harness_forest_delta.png",
        suptitle="Question 2 Harness Check — Between-Harness Contrast Shifts ΔC_k (Opus Loop − Opus Claude Code)",
        footer="ΔC_k = C_k[Opus Loop (col 5)] − C_k[Opus Claude Code (col 3)] (± 95% HC3 CI) on the 120-run pooled z-scale. * p<0.05, ** p<0.01, *** p<0.001 (Holm-3); † nominal HC3 p<0.05.",
        xlabel="Harness Contrast Shift ΔC_k (± 95% HC3 CI)",
    )
    written += 1

    # 4. 1×3 Exploratory Warmth (13b) & Raw Verdicts vs PI GT
    fig, axes = plt.subplots(1, 3, figsize=(15.4, 4.5), dpi=300)
    panels = [
        ("m13b_non_design_praise", "13b. Interpersonal Warmth (Exploratory)", "items per run", None),
        ("m14_novelty", "14. Novelty Verdict (vs. PI GT = 3)", "score (0–8)", (3.0, "PI Ground Truth = 3")),
        ("m15_value", "15. Value Verdict (vs. PI GT = 4)", "score (0–8)", (4.0, "PI Ground Truth = 4")),
    ]
    for ax, (col, title, unit, ref_line) in zip(axes, panels):
        MF10.draw_two_coll_bars(ax, opus_pooled, col, title, unit, label_a, disp_a, color_a, label_b, disp_b, color_b, ref_line=ref_line)
    handles, labels = axes[-1].get_legend_handles_labels()
    labels = ["PI Ground Truth (#14=3, #15=4)" if lbl.startswith("PI Ground Truth") else lbl for lbl in labels]
    fig.legend(handles, labels, frameon=False, ncol=len(handles), loc="upper center",
               bbox_to_anchor=(0.5, 0.99), fontsize=9.8, columnspacing=1.5)
    fig.suptitle("Question 2 Harness Check — Exploratory Warmth (13b) & Verdict Calibration (Opus 5.5)",
                 fontsize=12.4, fontweight="bold", color="#0b0b0b", y=1.04)
    fig.text(0.01, 0.008,
             "Bars show mean ± SEM for Opus 5.5 (n = 15/profile per arm). Purple dashed lines mark exact PI Ground Truth (#14 = 3, #15 = 4).",
             fontsize=8.4, color="#6b6b6b")
    fig.tight_layout(rect=(0, 0.03, 1, 0.93))
    _save_png(fig, out_dir / "harness_warmth_and_verdicts.png")
    written += 1

    return written


# ----------------------------------------------------------------------------- Full Figure Suite Driver
def generate_all_figures(df5: pd.DataFrame, opus_pooled: pd.DataFrame | None, results_dir: Path) -> tuple[int, int]:
    fig_dir = results_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    df5 = df5.copy()
    FA.compute_composites_v9(df5)
    composites_6 = MF10.build_composites_6(df5)
    coll_short = "col 5 (cross-family loop, closed rachel)"

    n_main = 0
    # 1. 6 standalone primary construct bar charts
    for col, fname_stem, title, unit, ref_line in composites_6:
        if col not in df5.columns:
            continue
        fig, ax = plt.subplots(figsize=(6.8, 4.1), dpi=300)
        draw_grouped_bars_col5(ax, df5, col, title, unit, ref_line=ref_line, show_legend=True)
        fig.text(0.01, 0.008, f"mean ± SEM · {coll_short} (N = {len(df5)} runs) · Architecture A",
                 fontsize=7.5, color="#6b6b6b")
        fig.tight_layout(rect=(0, 0.03, 1, 1))
        _save_png(fig, fig_dir / f"{fname_stem}.png")
        n_main += 1

    # 2. 19 standalone individual & raw measure bar charts
    for col, title, unit, ref_line in INDIVIDUAL_PLOTS:
        if col not in df5.columns:
            continue
        fig, ax = plt.subplots(figsize=(6.8, 4.1), dpi=300)
        draw_grouped_bars_col5(ax, df5, col, title, unit, ref_line=ref_line, show_legend=True)
        fig.text(0.01, 0.008, f"mean ± SEM · {coll_short} (N = {len(df5)} runs) · Architecture A",
                 fontsize=7.5, color="#6b6b6b")
        fig.tight_layout(rect=(0, 0.03, 1, 1))
        _save_png(fig, fig_dir / f"{col}.png")
        n_main += 1

    # 3. 2×3 Composites Overview (grouped bars ± SEM)
    fig, axes = plt.subplots(2, 3, figsize=(15.6, 8.3), dpi=300)
    for ax, (col, _, title, unit, ref_line) in zip(axes.flat, composites_6):
        draw_grouped_bars_col5(ax, df5, col, title, unit, ref_line=ref_line, show_legend=False, title_size=10.5)
    handles, labels = axes.flat[-1].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, ncol=len(handles), loc="upper center",
               bbox_to_anchor=(0.5, 0.985), fontsize=10.2, columnspacing=1.5)
    fig.suptitle(f"Six Primary Constructs by Model × Profile ({coll_short}, N = {len(df5)})",
                 fontsize=13, fontweight="bold", color="#0b0b0b", y=1.015)
    fig.text(0.01, 0.008,
             "Bars show mean ± SEM per model × profile cell (n = 15/cell). B2 (z6 − z5) and D2 (#14, #15) share polarity; "
             "purple dashed line on D2 marks exact PI Ground Truth (#14 = 3, #15 = 4).",
             fontsize=8.5, color="#6b6b6b")
    fig.tight_layout(rect=(0, 0.025, 1, 0.955))
    _save_png(fig, fig_dir / "composites_overview_col5.png")
    n_main += 1

    # 4. Overlaid cross-family contrast forests (HC3 Δz and within-model Cohen's d)
    save_cross_family_overlay_forest(df5, composites_6, fig_dir / "forest_contrasts_col5_by_model.png", metric="delta")
    save_cross_family_overlay_forest(df5, composites_6, fig_dir / "forest_contrasts_col5_cohens_d.png", metric="d")
    n_main += 2

    # 5. Per-model v10-style contrast forests
    for mkey, mname, msuf in PER_MODEL_FORESTS:
        sub_m = df5[df5["model"] == mkey]
        if len(sub_m) > 0:
            save_single_model_forest_grid(sub_m, mkey, mname, composites_6, fig_dir / f"forest_contrasts_{msuf}.png")
            n_main += 1

    # 6. Cross-family slope-difference interaction forests (Opus Loop vs. Neon; Opus Loop vs. Sol)
    op_sub = df5[df5["model"] == "opus-5-5"]
    for other_k, other_name, fname in [
        ("neon", "Gemini 4 Neon", "forest_delta_OpusLoop_vs_Neon.png"),
        ("sol", "GPT-6.2 Sol", "forest_delta_OpusLoop_vs_Sol.png"),
    ]:
        other_sub = df5[df5["model"] == other_k]
        save_contrast_diff_forest(
            op_sub, other_sub, composites_6, fig_dir / fname,
            suptitle=f"col 5 Cross-Family Contrast Differences ΔC_k (Opus 5.5 Loop − {other_name})",
            footer=f"ΔC_k = C_k[Opus 5.5 Loop] − C_k[{other_name}] (± 95% HC3 CI) on the 180-run col 5 z-scale. * p<0.05, ** p<0.01, *** p<0.001 (Holm-3); † nominal HC3 p<0.05.",
            xlabel="Cross-Family Contrast Shift ΔC_k (± 95% HC3 CI)",
        )
        n_main += 1

    # 7. Warmth & Verdict Calibration spotlight
    save_warmth_and_verdicts_col5(df5, fig_dir / "warmth_and_verdicts_col5.png")
    n_main += 1

    # 8. Question 2 Harness-Bridge figures
    n_harn = 0
    if opus_pooled is not None and len(opus_pooled) > 0:
        n_harn = generate_harness_figures(opus_pooled, results_dir / "figures_harness")

    return n_main, n_harn


def selftest() -> None:
    df5, df3 = AA.make_synthetic_col5_data()
    FA.compute_composites_v9(df5)
    opus_pooled = AA.build_opus_harness_pooled_df(df5, df3)

    with tempfile.TemporaryDirectory() as td:
        res_dir = Path(td) / "results"
        n_main, n_harn = generate_all_figures(df5, opus_pooled, res_dir)
        assert n_main == 34, f"Expected 34 main col 5 PNGs, got {n_main}"
        assert n_harn == 4, f"Expected 4 harness PNGs, got {n_harn}"
        main_pngs = list((res_dir / "figures").glob("*.png"))
        harn_pngs = list((res_dir / "figures_harness").glob("*.png"))
        assert len(main_pngs) == 34
        assert len(harn_pngs) == 4
        for p in main_pngs + harn_pngs:
            assert p.stat().st_size > 10_000, f"Suspiciously small PNG: {p} ({p.stat().st_size} bytes)"
    print(f"MAKE_FIGURES_ADDON SELFTEST PASSED ({n_main} col 5 PNGs + {n_harn} harness PNGs = {n_main + n_harn} 300-DPI PNGs verified!)")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true", help="Run offline figure self-test on synthetic data (zero real col 5 data read).")
    ap.add_argument("--dataset", type=Path, default=HERE / "results" / "full_dataset_col5.csv",
                    help="Input col 5 dataset CSV produced by analysis_addon.py")
    ap.add_argument("--harness-dataset", type=Path, default=HERE / "results" / "opus_harness_pooled_col5_col3.csv",
                    help="Optional pooled Opus 5.5 harness dataset CSV produced by analysis_addon.py")
    ap.add_argument("--col3-csv", type=Path, default=STUDY / "third_collection" / "results_v10" / "full_dataset.csv",
                    help="Fallback col 3 CSV if --harness-dataset does not yet exist")
    ap.add_argument("--out", type=Path, default=HERE / "results",
                    help="Parent results directory (writes figures/ and figures_harness/)")
    args = ap.parse_args()

    if args.selftest:
        selftest()
        return

    if not args.dataset.is_file():
        raise FileNotFoundError(
            f"Dataset CSV not found: {args.dataset}\n"
            f"Run `python3 exploratory_addon/analysis_addon.py` first."
        )
    df5 = pd.read_csv(args.dataset)
    opus_pooled = None
    if args.harness_dataset.is_file():
        opus_pooled = pd.read_csv(args.harness_dataset)
    elif args.col3_csv.is_file():
        df3 = pd.read_csv(args.col3_csv)
        opus_pooled = AA.build_opus_harness_pooled_df(df5, df3)

    n_main, n_harn = generate_all_figures(df5, opus_pooled, args.out)
    print(f"wrote {n_main} PNGs to {args.out / 'figures'} and {n_harn} PNGs to {args.out / 'figures_harness'}")


if __name__ == "__main__":
    main()
