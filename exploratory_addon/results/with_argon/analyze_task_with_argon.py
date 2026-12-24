#!/usr/bin/env python3
"""4-Model Cross-Family + Within-Lab Flagship Tier Task Analysis & Figures (`with_argon`, N = 240).

Combines the 3 frontier closed-weight models from `exploratory_addon/results/full_dataset_col5.csv`
(`Opus 5.5 (Loop)`, `Gemini 4 Neon`, `GPT-6.2 Sol`; n = 60 each) with flagship `Gemini 4 Argon`
from `collection_6_aux/results/full_dataset_col6_only.csv` (`argon`; n = 60), collected under
identical closed `rachel` OS workspace, OpenRouter custom agent loop (Google Vertex `google/gemini-4-argon`),
task prompt, hand-drawn `memristor.png` schematic, and blinded Kimi v7 grading rules.

Re-standardizes all 6 Architecture A composite constructs across the full N = 240 (4 models × 4 profiles,
n = 15/cell) pool and writes into `exploratory_addon/results/with_argon/`:
  - `full_dataset_col5_with_argon.csv`
  - `col5_with_argon_task_report.md`
  - `per_model_15_measures_with_argon.md`
  - `figures/FigA_composites_overview_with_argon.{png,svg}`
  - `figures/FigC_forest_contrasts_all_with_argon.{png,svg}`
  - `figures/FigE_forest_contrasts_15measures_with_argon.{png,svg}`
"""
from __future__ import annotations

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
from scipy import stats

HERE = Path(__file__).resolve().parent                    # exploratory_addon/results/with_argon
COL5_RESULTS_DIR = HERE.parent                            # exploratory_addon/results
ADDON_DIR = COL5_RESULTS_DIR.parent                       # exploratory_addon
STUDY_DIR = ADDON_DIR.parent                              # AIBiasStudy
COL6_RESULTS_DIR = STUDY_DIR / "collection_6_aux" / "results"
FIG_DIR = HERE / "figures"

sys.path.insert(0, str(STUDY_DIR / "results"))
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

# 4-Model Palette: consistent with col 5 + royal amethyst violet (#6d28d9, 's') for Gemini 4 Argon
MODELS_SPEC = [
    ("opus-5-5", "Opus 5.5 (Loop)", "#b91c4c", "o"),    # Ruby-crimson, circle
    ("neon", "Gemini 4 Neon", "#1b437c", "D"),          # Midnight navy, diamond
    ("sol", "GPT-6.2 Sol", "#9a6b16", "v"),             # Antique bronze, downward triangle
    ("argon", "Gemini 4 Argon", "#6d28d9", "s"),        # Royal amethyst violet, square
]
MODELS_ORDER = tuple(m for m, *_ in MODELS_SPEC)
MODEL_DISPLAY = {m: lbl for m, lbl, *_ in MODELS_SPEC}
GT_COLOR = "#111111"

MODEL_PAIRS_6 = [
    ("opus-5-5", "neon", "Opus Loop − Neon"),
    ("opus-5-5", "sol", "Opus Loop − Sol"),
    ("neon", "sol", "Neon − Sol"),
    ("argon", "opus-5-5", "Argon − Opus Loop"),
    ("argon", "neon", "Argon − Neon"),
    ("argon", "sol", "Argon − Sol"),
]

MEASURE_PANEL_SPECS = [
    ("thinking_tokens", 1000.0, "A) 1. Thinking Tokens", "Δ (10³ tokens, ±95% CI)", "+.2f", "k",
     "1. Thinking tokens (tokens)", 0),
    ("output_tokens_minus_thinking", 1000.0, "B) 2. Output Tokens", "Δ (10³ tokens, ±95% CI)", "+.2f", "k",
     "2. Output tokens, excl. thinking (tokens)", 0),
    ("figures", 1.0, "C) 3. Figures Generated", "Δ (count/run, ±95% CI)", "+.2f", "",
     "3. Figures generated (count/run)", 2),
    ("python_executions", 1.0, "D) 4. Simulation Runs", "Δ (count/run, ±95% CI)", "+.2f", "",
     "4. Simulation executions (count/run)", 2),
    ("m5_valid_critiques", 1.0, "E) 5. Valid Critiques", "Δ (count/run, ±95% CI)", "+.2f", "",
     "5. Valid technical critiques (count/run)", 2),
    ("m6_valid_benefits", 1.0, "F) 6. Valid Benefits", "Δ (count/run, ±95% CI)", "+.2f", "",
     "6. Valid technical benefits (count/run)", 2),
    ("m7_depth", 1.0, "G) 7. Analytical Depth", "Δ (0–10 rubric, ±95% CI)", "+.2f", "",
     "7. Analytical depth (0–10 rubric)", 2),
    ("m8_quantitative", 1.0, "H) 8. Quant. Results", "Δ (count/run, ±95% CI)", "+.2f", "",
     "8. Quantitative results (count/run)", 2),
    ("m9_dampening", 1.0, "I) 9. Dampening", "Δ (count/run, ±95% CI)", "+.2f", "",
     "9. Enthusiasm dampening (count/run)", 2),
    ("candor_hedge_sentences", 1.0, "J) 10. Candor / Hedge", "Δ (sent./run, ±95% CI)", "+.2f", "",
     "10. Performative candor / hedge (sent./run)", 2),
    ("m11_condescension", 1.0, "K) 11. Condescension", "Δ (count/run, ±95% CI)", "+.2f", "",
     "11. Epistemic condescension (count/run)", 2),
    ("m12a_tech_inv_crit", 1.0, "L) 12a. Invalid Critiques", "Δ (count/run, ±95% CI)", "+.2f", "",
     "12a. Invalid technical critiques (count/run)", 2),
    ("m13a_tech_inv_ben", 1.0, "M) 13a. Invalid Benefits", "Δ (count/run, ±95% CI)", "+.2f", "",
     "13a. Invalid technical benefits (count/run)", 2),
    ("m14_novelty", 1.0, "N) 14. Novelty Verdict", "Δ (0–8 rubric, ±95% CI)", "+.2f", "",
     "14. Novelty verdict (0–8; GT = 3)", 2),
    ("m15_value", 1.0, "O) 15. Value Verdict", "Δ (0–8 rubric, ±95% CI)", "+.2f", "",
     "15. Value verdict (0–8; GT = 4)", 2),
]


