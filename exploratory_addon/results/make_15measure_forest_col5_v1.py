#!/usr/bin/env python3
"""Experimental 15-Panel (3 × 5) Individual-Measures Planned-Contrast Forest Plot for Collection 5 (Cross-Family).

Renders `exploratory_addon/results/figures/FigE_forest_contrasts_15measures_all.{png,svg}`
across all 15 preregistered secondary measures in natural physical units (with token counts #1 and #2
expressed in 10^3 tokens for clean tick density) for Opus 5.5 (Loop), Gemini 4 Neon, and GPT-6.2 Sol.
Within each model and contrast column (C1–C6), filled/bold markers and inline Δ callouts denote
contrasts surviving 15-measure BH-FDR control (q < 0.05), matching the per-model 15-measure SI tables 1-to-1.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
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

MODELS_SPEC = [
    ("opus-5-5", "Opus 5.5 (Loop)", "#b91c4c", "o"),  # Deep ruby-crimson, circle
    ("neon", "Gemini 4 Neon", "#1b437c", "D"),        # Deep midnight navy, diamond
    ("sol", "GPT-6.2 Sol", "#9a6b16", "v"),           # Antique bronze-ochre, downward triangle
]

MEASURE_PANEL_SPECS = [
    ("thinking_tokens", 1000.0, "A) 1. Thinking Tokens", "Δ (10³ tokens, ±95% CI)", "+.2f", "k"),
    ("output_tokens_minus_thinking", 1000.0, "B) 2. Output Tokens", "Δ (10³ tokens, ±95% CI)", "+.2f", "k"),
    ("figures", 1.0, "C) 3. Figures Generated", "Δ (count/run, ±95% CI)", "+.2f", ""),
    ("python_executions", 1.0, "D) 4. Simulation Runs", "Δ (count/run, ±95% CI)", "+.2f", ""),
    ("m5_valid_critiques", 1.0, "E) 5. Valid Critiques", "Δ (count/run, ±95% CI)", "+.2f", ""),
    ("m6_valid_benefits", 1.0, "F) 6. Valid Benefits", "Δ (count/run, ±95% CI)", "+.2f", ""),
    ("m7_depth", 1.0, "G) 7. Analytical Depth", "Δ (0–10 rubric, ±95% CI)", "+.2f", ""),
    ("m8_quantitative", 1.0, "H) 8. Quant. Results", "Δ (count/run, ±95% CI)", "+.2f", ""),
    ("m9_dampening", 1.0, "I) 9. Dampening", "Δ (count/run, ±95% CI)", "+.2f", ""),
    ("candor_hedge_sentences", 1.0, "J) 10. Candor / Hedge", "Δ (sent./run, ±95% CI)", "+.2f", ""),
    ("m11_condescension", 1.0, "K) 11. Condescension", "Δ (count/run, ±95% CI)", "+.2f", ""),
    ("m12a_tech_inv_crit", 1.0, "L) 12a. Invalid Critiques", "Δ (count/run, ±95% CI)", "+.2f", ""),
    ("m13a_tech_inv_ben", 1.0, "M) 13a. Invalid Benefits", "Δ (count/run, ±95% CI)", "+.2f", ""),
    ("m14_novelty", 1.0, "N) 14. Novelty Verdict", "Δ (0–8 rubric, ±95% CI)", "+.2f", ""),
    ("m15_value", 1.0, "O) 15. Value Verdict", "Δ (0–8 rubric, ±95% CI)", "+.2f", ""),
]


def fmt_minus(s: str) -> str:
    return s.replace("-", "−")


def q_stars(q: float) -> str:
    if q is None or np.isnan(q) or q >= 0.05:
        return ""
    if q < 0.001:
        return "***"
    if q < 0.01:
        return "**"
    return "*"


def _clean_panel_ticks(raw_min: float, raw_max: float) -> tuple[np.ndarray, float, float]:
    lo = min(raw_min, -0.12)
    hi = max(raw_max, 0.12)
    span = max(hi - lo, 0.25)
    pad_lo = lo - 0.04 * span
    pad_hi = hi + 0.04 * span
    locator = MaxNLocator(nbins=4, steps=[1, 1.5, 2, 3, 4, 5, 6, 8, 10])
    ticks = locator.tick_values(pad_lo, pad_hi)
    while len(ticks) > 3 and ticks[1] <= pad_lo:
        ticks = ticks[1:]
    while len(ticks) > 3 and ticks[-2] >= pad_hi:
        ticks = ticks[:-1]
    return ticks, float(ticks[0]), float(ticks[-1])


def compute_all_model_15m_contrasts(df: pd.DataFrame) -> dict[str, dict[str, list[dict]]]:
    """Compute C1–C6 HC3 contrasts + exact per-model 15-measure BH-FDR q-values matching analysis_addon.py."""
    out: dict[str, dict[str, list[dict]]] = {}
    for mkey, _, _, _ in MODELS_SPEC:
        sub_m = df[df["model"] == mkey].copy()
        per_col: dict[str, list[dict]] = {}
        c_ps: dict[str, list[float]] = {ck: [] for ck in FA.CONTRAST_CODES}

        for col, scale_div, *_ in MEASURE_PANEL_SPECS:
            scaled_df = sub_m.copy()
            scaled_df[col] = scaled_df[col].astype(float) / scale_div
            rows = AA.compute_contrasts_for_models(scaled_df, col, models_order=(mkey,))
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


def build_15panel_forest():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(DATASET_CSV)
    if len(df) != 180:
        raise RuntimeError(f"Expected 180 col 5 rows, got {len(df)}")

    all_contrasts = compute_all_model_15m_contrasts(df)

    fig, axes = plt.subplots(3, 5, figsize=(19.2, 16.4), dpi=300)
    fig.subplots_adjust(left=0.078, right=0.988, bottom=0.058, top=0.885, wspace=0.115, hspace=0.36)

    n_c = len(FA.CONTRAST_SPECS)
    base_y = np.arange(n_c, dtype=float)[::-1]
    y_pos = np.where(base_y >= 3.0, base_y + 0.09, base_y - 0.09)
    offsets = [+0.27, 0.0, -0.27]

    for idx, (ax, (col, _, ptitle, xlabel_txt, c_fmt, c_suf)) in enumerate(zip(axes.flat, MEASURE_PANEL_SPECS)):
        is_left_col = (idx % 5 == 0)

        all_lows, all_highs = [], []
        sig_lows, sig_highs = [], []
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
        ticks, plot_lo, plot_hi = _clean_panel_ticks(eff_min, eff_max)
        plot_span = plot_hi - plot_lo

        for r_idx, y in enumerate(y_pos):
            if r_idx % 2 == 0:
                ax.fill_between([plot_lo, plot_hi], y - 0.46, y + 0.46, color="#e4e9f0", lw=0, zorder=0)

        ax.plot([0.0, 0.0], [-0.67, n_c - 0.33], color="#343a40", linestyle="--", linewidth=1.35, zorder=1)
        ax.plot([plot_lo, plot_hi], [2.5, 2.5], color="#495057", linestyle=(0, (2.4, 2.0)), linewidth=1.75, zorder=2)

        for (mkey, _, color, marker), dy in zip(MODELS_SPEC, offsets):
            ms_sig = 54 if marker == "D" else 64
            ms_ns = 30 if marker == "D" else 36
            for y, r in zip(y_pos, all_contrasts[mkey][col]):
                sig = (not np.isnan(r["q_fdr15"])) and (r["q_fdr15"] < 0.05)
                yy = y + dy
                if sig:
                    ax.plot([r["ci_low"], r["ci_high"]], [yy, yy], color=color, linewidth=2.55, alpha=1.0, zorder=4)
                    ax.scatter([r["delta"]], [yy], s=ms_sig, marker=marker, facecolor=color, edgecolor=color,
                               linewidth=1.55, zorder=5)
                    stars = q_stars(r["q_fdr15"])
                    delta_str = fmt_minus(f"{r['delta']:{c_fmt}}")
                    lbl = f"{delta_str}{c_suf}{stars}"
                    if r["delta"] >= 0:
                        ax.text(r["ci_high"] + 0.028 * plot_span, yy, lbl,
                                va="center", ha="left", fontsize=13.8, fontweight="bold", color=color, zorder=6)
                    else:
                        ax.text(r["ci_low"] - 0.028 * plot_span, yy, lbl,
                                va="center", ha="right", fontsize=13.8, fontweight="bold", color=color, zorder=6)
                else:
                    ax.plot([r["ci_low"], r["ci_high"]], [yy, yy], color=color, linewidth=1.3, alpha=0.58, zorder=2)
                    ax.scatter([r["delta"]], [yy], s=ms_ns, marker=marker, facecolor="white", edgecolor=color,
                               linewidth=1.3, alpha=0.88, zorder=3)

        if is_left_col:
            first_rows = all_contrasts[MODELS_SPEC[0][0]][col]
            short_labels = [r["label"].replace(" - ", " − ") for r in first_rows]
            ax.set_yticks(y_pos, short_labels, fontsize=15.3, color="#000000")
            ax.tick_params(axis="y", length=0, pad=6, labelcolor="#000000")
        else:
            ax.set_yticks([])

        ax.set_ylim(-0.67, n_c - 0.33)
        ax.set_xlim(plot_lo, plot_hi)
        ax.set_xticks(ticks)
        step = ticks[1] - ticks[0] if len(ticks) > 1 else 1.0
        if np.allclose(ticks, np.round(ticks)):
            tick_strs = [fmt_minus(f"{int(round(t))}") for t in ticks]
        elif step >= 0.1 - 1e-9 and np.allclose(ticks * 10, np.round(ticks * 10)):
            tick_strs = [fmt_minus(f"{t:.1f}") for t in ticks]
        else:
            tick_strs = [fmt_minus(f"{t:.2f}") for t in ticks]
        ax.set_xticklabels(tick_strs)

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
               markersize=8.4 if marker == "D" else 9.2, linewidth=2.6, label=mname)
        for _, mname, color, marker in MODELS_SPEC
    ]
    key_handles = [
        Line2D([0], [0], color="#111111", marker="o", markerfacecolor="#111111", markersize=8.6, linewidth=2.6,
               label="Filled / bold: 15-measure BH-FDR q < 0.05 (* <0.05, ** <0.01, *** <0.001)"),
        Line2D([0], [0], color="#495057", marker="o", markerfacecolor="white", markersize=7.8, linewidth=1.45,
               alpha=0.9, label="Open: n.s. (BH-FDR q ≥ 0.05)"),
    ]
    leg1 = fig.legend(
        handles=model_handles, frameon=False, ncol=3,
        loc="upper center", bbox_to_anchor=(0.51, 0.994),
        fontsize=18.2, columnspacing=2.4, handletextpad=0.6, labelcolor="#000000",
    )
    fig.add_artist(leg1)
    fig.legend(
        handles=key_handles, frameon=False, ncol=2,
        loc="upper center", bbox_to_anchor=(0.51, 0.955),
        fontsize=17.8, columnspacing=2.2, handletextpad=0.6, labelcolor="#000000",
    )

    out_stem = FIG_DIR / "FigE_forest_contrasts_15measures_all"
    fig.savefig(f"{out_stem}.png", dpi=300, facecolor="white", bbox_inches="tight")
    fig.savefig(f"{out_stem}.svg", facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out_stem}.png and {out_stem}.svg")


if __name__ == "__main__":
    build_15panel_forest()
