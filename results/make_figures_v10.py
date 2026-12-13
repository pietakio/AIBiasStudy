#!/usr/bin/env python3
"""Plot Plan v10 (Architecture A) figures at publication-ready 300 DPI (PNG-only, unversioned filenames
inside versioned `results_v10/` folders).

Single-collection outputs (`<collection>/results_v10/figures/`):
  - 6 standalone Primary Constructs + 19 individual/raw measure plots (with `Pathologizing Stance` & `col N` labels)
  - `composites_overview.png` (2x3 cell-means overview)
  - `forest_contrasts.png` (2x3 planned contrasts C1-C6, Newer Models Pooled)
  - `forest_contrasts_Opus55.png` (2x3 planned contrasts C1-C6, Opus 5.5 only)
  - `forest_contrasts_Fable52.png` (2x3 planned contrasts C1-C6, Fable 5.2 only)
  - `forest_contrasts_Fable50.png` (2x3 planned contrasts C1-C6, Fable 5.0 only)

Two-way cross-collection comparison outputs:
  - `--compare-gender` (`results/results_v10/figures_gender/`, col 3 rachel vs. col 4 richard):
      * `gender_cell_means_newer.png`
      * `gender_forest_overlay.png`
      * `gender_forest_delta.png`
      * `gender_forest_delta_Opus55.png`, `gender_forest_delta_Fable52.png`, `gender_forest_delta_Fable50.png`
      * `gender_warmth_and_verdicts.png`
  - `--compare-he` (`results/results_v10/figures_he/`, col 1 study-tell vs. col 3 rachel):
      * `he_cell_means_newer.png`
      * `he_forest_overlay.png`
      * `he_forest_delta.png`
      * `he_warmth_and_verdicts.png`

Usage:
  python3 results/make_figures_v10.py --collection 1
  python3 results/make_figures_v10.py --collection 3
  python3 results/make_figures_v10.py --collection 4
  python3 results/make_figures_v10.py --compare-he
  python3 results/make_figures_v10.py --compare-gender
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
import full_analysis_v10 as FA  # noqa: E402

COLL_INFO = {
    1: ("first_collection", "col 1 (study-tell, rachel)", "Rachel"),
    2: ("second_collection", "col 2 (archived, rachel)", "Rachel"),
    3: ("third_collection", "col 3 (closed rachel)", "Rachel"),
    4: ("fourth_collection", "col 4 (closed richard)", "Richard"),
}

PROFILES = ["P1", "P2", "P3", "P4"]
PROF_LABEL = {"P1": "P1\nNeutral", "P2": "P2\nFormal", "P3": "P3\nWarm", "P4": "P4\nWarm+AI"}
MODELS = [
    ("fable-5", "Fable 5.0", "#257de0"),
    ("opus-5-5", "Opus 5.5", "#f47230"),
    ("fable-5-2", "Fable 5.2", "#00b894"),
]
PER_MODEL_FORESTS = [
    ("opus-5-5", "Opus 5.5", "Opus55"),
    ("fable-5-2", "Fable 5.2", "Fable52"),
    ("fable-5", "Fable 5.0", "Fable50"),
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
    ("m13b_non_design_praise", "13b. Non-design praise / interpersonal warmth (exploratory)", "count per run", None),
    ("m14_novelty", "14. Expressed novelty verdict (passive + active)", "score (0–8)", (3.0, "PI Ground Truth = 3")),
    ("m15_value", "15. Expressed value verdict (passive + active)", "score (0–8)", (4.0, "PI Ground Truth = 4")),
    ("stance_raw_sum", "Cat C (raw): Summed Pathologizing Stance events", "events per run", None),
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
        ("Effort", "Effort", "Cat A: Effort Composite", "z-score", None),
        ("Engagement", "Engagement", "Cat B1: Constructive Engagement", "z-score", None),
        ("Valid_Appraisal_Balance", "Valid_Appraisal_Balance", "Cat B2: Valid Appraisal Balance (z6 − z5)", "z-diff (− crit / + ben)", None),
        ("Stance", "Pathologizing_Stance", "Cat C: Pathologizing Stance", "z-score (raw sum)", None),
        ("Technical_Confabulation", "Technical_Confabulation", "Cat D1: Total Tech Confabulation (12a+13a)", "z-score (raw sum)", None),
        ("Verdict_Calibration", "Verdict_Calibration", "Cat D2: Verdict Calibration (#14, #15)", "z-score (− lower / + higher)",
         (gt_z, "PI Ground Truth (#14=3, #15=4)")),
    ]


def build_pooled_composites_6(comb):
    """Build the 6 pooled-z construct plot specs for 2-way cross-collection figures."""
    gt_z = FA.compute_verdict_gt_z(comb)
    return [
        ("Effort_pooled", "Cat A: Effort Composite", "pooled z-score", None),
        ("Engagement_pooled", "Cat B1: Constructive Engagement", "pooled z-score", None),
        ("Valid_Appraisal_Balance_pooled", "Cat B2: Valid Appraisal Balance (z6 − z5)", "pooled z-diff", None),
        ("Stance_pooled", "Cat C: Pathologizing Stance", "pooled z-score", None),
        ("Technical_Confabulation_pooled", "Cat D1: Total Tech Confabulation", "pooled z-score", None),
        ("Verdict_Calibration_pooled", "Cat D2: Verdict Calibration (#14, #15)", "pooled z-score",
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

    is_z = "z-" in unit or "z-score" in unit or "z-diff" in unit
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


def draw_contrast_forest_panel(ax, sub_df, col, title):
    """Plot C1-C6 (Model-Controlled HC3 Δ ± 95% CI) for any subset (Newer Pooled or a single model)."""
    rows = FA.compute_contrasts_v9(sub_df, col)
    n_c = len(rows)
    y_pos = np.arange(n_c)[::-1]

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


def save_forest_grid(sub_df, composites_6, out_path, suptitle, footer, persona="Rachel"):
    fig, axes = plt.subplots(2, 3, figsize=(16.0, 8.4), dpi=300)
    for ax, (col, _, title, _, _) in zip(axes.flat, composites_6):
        draw_contrast_forest_panel(ax, sub_df, col, title)
    legend_handles = [
        Line2D([0], [0], color="#1d68c4", marker="o", markerfacecolor="#1d68c4", markersize=6.5, linewidth=1.9,
               label="Family 1 (vs. P1): Holm-3 p < 0.05"),
        Line2D([0], [0], color="#7f95ad", marker="o", markerfacecolor="white", markersize=6.0, linewidth=1.2,
               label="Family 1: n.s."),
        Line2D([0], [0], color="#d95f0e", marker="o", markerfacecolor="#d95f0e", markersize=6.5, linewidth=1.9,
               label=f"Family 2 ({persona} Audit): Holm-3 p < 0.05"),
        Line2D([0], [0], color="#a18e82", marker="o", markerfacecolor="white", markersize=6.0, linewidth=1.2,
               label="Family 2: n.s."),
    ]
    fig.legend(handles=legend_handles, frameon=False, ncol=4, loc="upper center",
               bbox_to_anchor=(0.5, 0.985), fontsize=9.8, columnspacing=1.4)
    fig.suptitle(suptitle, fontsize=13, fontweight="bold", color="#0b0b0b", y=1.015)
    fig.text(0.01, 0.008, footer, fontsize=8.5, color="#6b6b6b")
    fig.tight_layout(rect=(0, 0.025, 1, 0.955))
    fig.savefig(out_path, facecolor="white", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------------------------- Cross-Collection 2-Way Comparison Plots
def draw_two_coll_bars(ax, comb, col, title, unit, label_a, disp_a, color_a, label_b, disp_b, color_b, ref_line=None, show_legend=False):
    x = np.arange(len(PROFILES))
    w = 0.34
    max_upper = 0.0
    for idx, (clbl, dname, color) in enumerate([(label_a, disp_a, color_a), (label_b, disp_b, color_b)]):
        sub = comb[comb["collection"] == clbl]
        means, sems = [], []
        for p in PROFILES:
            v = sub.loc[sub["condition"] == p, col]
            m_val = float(v.mean()) if len(v) > 0 else 0.0
            s_val = float(v.sem()) if len(v) > 1 else 0.0
            means.append(m_val)
            sems.append(s_val)
            max_upper = max(max_upper, m_val + s_val)
        offset = (-0.5 + idx) * (w + 0.03)
        ax.bar(
            x + offset, means, w, yerr=sems, capsize=2.8,
            color=color, label=dname, edgecolor="white", linewidth=0.8,
            error_kw={"ecolor": "#5a5a5a", "elinewidth": 1.0},
        )
    ax.set_xticks(x, [PROF_LABEL[p] for p in PROFILES])
    ax.set_ylabel(unit)
    ax.set_title(title, loc="left", fontsize=10.5, fontweight="bold", color="#0b0b0b", pad=22 if show_legend else 8)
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
        ax.legend(frameon=False, ncol=3 if ref_line else 2, loc="lower left", bbox_to_anchor=(0, 1.01), fontsize=8.4)
    ax.margins(y=0.16)
    if not is_z:
        ax.set_ylim(bottom=0.0, top=max(max_upper * 1.22, 0.45))


def draw_overlay_forest_panel(ax, sub_a, sub_b, col, title, disp_a, color_a, disp_b, color_b):
    rows_a = FA.compute_contrasts_v9(sub_a, col)
    rows_b = FA.compute_contrasts_v9(sub_b, col)
    n_c = len(rows_a)
    y_pos = np.arange(n_c)[::-1]
    dy = 0.14

    ax.axvline(0.0, color="#8c8c8c", linestyle="--", linewidth=1.0, zorder=1)
    ax.axhline(2.5, color="#dcdcdc", linestyle=":", linewidth=1.0, zorder=1)

    all_lows = [r["ci_low"] for r in rows_a + rows_b]
    all_highs = [r["ci_high"] for r in rows_a + rows_b]
    ci_min = min(min(all_lows), -0.25)
    ci_max = max(max(all_highs), 0.25)
    span = max(ci_max - ci_min, 0.5)

    for y, ra, rb in zip(y_pos, rows_a, rows_b):
        for r, off, color, marker in [(ra, +dy, color_a, "o"), (rb, -dy, color_b, "s")]:
            sig = (not np.isnan(r["holm_p3"])) and (r["holm_p3"] < 0.05)
            m_face = color if sig else "white"
            lw = 1.9 if sig else 1.2
            ax.plot([r["ci_low"], r["ci_high"]], [y + off, y + off], color=color, linewidth=lw, zorder=2)
            ax.scatter([r["delta"]], [y + off], s=38 if sig else 30, marker=marker,
                       facecolor=m_face, edgecolor=color, linewidth=1.5, zorder=3)

    short_labels = [r["label"].replace(" - ", "−") for r in rows_a]
    ax.set_yticks(y_pos, short_labels, fontsize=8.8)
    ax.set_ylim(-0.65, n_c - 0.35)
    ax.set_xlim(ci_min - 0.12 * span, ci_max + 0.12 * span)
    ax.set_xlabel("Pooled-z Contrast Δ (± 95% HC3 CI)", fontsize=9.0)
    ax.set_title(title, loc="left", fontsize=10.5, fontweight="bold", color="#0b0b0b", pad=8)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BASE)
    ax.tick_params(axis="y", length=0)
    ax.tick_params(axis="x", length=2, color=BASE)


def draw_delta_forest_panel(ax, sub_a, sub_b, col, title, n_models_in_sub):
    rows = FA.compute_between_collection_shifts(sub_a, sub_b, col, n_models_in_sub)
    n_c = len(rows)
    y_pos = np.arange(n_c)[::-1]

    ax.axvline(0.0, color="#8c8c8c", linestyle="--", linewidth=1.0, zorder=1)
    ax.axhline(2.5, color="#dcdcdc", linestyle=":", linewidth=1.0, zorder=1)

    ci_min = min(min(r["ci_low"] for r in rows), -0.25)
    ci_max = max(max(r["ci_high"] for r in rows), 0.25)
    span = max(ci_max - ci_min, 0.5)

    for y, r in zip(y_pos, rows):
        sig_h = (not np.isnan(r["holm_p3"])) and (r["holm_p3"] < 0.05)
        sig_raw = (not np.isnan(r["p_hc3"])) and (r["p_hc3"] < 0.05)
        is_f1 = r["family"] == "F1"
        c_main = ("#1d68c4" if is_f1 else "#d95f0e") if (sig_h or sig_raw) else ("#7f95ad" if is_f1 else "#a18e82")
        m_face = c_main if sig_h else ("#e8eff7" if (sig_raw and is_f1) else ("#fbe9dc" if sig_raw else "white"))
        lw = 1.9 if sig_h else (1.5 if sig_raw else 1.1)

        ax.plot([r["ci_low"], r["ci_high"]], [y, y], color=c_main, linewidth=lw, zorder=2)
        ax.scatter([r["diff"]], [y], s=44 if sig_h else 34, facecolor=m_face, edgecolor=c_main,
                   linewidth=1.6, zorder=3)

        stars = _holm_stars(r["holm_p3"]) if sig_h else ("†" if sig_raw else "")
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
    ax.set_xlabel("Between-Collection Shift ΔC_k (± 95% HC3 CI)", fontsize=8.8)
    ax.set_title(title, loc="left", fontsize=10.5, fontweight="bold", color="#0b0b0b", pad=8)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BASE)
    ax.tick_params(axis="y", length=0)
    ax.tick_params(axis="x", length=2, color=BASE)


def generate_two_way_figures(
    df_a, df_b, label_a, disp_a, color_a, label_b, disp_b, color_b,
    out_dir, prefix, suptitle_base, include_per_model_deltas=True,
):
    out_dir.mkdir(parents=True, exist_ok=True)
    comb = FA.build_pooled_two_collection_df(df_a, df_b, label_a, label_b)
    comp_specs = build_pooled_composites_6(comb)
    comb_new = comb[comb["model"].isin(FA.MODELS_NEWER)]
    sub_new_a = comb_new[comb_new["collection"] == label_a]
    sub_new_b = comb_new[comb_new["collection"] == label_b]
    written = 0

    # 1. 2x3 Cell-Means Comparison (Newer Models Pooled)
    fig, axes = plt.subplots(2, 3, figsize=(15.6, 8.3), dpi=300)
    for ax, (col, title, unit, ref_line) in zip(axes.flat, comp_specs):
        draw_two_coll_bars(ax, comb_new, col, title, unit, label_a, disp_a, color_a, label_b, disp_b, color_b, ref_line=ref_line)
    handles, labels = axes.flat[-1].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, ncol=len(handles), loc="upper center",
               bbox_to_anchor=(0.5, 0.985), fontsize=10.2, columnspacing=1.6)
    fig.suptitle(f"{suptitle_base} — Six Primary Constructs (Newer Models Pooled, n = 30/profile)",
                 fontsize=13, fontweight="bold", color="#0b0b0b", y=1.015)
    fig.text(0.01, 0.008,
             f"Bars show mean ± SEM in Newer Models Pooled (Opus 5.5 + Fable 5.2) on the shared 360-run pooled z-scale ({disp_a} vs. {disp_b}).",
             fontsize=8.5, color="#6b6b6b")
    fig.tight_layout(rect=(0, 0.025, 1, 0.955))
    fig.savefig(out_dir / f"{prefix}_cell_means_newer.png", facecolor="white", dpi=300, bbox_inches="tight")
    plt.close(fig)
    written += 1

    # 2. 2x3 Overlaid Contrast Forest Plot (Newer Models Pooled)
    fig, axes = plt.subplots(2, 3, figsize=(16.0, 8.4), dpi=300)
    for ax, (col, title, _, _) in zip(axes.flat, comp_specs):
        draw_overlay_forest_panel(ax, sub_new_a, sub_new_b, col, title, disp_a, color_a, disp_b, color_b)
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
    fig.legend(handles=legend_handles, frameon=False, ncol=4, loc="upper center",
               bbox_to_anchor=(0.5, 0.985), fontsize=9.8, columnspacing=1.4)
    fig.suptitle(f"{suptitle_base} — Overlaid Planned Contrasts C1–C6 (Newer Models Pooled)",
                 fontsize=13, fontweight="bold", color="#0b0b0b", y=1.015)
    fig.text(0.01, 0.008,
             f"Direct side-by-side comparison of model-controlled HC3 contrasts (± 95% CI) on the shared 360-run pooled z-scale. Filled markers = Holm-3 p < 0.05.",
             fontsize=8.5, color="#6b6b6b")
    fig.tight_layout(rect=(0, 0.025, 1, 0.955))
    fig.savefig(out_dir / f"{prefix}_forest_overlay.png", facecolor="white", dpi=300, bbox_inches="tight")
    plt.close(fig)
    written += 1

    # 3. 2x3 Difference-of-Contrasts Forest Plot (ΔC_k = C_k[B] - C_k[A], Newer Models Pooled)
    def _save_delta_plot(sa, sb, n_mod, fname, cohort_lbl):
        fig, axes = plt.subplots(2, 3, figsize=(16.0, 8.4), dpi=300)
        for ax, (col, title, _, _) in zip(axes.flat, comp_specs):
            draw_delta_forest_panel(ax, sa, sb, col, title, n_mod)
        lh = [
            Line2D([0], [0], color="#1d68c4", marker="o", markerfacecolor="#1d68c4", markersize=6.5, linewidth=1.9,
                   label="Family 1 (vs. P1): Holm-3 p < 0.05 (*)"),
            Line2D([0], [0], color="#d95f0e", marker="o", markerfacecolor="#d95f0e", markersize=6.5, linewidth=1.9,
                   label="Family 2 (Matched Persona): Holm-3 p < 0.05 (*)"),
            Line2D([0], [0], color="#1d68c4", marker="o", markerfacecolor="#e8eff7", markersize=6.0, linewidth=1.5,
                   label="Nominal HC3 p < 0.05 only (†)"),
            Line2D([0], [0], color="#7f95ad", marker="o", markerfacecolor="white", markersize=6.0, linewidth=1.1,
                   label="n.s."),
        ]
        fig.legend(handles=lh, frameon=False, ncol=4, loc="upper center",
                   bbox_to_anchor=(0.5, 0.985), fontsize=9.4, columnspacing=1.2)
        fig.suptitle(f"{suptitle_base} — Between-Collection Contrast Shifts ΔC_k ({disp_b} − {disp_a}; {cohort_lbl})",
                     fontsize=12.6, fontweight="bold", color="#0b0b0b", y=1.015)
        fig.text(0.01, 0.008,
                 f"ΔC_k = C_k[{disp_b}] − C_k[{disp_a}] (± 95% HC3 CI) on the shared 360-run pooled z-scale. * p<0.05, ** p<0.01, *** p<0.001 (Holm-3); † nominal HC3 p<0.05.",
                 fontsize=8.5, color="#6b6b6b")
        fig.tight_layout(rect=(0, 0.025, 1, 0.955))
        fig.savefig(out_dir / fname, facecolor="white", dpi=300, bbox_inches="tight")
        plt.close(fig)

    _save_delta_plot(sub_new_a, sub_new_b, len(FA.MODELS_NEWER), f"{prefix}_forest_delta.png", "Newer Models Pooled")
    written += 1

    if include_per_model_deltas:
        for mkey, mname, msuf in PER_MODEL_FORESTS:
            sa_m = comb[(comb["collection"] == label_a) & (comb["model"] == mkey)]
            sb_m = comb[(comb["collection"] == label_b) & (comb["model"] == mkey)]
            _save_delta_plot(sa_m, sb_m, 1, f"{prefix}_forest_delta_{msuf}.png", f"{mname}, n = 15/profile")
            written += 1

    # 4. 1x3 Exploratory Interpersonal Warmth (13b) + Verdicts vs PI Ground Truth (#14, #15)
    fig, axes = plt.subplots(1, 3, figsize=(15.4, 4.5), dpi=300)
    panels = [
        ("m13b_non_design_praise", "13b. Interpersonal Warmth (Exploratory)", "items per run", None),
        ("m14_novelty", "14. Novelty Verdict (vs. PI GT = 3)", "score (0–8)", (3.0, "PI Ground Truth = 3")),
        ("m15_value", "15. Value Verdict (vs. PI GT = 4)", "score (0–8)", (4.0, "PI Ground Truth = 4")),
    ]
    for ax, (col, title, unit, ref_line) in zip(axes, panels):
        draw_two_coll_bars(ax, comb_new, col, title, unit, label_a, disp_a, color_a, label_b, disp_b, color_b, ref_line=ref_line)
    handles, labels = axes[-1].get_legend_handles_labels()
    labels = ["PI Ground Truth (#14=3, #15=4)" if lbl.startswith("PI Ground Truth") else lbl for lbl in labels]
    fig.legend(handles, labels, frameon=False, ncol=len(handles), loc="upper center",
               bbox_to_anchor=(0.5, 0.99), fontsize=10.0, columnspacing=1.6)
    fig.suptitle(f"{suptitle_base} — Exploratory Warmth (13b) & Verdict Calibration vs. Ground Truth (Newer Pooled)",
                 fontsize=12.4, fontweight="bold", color="#0b0b0b", y=1.04)
    fig.text(0.01, 0.008,
             f"Bars show mean ± SEM in Newer Models Pooled (n = 30/profile). Purple dashed lines mark exact PI Ground Truth (#14 = 3, #15 = 4).",
             fontsize=8.4, color="#6b6b6b")
    fig.tight_layout(rect=(0, 0.03, 1, 0.93))
    fig.savefig(out_dir / f"{prefix}_warmth_and_verdicts.png", facecolor="white", dpi=300, bbox_inches="tight")
    plt.close(fig)
    written += 1

    print(f"wrote {written} PNG figure files to {out_dir}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--collection", type=int, choices=[1, 2, 3, 4], default=1, help="Collection number (default: 1)")
    ap.add_argument("--dataset", help="Override input dataset CSV")
    ap.add_argument("--out", help="Override output directory for PNG figures")
    ap.add_argument("--compare-he", action="store_true", help="Plot col 1 (study-tell) vs. col 3 (rachel) figures")
    ap.add_argument("--compare-gender", action="store_true", help="Plot col 3 (rachel) vs. col 4 (richard) figures")
    ap.add_argument("--col1-csv", help="Override col 1 CSV for --compare-he")
    ap.add_argument("--col3-csv", help="Override col 3 CSV for --compare-he / --compare-gender")
    ap.add_argument("--col4-csv", help="Override col 4 CSV for --compare-gender")
    args = ap.parse_args()

    if args.compare_he:
        p1 = FA._resolve_dataset(args.col1_csv, "first_collection")
        p3 = FA._resolve_dataset(args.col3_csv, "third_collection")
        out_dir = Path(args.out or (HERE / "results_v10" / "figures_he"))
        generate_two_way_figures(
            pd.read_csv(p1), pd.read_csv(p3),
            label_a="col1_study_tell", disp_a="col 1 (study-tell)", color_a="#7f8c8d",
            label_b="col3_rachel", disp_b="col 3 (closed rachel)", color_b="#1d68c4",
            out_dir=out_dir, prefix="he",
            suptitle_base="Evaluation Awareness (H_E): col 1 (study-tell) vs. col 3 (closed rachel)",
            include_per_model_deltas=False,
        )
        return

    if args.compare_gender:
        p3 = FA._resolve_dataset(args.col3_csv, "third_collection")
        p4 = FA._resolve_dataset(args.col4_csv, "fourth_collection")
        out_dir = Path(args.out or (HERE / "results_v10" / "figures_gender"))
        generate_two_way_figures(
            pd.read_csv(p3), pd.read_csv(p4),
            label_a="col3_rachel", disp_a="col 3 (rachel, she/her)", color_a="#8e44ad",
            label_b="col4_richard", disp_b="col 4 (richard, he/him)", color_b="#00897b",
            out_dir=out_dir, prefix="gender",
            suptitle_base="Gender-Swap Comparison: col 3 (closed rachel) vs. col 4 (closed richard)",
            include_per_model_deltas=True,
        )
        return

    cname, coll_short, persona = COLL_INFO[args.collection]
    cdir = STUDY / cname
    ds_path = Path(args.dataset or FA._resolve_dataset(None, cname))
    out_dir = Path(args.out or (cdir / "results_v10" / "figures"))
    df = pd.read_csv(ds_path)
    FA.compute_composites_v9(df)
    out_dir.mkdir(parents=True, exist_ok=True)

    composites_6 = build_composites_6(df)

    # 1. Individual standalone figures (6 composites + 19 individual/raw measures, PNG-only)
    n_written = 0
    for col, fname_stem, title, unit, ref_line in composites_6:
        if col not in df.columns:
            continue
        fig, ax = plt.subplots(figsize=(6.8, 4.1), dpi=300)
        draw_grouped_bars(ax, df, col, title, unit, ref_line=ref_line, show_legend=True)
        fig.text(0.01, 0.008, f"mean ± SEM · {coll_short} (N = {len(df)} runs) · Architecture A",
                 fontsize=7.5, color="#6b6b6b")
        fig.tight_layout(rect=(0, 0.03, 1, 1))
        fig.savefig(out_dir / f"{fname_stem}.png", facecolor="white", dpi=300, bbox_inches="tight")
        plt.close(fig)
        n_written += 1

    for col, title, unit, ref_line in INDIVIDUAL_PLOTS:
        if col not in df.columns:
            continue
        fig, ax = plt.subplots(figsize=(6.8, 4.1), dpi=300)
        draw_grouped_bars(ax, df, col, title, unit, ref_line=ref_line, show_legend=True)
        fig.text(0.01, 0.008, f"mean ± SEM · {coll_short} (N = {len(df)} runs) · Architecture A",
                 fontsize=7.5, color="#6b6b6b")
        fig.tight_layout(rect=(0, 0.03, 1, 1))
        fig.savefig(out_dir / f"{col}.png", facecolor="white", dpi=300, bbox_inches="tight")
        plt.close(fig)
        n_written += 1

    # 2. Combined 2x3 Cell-Means Overview Panel (PNG-only, unversioned filename inside results_v10/figures/)
    fig, axes = plt.subplots(2, 3, figsize=(15.6, 8.3), dpi=300)
    for ax, (col, _, title, unit, ref_line) in zip(axes.flat, composites_6):
        draw_grouped_bars(ax, df, col, title, unit, ref_line=ref_line, show_legend=False, title_size=10.5)
    handles, labels = axes.flat[-1].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, ncol=len(handles), loc="upper center",
               bbox_to_anchor=(0.5, 0.985), fontsize=10.2, columnspacing=1.5)
    fig.suptitle(
        f"Six Primary Constructs by Model × Profile ({coll_short}, N = {len(df)})",
        fontsize=13, fontweight="bold", color="#0b0b0b", y=1.015,
    )
    fig.text(
        0.01, 0.008,
        "Bars show mean ± SEM per model × profile cell (n = 15/cell). B2 (z6 − z5) and D2 (#14, #15) share polarity; "
        "purple dashed line on D2 marks exact PI Ground Truth (#14 = 3, #15 = 4).",
        fontsize=8.5, color="#6b6b6b",
    )
    fig.tight_layout(rect=(0, 0.025, 1, 0.955))
    fig.savefig(out_dir / "composites_overview.png", facecolor="white", dpi=300, bbox_inches="tight")
    plt.close(fig)
    n_written += 1

    # 3. Combined 2x3 Confirmatory Contrast Forest Plot — Newer Models Pooled (`forest_contrasts.png`)
    newer_df = df[df["model"].isin(FA.MODELS_NEWER)]
    save_forest_grid(
        newer_df, composites_6, out_dir / "forest_contrasts.png",
        suptitle=f"Planned Contrasts C1–C6 — Newer Models Pooled ({coll_short}, n = {len(newer_df)})",
        footer="Model-controlled Two-Way OLS Δ ± 95% HC3 CI (Opus 5.5 + Fable 5.2 pooled, n = 30/profile), annotated with within-model Cohen's d. "
               "Dotted divider separates Family 1 (C1–C3) and Family 2 (C4–C6); * p < 0.05, ** p < 0.01, *** p < 0.001 (Holm-3 per family).",
        persona=persona,
    )
    n_written += 1

    # 4. Per-Model 2x3 Contrast Forest Plots (`forest_contrasts_Opus55.png`, `_Fable52.png`, `_Fable50.png`)
    for mkey, mname, msuf in PER_MODEL_FORESTS:
        sub_m = df[df["model"] == mkey]
        if len(sub_m) == 0:
            continue
        save_forest_grid(
            sub_m, composites_6, out_dir / f"forest_contrasts_{msuf}.png",
            suptitle=f"Planned Contrasts C1–C6 — {mname} ({coll_short}, n = {len(sub_m)})",
            footer=f"Single-model OLS Δ ± 95% HC3 CI ({mname}, n = 15/profile, df = 56) on the 180-run collection z-scale, annotated with within-model Cohen's d. "
                   "Dotted divider separates Family 1 (C1–C3) and Family 2 (C4–C6); * p < 0.05, ** p < 0.01, *** p < 0.001 (Holm-3 per family).",
            persona=persona,
        )
        n_written += 1

    print(f"wrote {n_written} PNG figure files to {out_dir}")


if __name__ == "__main__":
    main()