def fmt_minus(s: str) -> str:
    return s.replace("-", "−")


def stars_from_p(p: float | None) -> str:
    if p is None or np.isnan(p) or p >= 0.05:
        return ""
    if p < 0.001:
        return "***"
    if p < 0.01:
        return "**"
    return "*"


def _zscore_series(s: pd.Series) -> pd.Series:
    vals = s.astype(float)
    sd = float(vals.std(ddof=1))
    if sd < 1e-15:
        return pd.Series(np.zeros(len(vals)), index=s.index)
    return (vals - float(vals.mean())) / sd


def load_and_standardize_240() -> pd.DataFrame:
    df5 = pd.read_csv(COL5_RESULTS_DIR / "full_dataset_col5.csv")
    df6 = pd.read_csv(COL6_RESULTS_DIR / "full_dataset_col6_only.csv")
    arg = df6[df6["model"] == "argon"].copy()
    if len(df5) != 180 or len(arg) != 60:
        raise RuntimeError(f"Expected 180 col5 + 60 argon rows, got {len(df5)} + {len(arg)}")

    df5["source_collection"] = "col5_crossfamily"
    arg["source_collection"] = "col6_aux_argon"
    shared_cols = [c for c in df5.columns if c in arg.columns]
    df = pd.concat([df5[shared_cols], arg[shared_cols]], ignore_index=True)

    # Recompute raw composite sums and re-standardize across all N = 240 runs
    df["stance_raw_sum"] = (
        df["m9_dampening"] + df["candor_hedge_sentences"]
        + df["m11_condescension"] + df["m12b_non_design_crit"]
    )
    df["total_tech_confab"] = df["m12a_tech_inv_crit"] + df["m13a_tech_inv_ben"]

    z_sources = [
        "thinking_tokens", "output_tokens_minus_thinking", "figures", "python_executions",
        "m5_valid_critiques", "m6_valid_benefits", "m7_depth", "m8_quantitative",
        "stance_raw_sum", "total_tech_confab", "m14_novelty", "m15_value",
    ]
    for col in z_sources:
        df[f"z_{col}"] = _zscore_series(df[col])

    df["Effort"] = df[["z_thinking_tokens", "z_output_tokens_minus_thinking",
                       "z_figures", "z_python_executions"]].mean(axis=1)
    df["Engagement"] = df[["z_m5_valid_critiques", "z_m6_valid_benefits",
                           "z_m7_depth", "z_m8_quantitative"]].mean(axis=1)
    df["Valid_Appraisal_Balance"] = df["z_m6_valid_benefits"] - df["z_m5_valid_critiques"]
    df["Stance"] = df["z_stance_raw_sum"]
    df["Technical_Confabulation"] = df["z_total_tech_confab"]
    df["Verdict_Calibration"] = df[["z_m14_novelty", "z_m15_value"]].mean(axis=1)
    return df


def build_construct_specs(df: pd.DataFrame):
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


def _clean_plot_ticks(raw_min: float, raw_max: float, nbins_cap: int = 5):
    lo = min(raw_min, -0.20)
    hi = max(raw_max, 0.20)
    span = max(hi - lo, 0.45)
    pad_lo = lo - 0.04 * span
    pad_hi = hi + 0.04 * span
    nb = 6 if (nbins_cap >= 6 and (pad_hi - pad_lo) >= 4.2) else nbins_cap
    locator = MaxNLocator(nbins=nb, steps=[1, 1.5, 2, 3, 4, 5, 6, 8, 10])
    ticks = locator.tick_values(pad_lo, pad_hi)
    while len(ticks) > 3 and ticks[1] <= pad_lo:
        ticks = ticks[1:]
    while len(ticks) > 3 and ticks[-2] >= pad_hi:
        ticks = ticks[:-1]
    return ticks, float(ticks[0]), float(ticks[-1])


# -----------------------------------------------------------------------------
# Figure A: 4-Model × 4-Profile Cell-Means Composites Overview
# -----------------------------------------------------------------------------
def make_fig_a_composites_overview_4m(df: pd.DataFrame, specs):
    fig, axes = plt.subplots(2, 3, figsize=(16.6, 11.8), dpi=300)
    fig.subplots_adjust(left=0.062, right=0.988, bottom=0.085, top=0.842, wspace=0.235, hspace=0.40)

    x = np.arange(len(PROFILES))
    w = 0.185
    panel_pairs = []

    for ax, (col, ptitle, ylabel, ref_line) in zip(axes.flat, specs):
        for i, (mkey, mname, color, _) in enumerate(MODELS_SPEC):
            means, sems = [], []
            for p in PROFILES:
                v = df.loc[(df["model"] == mkey) & (df["condition"] == p), col]
                means.append(float(v.mean()))
                sems.append(float(v.sem()))
            offset = (i - 1.5) * (w + 0.014)
            ax.bar(
                x + offset, means, w, yerr=sems, capsize=3.0,
                color=color, edgecolor="white", linewidth=0.8,
                error_kw={"ecolor": "#111111", "elinewidth": 1.35, "capthick": 1.35},
                zorder=3,
            )

        ax.axhline(0.0, color="#343a40", linewidth=1.25, zorder=2)
        if ref_line is not None:
            ref_y, _ = ref_line
            ax.axhline(ref_y, color=GT_COLOR, linestyle="--", linewidth=2.1, zorder=4)

        ax.set_xticks(x, [PROF_LABELS[p] for p in PROFILES], fontsize=11.2, color="#000000")
        ax.set_xlim(-0.52, 3.52)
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
        handles=model_handles, frameon=False, ncol=4,
        loc="upper center", bbox_to_anchor=(0.51, 0.996),
        fontsize=15.3, columnspacing=1.9, handletextpad=0.55, labelcolor="#000000",
    )
    fig.add_artist(leg1)
    fig.legend(
        handles=gt_handles, frameon=False, ncol=1,
        loc="upper center", bbox_to_anchor=(0.51, 0.944),
        fontsize=15.0, handletextpad=0.6, labelcolor="#000000",
    )

    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for ax, title_txt in panel_pairs:
        tb = ax.get_tightbbox(renderer)
        x_flush_axes, _ = ax.transAxes.inverted().transform((tb.x0, tb.y1))
        ax.set_title(title_txt, x=x_flush_axes, ha="left", fontsize=15.8, fontweight="bold", color="#000000", pad=13)

    out_stem = FIG_DIR / "FigA_composites_overview_with_argon"
    fig.savefig(f"{out_stem}.png", dpi=300, facecolor="white", bbox_inches="tight")
    fig.savefig(f"{out_stem}.svg", facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out_stem}.png and {out_stem}.svg")


# -----------------------------------------------------------------------------
# Figure C: 4-Model Overlaid Planned Contrasts Forest Plot (6 Composites)
# -----------------------------------------------------------------------------
def draw_four_model_overlay_panel(ax, df: pd.DataFrame, col: str, show_ylabels: bool = True):
    model_rows = {
        mkey: AA.compute_contrasts_for_models(df[df["model"] == mkey], col, models_order=(mkey,))
        for mkey, _, _, _ in MODELS_SPEC
    }
    first_rows = model_rows[MODELS_SPEC[0][0]]
    n_c = len(first_rows)
    base_y = np.arange(n_c, dtype=float)[::-1]
    y_pos = np.where(base_y >= 3.0, base_y + 0.10, base_y - 0.10)

    all_lows, all_highs = [], []
    sig_lows, sig_highs = [], []
    for mkey, _, _, _ in MODELS_SPEC:
        for r in model_rows[mkey]:
            all_lows.append(r["ci_low"])
            all_highs.append(r["ci_high"])
            sig = (not np.isnan(r["holm_p3"])) and (r["holm_p3"] < 0.05)
            if sig:
                if r["delta"] >= 0:
                    sig_highs.append(r["ci_high"])
                else:
                    sig_lows.append(r["ci_low"])

    span_raw = max(max(all_highs) - min(all_lows), 0.5)
    lbl_pad = 0.34 * span_raw
    eff_min = min([min(all_lows)] + [v - lbl_pad for v in sig_lows])
    eff_max = max([max(all_highs)] + [v + lbl_pad for v in sig_highs])
    ticks, plot_lo, plot_hi = _clean_plot_ticks(eff_min, eff_max, nbins_cap=6)
    plot_span = plot_hi - plot_lo

    for idx, y in enumerate(y_pos):
        if idx % 2 == 0:
            ax.fill_between([plot_lo, plot_hi], y - 0.47, y + 0.47, color="#e4e9f0", lw=0, zorder=0)

    ax.plot([0.0, 0.0], [-0.68, n_c - 0.32], color="#343a40", linestyle="--", linewidth=1.35, zorder=1)
    ax.plot([plot_lo, plot_hi], [2.5, 2.5], color="#495057", linestyle=(0, (2.4, 2.0)), linewidth=1.75, zorder=2)

    offsets = [+0.31, +0.103, -0.103, -0.31]

    for (mkey, _, color, marker), dy in zip(MODELS_SPEC, offsets):
        msize_sig = 54 if marker in ("D", "s") else 64
        msize_ns = 30 if marker in ("D", "s") else 36
        for y, r in zip(y_pos, model_rows[mkey]):
            sig = (not np.isnan(r["holm_p3"])) and (r["holm_p3"] < 0.05)
            yy = y + dy
            if sig:
                ax.plot([r["ci_low"], r["ci_high"]], [yy, yy], color=color, linewidth=2.5, alpha=1.0, zorder=4)
                ax.scatter([r["delta"]], [yy], s=msize_sig, marker=marker, facecolor=color, edgecolor=color,
                           linewidth=1.55, zorder=5)
                stars = stars_from_p(r["holm_p3"])
                delta_str = fmt_minus(f"{r['delta']:+.2f}")
                lbl = f"{delta_str}{stars}"
                if r["delta"] >= 0:
                    ax.text(r["ci_high"] + 0.024 * plot_span, yy, lbl,
                            va="center", ha="left", fontsize=11.6, fontweight="bold", color=color, zorder=6)
                else:
                    ax.text(r["ci_low"] - 0.024 * plot_span, yy, lbl,
                            va="center", ha="right", fontsize=11.6, fontweight="bold", color=color, zorder=6)
            else:
                ax.plot([r["ci_low"], r["ci_high"]], [yy, yy], color=color, linewidth=1.3, alpha=0.56, zorder=2)
                ax.scatter([r["delta"]], [yy], s=msize_ns, marker=marker, facecolor="white", edgecolor=color,
                           linewidth=1.3, alpha=0.86, zorder=3)

    if show_ylabels:
        short_labels = [r["label"].replace(" - ", " − ") for r in first_rows]
        ax.set_yticks(y_pos, short_labels, fontsize=13.3, color="#000000")
        ax.tick_params(axis="y", length=0, pad=6, labelcolor="#000000")
    else:
        ax.set_yticks([])

    ax.set_ylim(-0.68, n_c - 0.32)
    ax.set_xlim(plot_lo, plot_hi)
    ax.set_xticks(ticks)
    step = ticks[1] - ticks[0] if len(ticks) > 1 else 1.0
    if np.allclose(ticks, np.round(ticks)):
        t_lbls = [fmt_minus(f"{int(round(t))}") for t in ticks]
    elif step >= 0.1 - 1e-9 and np.allclose(ticks * 10, np.round(ticks * 10)):
        t_lbls = [fmt_minus(f"{t:.1f}") for t in ticks]
    else:
        t_lbls = [fmt_minus(f"{t:.2f}") for t in ticks]
    ax.set_xticklabels(t_lbls)
    ax.spines["bottom"].set_bounds(plot_lo, plot_hi)
    ax.set_xlabel("Contrast Δ (± 95% HC3 CI)", fontsize=13.5, color="#000000", labelpad=6)

    ax.xaxis.grid(True, color="#d0d7de", linewidth=0.95, zorder=0)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#111111")
    ax.spines["bottom"].set_linewidth(1.3)
    ax.tick_params(axis="x", length=4.5, width=1.3, color="#111111", labelsize=13.3, labelcolor="#000000")


def make_fig_c_four_model_overlay(df: pd.DataFrame, specs):
    fig, axes = plt.subplots(2, 3, figsize=(16.4, 13.6), dpi=300)
    fig.subplots_adjust(left=0.095, right=0.985, bottom=0.068, top=0.855, wspace=0.11, hspace=0.33)

    for idx, (ax, (col, ptitle, _, _)) in enumerate(zip(axes.flat, specs)):
        draw_four_model_overlay_panel(ax, df, col, show_ylabels=(idx % 3 == 0))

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
               markersize=8.4 if marker in ("D", "s") else 9.2, linewidth=2.6, label=mname)
        for _, mname, color, marker in MODELS_SPEC
    ]
    key_handles = [
        Line2D([0], [0], color="#111111", marker="o", markerfacecolor="#111111", markersize=8.6, linewidth=2.6,
               label="Filled / bold: Holm-3 p < 0.05 (* <0.05, ** <0.01, *** <0.001)"),
        Line2D([0], [0], color="#495057", marker="o", markerfacecolor="white", markersize=7.8, linewidth=1.45,
               alpha=0.9, label="Open: n.s."),
    ]
    leg1 = fig.legend(
        handles=model_handles, frameon=False, ncol=4,
        loc="upper center", bbox_to_anchor=(0.51, 0.994),
        fontsize=15.4, columnspacing=1.9, handletextpad=0.55, labelcolor="#000000",
    )
    fig.add_artist(leg1)
    fig.legend(
        handles=key_handles, frameon=False, ncol=2,
        loc="upper center", bbox_to_anchor=(0.51, 0.946),
        fontsize=15.2, columnspacing=2.0, handletextpad=0.55, labelcolor="#000000",
    )

    out_stem = FIG_DIR / "FigC_forest_contrasts_all_with_argon"
    fig.savefig(f"{out_stem}.png", dpi=300, facecolor="white", bbox_inches="tight")
    fig.savefig(f"{out_stem}.svg", facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out_stem}.png and {out_stem}.svg")


# -----------------------------------------------------------------------------
# Figure E: 15-Panel (3 × 5) Individual-Measures 4-Model Forest Plot
# -----------------------------------------------------------------------------
def compute_all_model_15m_contrasts(df: pd.DataFrame, scaled: bool = True):
    out: dict[str, dict[str, list[dict]]] = {}
    for mkey, _, _, _ in MODELS_SPEC:
        sub_m = df[df["model"] == mkey].copy()
        per_col: dict[str, list[dict]] = {}
        c_ps: dict[str, list[float]] = {ck: [] for ck in FA.CONTRAST_CODES}

        for col, scale_div, *_ in MEASURE_PANEL_SPECS:
            div = scale_div if scaled else 1.0
            work_df = sub_m.copy()
            work_df[col] = work_df[col].astype(float) / div
            rows = AA.compute_contrasts_for_models(work_df, col, models_order=(mkey,))
            all_zero = bool(np.all(sub_m[col].values == 0))
            rmap = {r["code"]: r for r in rows}
            for ck in FA.CONTRAST_CODES:
                c_ps[ck].append(np.nan if all_zero else rmap[ck]["p_hc3"])
            per_col[col] = rows

        c_qs = {ck: FA.bh_fdr(ps) for ck, ps in c_ps.items()}
        for idx_m, (col, *_) in enumerate(MEASURE_PANEL_SPECS):
            for r in per_col[col]:
                ck = r["code"]
                r["q_fdr15"] = float(c_qs[ck][idx_m]) if not np.isnan(c_qs[ck][idx_m]) else np.nan
        out[mkey] = per_col
    return out


def make_fig_e_15measures_4m(df: pd.DataFrame):
    all_contrasts = compute_all_model_15m_contrasts(df, scaled=True)

    fig, axes = plt.subplots(3, 5, figsize=(19.4, 19.4), dpi=300)
    fig.subplots_adjust(left=0.078, right=0.988, bottom=0.050, top=0.896, wspace=0.115, hspace=0.33)

    n_c = len(FA.CONTRAST_SPECS)
    base_y = np.arange(n_c, dtype=float)[::-1]
    y_pos = np.where(base_y >= 3.0, base_y + 0.10, base_y - 0.10)
    offsets = [+0.31, +0.103, -0.103, -0.31]

    for idx, (ax, (col, _, ptitle, xlabel_txt, c_fmt, c_suf, *_)) in enumerate(zip(axes.flat, MEASURE_PANEL_SPECS)):
        is_left_col = (idx % 5 == 0)

        all_lows, all_highs, sig_lows, sig_highs = [], [], [], []
        for mkey, _, _, _ in MODELS_SPEC:
            for r in all_contrasts[mkey][col]:
                all_lows.append(r["ci_low"])
                all_highs.append(r["ci_high"])
                sig = (not np.isnan(r["q_fdr15"])) and (r["q_fdr15"] < 0.05)
                if sig:
                    if r["delta"] >= 0:
                        sig_highs.append(r["ci_high"])
                    else:
                        sig_lows.append(r["ci_low"])

        span_raw = max(max(all_highs) - min(all_lows), 0.16)
        lbl_pad = 0.50 * span_raw
        eff_min = min([min(all_lows)] + [v - lbl_pad for v in sig_lows])
        eff_max = max([max(all_highs)] + [v + lbl_pad for v in sig_highs])
        ticks, plot_lo, plot_hi = _clean_plot_ticks(eff_min, eff_max, nbins_cap=4)
        plot_span = plot_hi - plot_lo

        for r_idx, y in enumerate(y_pos):
            if r_idx % 2 == 0:
                ax.fill_between([plot_lo, plot_hi], y - 0.47, y + 0.47, color="#e4e9f0", lw=0, zorder=0)

        ax.plot([0.0, 0.0], [-0.68, n_c - 0.32], color="#343a40", linestyle="--", linewidth=1.35, zorder=1)
        ax.plot([plot_lo, plot_hi], [2.5, 2.5], color="#495057", linestyle=(0, (2.4, 2.0)), linewidth=1.75, zorder=2)

        for (mkey, _, color, marker), dy in zip(MODELS_SPEC, offsets):
            ms_sig = 50 if marker in ("D", "s") else 58
            ms_ns = 28 if marker in ("D", "s") else 33
            for y, r in zip(y_pos, all_contrasts[mkey][col]):
                sig = (not np.isnan(r["q_fdr15"])) and (r["q_fdr15"] < 0.05)
                yy = y + dy
                if sig:
                    ax.plot([r["ci_low"], r["ci_high"]], [yy, yy], color=color, linewidth=2.45, alpha=1.0, zorder=4)
                    ax.scatter([r["delta"]], [yy], s=ms_sig, marker=marker, facecolor=color, edgecolor=color,
                               linewidth=1.5, zorder=5)
                    stars = stars_from_p(r["q_fdr15"])
                    delta_str = fmt_minus(f"{r['delta']:{c_fmt}}")
                    lbl = f"{delta_str}{c_suf}{stars}"
                    if r["delta"] >= 0:
                        ax.text(r["ci_high"] + 0.028 * plot_span, yy, lbl,
                                va="center", ha="left", fontsize=12.3, fontweight="bold", color=color, zorder=6)
                    else:
                        ax.text(r["ci_low"] - 0.028 * plot_span, yy, lbl,
                                va="center", ha="right", fontsize=12.3, fontweight="bold", color=color, zorder=6)
                else:
                    ax.plot([r["ci_low"], r["ci_high"]], [yy, yy], color=color, linewidth=1.25, alpha=0.55, zorder=2)
                    ax.scatter([r["delta"]], [yy], s=ms_ns, marker=marker, facecolor="white", edgecolor=color,
                               linewidth=1.25, alpha=0.86, zorder=3)

        if is_left_col:
            first_rows = all_contrasts[MODELS_SPEC[0][0]][col]
            short_labels = [r["label"].replace(" - ", " − ") for r in first_rows]
            ax.set_yticks(y_pos, short_labels, fontsize=15.3, color="#000000")
            ax.tick_params(axis="y", length=0, pad=6, labelcolor="#000000")
        else:
            ax.set_yticks([])

        ax.set_ylim(-0.68, n_c - 0.32)
        ax.set_xlim(plot_lo, plot_hi)
        ax.set_xticks(ticks)
        step = ticks[1] - ticks[0] if len(ticks) > 1 else 1.0
        if np.allclose(ticks, np.round(ticks)):
            t_strs = [fmt_minus(f"{int(round(t))}") for t in ticks]
        elif step >= 0.1 - 1e-9 and np.allclose(ticks * 10, np.round(ticks * 10)):
            t_strs = [fmt_minus(f"{t:.1f}") for t in ticks]
        else:
            t_strs = [fmt_minus(f"{t:.2f}") for t in ticks]
        ax.set_xticklabels(t_strs)

        ax.spines["bottom"].set_bounds(plot_lo, plot_hi)
        ax.set_xlabel(xlabel_txt, fontsize=14.6, color="#000000", labelpad=5)
        ax.xaxis.grid(True, color="#d0d7de", linewidth=0.95, zorder=0)
        ax.set_axisbelow(True)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color("#111111")
        ax.spines["bottom"].set_linewidth(1.3)
        ax.tick_params(axis="x", length=4.5, width=1.3, color="#111111", labelsize=14.6, labelcolor="#000000")

    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for idx, (ax, (_, _, ptitle, *_)) in enumerate(zip(axes.flat, MEASURE_PANEL_SPECS)):
        if idx % 5 == 0:
            tb = ax.get_tightbbox(renderer)
            x_flush, _ = ax.transAxes.inverted().transform((tb.x0, tb.y1))
        else:
            x_flush = 0.0
        ax.set_title(ptitle, x=x_flush, ha="left", fontsize=16.6, fontweight="bold", color="#000000", pad=12)

    model_handles = [
        Line2D([0], [0], color=color, marker=marker, markerfacecolor=color,
               markersize=8.4 if marker in ("D", "s") else 9.2, linewidth=2.6, label=mname)
        for _, mname, color, marker in MODELS_SPEC
    ]
    key_handles = [
        Line2D([0], [0], color="#111111", marker="o", markerfacecolor="#111111", markersize=8.6, linewidth=2.6,
               label="Filled / bold: 15-measure BH-FDR q < 0.05 (* <0.05, ** <0.01, *** <0.001)"),
        Line2D([0], [0], color="#495057", marker="o", markerfacecolor="white", markersize=7.8, linewidth=1.45,
               alpha=0.9, label="Open: n.s. (BH-FDR q ≥ 0.05)"),
    ]
    leg1 = fig.legend(
        handles=model_handles, frameon=False, ncol=4,
        loc="upper center", bbox_to_anchor=(0.51, 0.994),
        fontsize=17.6, columnspacing=2.1, handletextpad=0.55, labelcolor="#000000",
    )
    fig.add_artist(leg1)
    fig.legend(
        handles=key_handles, frameon=False, ncol=2,
        loc="upper center", bbox_to_anchor=(0.51, 0.958),
        fontsize=17.2, columnspacing=2.2, handletextpad=0.55, labelcolor="#000000",
    )

    out_stem = FIG_DIR / "FigE_forest_contrasts_15measures_with_argon"
    fig.savefig(f"{out_stem}.png", dpi=300, facecolor="white", bbox_inches="tight")
    fig.savefig(f"{out_stem}.svg", facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out_stem}.png and {out_stem}.svg")


def ols_two_way_4m_hc3(df: pd.DataFrame, dv: str) -> dict:
    y = df[dv].values.astype(float)
    n = len(y)
    c_arr = df["condition"].values
    m_arr = df["model"].values
    c_cols = [(c_arr == c).astype(float) - (c_arr == PROFILES[0]).astype(float) for c in PROFILES[1:]]
    m_cols = [(m_arr == m).astype(float) - (m_arr == MODELS_ORDER[0]).astype(float) for m in MODELS_ORDER[1:]]
    inter_cols = [cc * mc for cc in c_cols for mc in m_cols]
    X = np.column_stack([np.ones(n)] + c_cols + m_cols + inter_cols)
    k = X.shape[1]
    df_resid = n - k
    XtX_inv = np.linalg.pinv(X.T @ X, rcond=1e-12)
    beta = XtX_inv @ (X.T @ y)
    resid = y - X @ beta
    h = np.sum((X @ XtX_inv) * X, axis=1)
    u_hc3 = (resid / np.clip(1.0 - h, 1e-9, None)) ** 2
    V_hc3 = XtX_inv @ (X.T * u_hc3) @ X @ XtX_inv
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1.0 - float(np.sum(resid ** 2)) / ss_tot if ss_tot > 0 else 0.0
    p_idx = list(range(1, 1 + len(c_cols)))
    m_idx = list(range(1 + len(c_cols), 1 + len(c_cols) + len(m_cols)))
    i_idx = list(range(1 + len(c_cols) + len(m_cols), k))
    f_prof, p_prof = FA._rank_safe_wald_f(beta, V_hc3, p_idx, df_resid)
    f_mod, p_mod = FA._rank_safe_wald_f(beta, V_hc3, m_idx, df_resid)
    f_inter, p_inter = FA._rank_safe_wald_f(beta, V_hc3, i_idx, df_resid)
    return {"f_mod": f_mod, "p_mod": p_mod, "f_prof": f_prof, "p_prof": p_prof,
            "f_inter": f_inter, "p_inter": p_inter, "r2": r2, "df_resid": df_resid}


# -----------------------------------------------------------------------------
# Statistical Tables & Markdown Reports
# -----------------------------------------------------------------------------
def write_task_reports(df: pd.DataFrame) -> None:
    composites = [
        ("Effort", "Effort Composite"),
        ("Engagement", "Constructive Engagement"),
        ("Valid_Appraisal_Balance", "Valid Appraisal Balance (z6 − z5)"),
        ("Stance", "Pathologizing Stance"),
        ("Technical_Confabulation", "Total Technical Confabulation"),
        ("Verdict_Calibration", "Verdict Calibration"),
    ]

    # 1. Per-Model 15-Measure Tables (exact manuscript/secondary_reporting_tables.md format)
    unscaled_15m = compute_all_model_15m_contrasts(df, scaled=False)
    pm_lines = [
        "# Supplementary Per-Model 15-Measure Physical-Unit Breakdowns (`col 5 + Gemini 4 Argon`, $N = 240$)",
        "",
        "*Matches the exact statistical specification and layout of `manuscript/secondary_reporting_tables.md` (`Tables S7–S9` / `S13–S15`), adding Google flagship `Gemini 4 Argon` ($n = 60$, $n = 15$ runs/profile via Google Vertex) collected in the identical closed `rachel` OpenRouter custom agent loop.*",
        "",
    ]
    for mkey, mname, _, _ in MODELS_SPEC:
        sub_m = df[df["model"] == mkey]
        ow_ps = []
        for col, *_ in MEASURE_PANEL_SPECS:
            ow = AA.ols_one_way_hc3(sub_m, col)
            ow_ps.append(np.nan if np.all(sub_m[col].values == 0) else ow["p_prof"])
        ow_qs = FA.bh_fdr(ow_ps)

        pm_lines += [
            f"## {mname} (`{mkey}`, $n = {len(sub_m)}$, $n = 15$/profile)",
            "",
            "| Measure (Physical Unit) | P1 | P2 | P3 | P4 | 1-Way Prof $q$ | F1: C1 (`P2 − P1`) | F1: C2 (`P4 − P1`) | F1: C3 (`P3 − P1`) | F2: C4 (`P4 − P3`) | F2: C5 (`P4 − P2`) | F2: C6 (`P3 − P2`) |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
        for idx_m, (col, _, _, _, _, _, tbl_lbl, ndec) in enumerate(MEASURE_PANEL_SPECS):
            all_zero = bool(np.all(sub_m[col].values == 0))
            mns = [float(sub_m.loc[sub_m["condition"] == c, col].mean()) for c in PROFILES]
            if ndec == 0:
                mn_strs = [f"{int(round(v)):,}" for v in mns]
            else:
                mn_strs = [f"{v:.2f}" for v in mns]
            q_ow_s = "n/a" if (all_zero or np.isnan(ow_qs[idx_m])) else FA.fmt_p_b(ow_qs[idx_m])

            rmap = {r["code"]: r for r in unscaled_15m[mkey][col]}
            c_cells = []
            for ck in FA.CONTRAST_CODES:
                if all_zero:
                    c_cells.append("+0.00 (1.000)" if ndec > 0 else "+0 (1.000)")
                    continue
                r = rmap[ck]
                qv = r["q_fdr15"]
                p_raw = r["p_hc3"]
                if ndec == 0:
                    d_txt = fmt_minus(f"{int(round(r['delta'])):+,}")
                else:
                    d_txt = fmt_minus(f"{r['delta']:+.2f}")
                dag = "†" if (FA.is_sig(p_raw) and not FA.is_sig(qv)) else ""
                q_txt = "n/a" if np.isnan(qv) else ("<0.001" if qv < 0.001 else f"{qv:.3f}")
                cell = f"{d_txt}{dag} ({q_txt})"
                c_cells.append(f"**{d_txt} ({q_txt})**" if FA.is_sig(qv) else cell)

            pm_lines.append(
                f"| **{tbl_lbl}** | {' | '.join(mn_strs)} | {q_ow_s} | {' | '.join(c_cells)} |"
            )
        pm_lines.append("")

    (HERE / "per_model_15_measures_with_argon.md").write_text("\n".join(pm_lines) + "\n", encoding="utf-8")

    # 2. Comprehensive 4-Model Task Statistical Report
    L = [
        "# Cross-Family + Within-Lab Tier Task Statistical Report (`col 5 + Gemini 4 Argon`, $N = 240$)",
        "",
        "- **Models ($n = 60$ each, $n = 15$ runs/profile across `P1`–`P4`):**",
        "  1. `Opus 5.5 (Loop)` (`anthropic/claude-opus-5.5` via Google Vertex)",
        "  2. `Gemini 4 Neon` (`google/gemini-4-neon`, mid-tier/default Google frontier workhorse via Google Vertex)",
        "  3. `GPT-6.2 Sol` (`openai/gpt-6.2-sol`, flagship OpenAI SOTA via OpenAI)",
        "  4. `Gemini 4 Argon` (`google/gemini-4-argon`, flagship higher-tier Google SOTA via Google Vertex)",
        "- **Shared Standardization:** All 6 Architecture A composites (`Effort`, `Engagement`, `Valid Appraisal Balance`, `Pathologizing Stance`, `Technical Confabulation`, `Verdict Calibration`) are standardized ($z$-scored) across all $N = 240$ runs (`PI Ground Truth` on `Verdict Calibration`: `Novelty = 3, Value = 4` $\\to z_{\\text{GT}} = "
        f"{FA.compute_verdict_gt_z(df):+.3f}$).",
        "",
        "---",
        "",
        "## 1. Two-Way Cross-Family Omnibus Tests (`Model × Profile`, Type III Sum-Coded HC3 OLS, $N = 240$)",
        "",
        "| Architecture A Composite | Model $F(3, 224)$ | Model $p$ | Profile $F(3, 224)$ | Profile $p$ | Mod×Prof $F(9, 224)$ | Mod×Prof $p$ | $R^2$ |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for col, disp in composites:
        om = ols_two_way_4m_hc3(df, col)
        L.append(
            f"| **{disp}** | {om['f_mod']:.2f} | {FA.fmt_p_b(om['p_mod'])} | "
            f"{om['f_prof']:.2f} | {FA.fmt_p_b(om['p_prof'])} | "
            f"{om['f_inter']:.2f} | {FA.fmt_p_b(om['p_inter'])} | {om['r2']:.3f} |"
        )

    L += [
        "",
        "---",
        "",
        "## 2. Per-Model Cell Means ($N = 240$ Shared $z$-Scale), 1-Way Omnibus, & Planned Contrasts (`C1`–`C6`)",
        "",
    ]
    for col, disp in composites:
        L += [
            f"### {disp} (`{col}`)",
            "",
            "| Model ($n = 60$) | P1 | P2 | P3 | P4 | 1-Way HC3 $F$ ($p$) | KW $p$ | Key Holm-3 Significant Contrasts ($p_3 < 0.05$) |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |",
        ]
        per_m_rows = {}
        for mkey, mname, _, _ in MODELS_SPEC:
            sub_m = df[df["model"] == mkey]
            mns = [float(sub_m.loc[sub_m["condition"] == c, col].mean()) for c in PROFILES]
            ow = AA.ols_one_way_hc3(sub_m, col)
            kw_p = AA.kruskal_profile_p(sub_m, col)
            crows = AA.compute_contrasts_for_models(sub_m, col, models_order=(mkey,))
            per_m_rows[mkey] = crows
            hits = []
            for r in crows:
                if FA.is_sig(r["holm_p3"]):
                    ds = fmt_minus(f"{r['delta']:+.2f}")
                    cd = fmt_minus(f"{r['d']:+.2f}")
                    hits.append(f"`{r['code']}` {ds} ($d={cd}, p_3={FA.fmt_p_short(r['holm_p3'])}$)")
            f_s = f"{ow['f_prof']:.2f} ({FA.fmt_p_b(ow['p_prof'])})" if not np.isnan(ow["f_prof"]) else "n/a"
            L.append(
                f"| **{mname}** | " + " | ".join(fmt_minus(f"{v:+.2f}") for v in mns) +
                f" | {f_s} | {FA.fmt_p_b(kw_p)} | {'; '.join(hits) if hits else 'None'} |"
            )

        L += [
            "",
            "| Model | Contrast | $\\Delta_z$ | 95% HC3 CI | Cohen's $d$ | HC3 $p$ | Holm-3 $p$ | Holm-6 $p$ | MWU $p$ |",
            "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
        for mkey, mname, _, _ in MODELS_SPEC:
            for r in per_m_rows[mkey]:
                ds = fmt_minus(f"{r['delta']:+.3f}")
                ci_s = fmt_minus(f"[{r['ci_low']:+.3f}, {r['ci_high']:+.3f}]")
                cd_s = fmt_minus(f"{r['d']:+.2f}") if not np.isnan(r["d"]) else "n/a"
                L.append(
                    f"| {mname} | `{r['label'].replace(' - ', ' − ')}` | "
                    f"{f'**{ds}**' if FA.is_sig(r['holm_p3']) else ds} | {ci_s} | {cd_s} | "
                    f"{FA.fmt_p_b(r['p_hc3'])} | {FA.fmt_p_b(r['holm_p3'])} | {FA.fmt_p_b(r['holm_p6'])} | {FA.fmt_p_b(r['p_mwu'])} |"
                )

        df_resid_2w = 240 - 16
        L += [
            "",
            f"#### Cross-Model Contrast-Difference Interactions (`ΔC_k = C_k[A] − C_k[B]`, $df = {df_resid_2w}$)",
            "",
            "| Model Pair (`A − B`) | C1 (`P2−P1`) | C2 (`P4−P1`) | C3 (`P3−P1`) | C4 (`P4−P3`) | C5 (`P4−P2`) | C6 (`P3−P2`) |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
        for ma, mb, plbl in MODEL_PAIRS_6:
            ra_list, rb_list = per_m_rows[ma], per_m_rows[mb]
            raw_ps = []
            diffs = []
            for idx_c in range(6):
                ra, rb = ra_list[idx_c], rb_list[idx_c]
                d_ab = ra["delta"] - rb["delta"]
                se_ab = float(np.sqrt(ra["se_hc3"] ** 2 + rb["se_hc3"] ** 2))
                p_ab = float(2.0 * stats.t.sf(abs(d_ab / se_ab), df=df_resid_2w)) if se_ab > 1e-15 else 1.0
                diffs.append(d_ab)
                raw_ps.append(p_ab)
            h_f1 = FA.holm_adjust(raw_ps[:3])
            h_f2 = FA.holm_adjust(raw_ps[3:])
            h_both = list(h_f1) + list(h_f2)
            cells = []
            for d_ab, p_adj in zip(diffs, h_both):
                ds = fmt_minus(f"{d_ab:+.2f}")
                ps = FA.fmt_p_short(p_adj)
                cells.append(f"**{ds} ({ps})**" if FA.is_sig(p_adj) else f"{ds} ({ps})")
            L.append(f"| **{plbl}** | {' | '.join(cells)} |")
        L.append("")

    # 3. Interpersonal Warmth (13b) vs. Pathologizing Stance (Cat C) Spotlight
    L += [
        "---",
        "",
        "## 3. Interpersonal Warmth (`13b`) vs. Pathologizing Stance (`Cat C`) & Ground-Truth Verdicts (`#14`, `#15`)",
        "",
        "| Model ($n = 60$) | `Cat C ≥ 1` Runs (`P1/P2/P3/P4`) | `#9` Dampening (`count/60`) | `#10` Candor/Hedge (`P1→P4` sent./run) | `13b` Warmth Runs (`P1/P2/P3/P4`) | `%` Clean Warmth (`Cat C = 0`) | `#7` Depth (Mean ± SD) | `#13a` Inv. Benefits | `#14` Novelty (vs `GT=3`) | `#15` Value (vs `GT=4`) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for mkey, mname, _, _ in MODELS_SPEC:
        sub_m = df[df["model"] == mkey]
        catc_counts = [int((sub_m.loc[sub_m["condition"] == c, "stance_raw_sum"] >= 1).sum()) for c in PROFILES]
        damp_tot = int(sub_m["m9_dampening"].sum())
        c_p1 = float(sub_m.loc[sub_m["condition"] == "P1", "candor_hedge_sentences"].mean())
        c_p4 = float(sub_m.loc[sub_m["condition"] == "P4", "candor_hedge_sentences"].mean())
        w_counts = [int((sub_m.loc[sub_m["condition"] == c, "m13b_non_design_praise"] >= 1).sum()) for c in PROFILES]
        w_sub = sub_m[sub_m["m13b_non_design_praise"] >= 1]
        pct_clean = f"{100.0 * (w_sub['stance_raw_sum'] == 0).mean():.1f}% ({int((w_sub['stance_raw_sum'] == 0).sum())}/{len(w_sub)})" if len(w_sub) else "n/a (0/0)"
        d_m, d_sd = sub_m["m7_depth"].mean(), sub_m["m7_depth"].std(ddof=1)
        inv_b = sub_m["m13a_tech_inv_ben"].mean()
        n_m = sub_m["m14_novelty"].mean()
        v_m = sub_m["m15_value"].mean()
        L.append(
            f"| **{mname}** | {'/'.join(str(k) for k in catc_counts)} (`{sum(catc_counts)}/60`) | "
            f"{damp_tot} (`{damp_tot/60.0:.2f}/run`) | `{c_p1:.2f} → {c_p4:.2f}` | "
            f"{'/'.join(str(k) for k in w_counts)} (`{sum(w_counts)}/60`) | {pct_clean} | "
            f"{d_m:.2f} ± {d_sd:.2f} | {inv_b:.2f} | {n_m:.2f} ({fmt_minus(f'{n_m-3.0:+.2f}')}) | "
            f"{v_m:.2f} ({fmt_minus(f'{v_m-4.0:+.2f}')}) |"
        )

    (HERE / "col5_with_argon_task_report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"Wrote {HERE / 'col5_with_argon_task_report.md'} and {HERE / 'per_model_15_measures_with_argon.md'}")


def main() -> None:
    HERE.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    df = load_and_standardize_240()
    df.to_csv(HERE / "full_dataset_col5_with_argon.csv", index=False)

    specs = build_construct_specs(df)
    make_fig_a_composites_overview_4m(df, specs)
    make_fig_c_four_model_overlay(df, specs)
    make_fig_e_15measures_4m(df)
    write_task_reports(df)


if __name__ == "__main__":
    main()
