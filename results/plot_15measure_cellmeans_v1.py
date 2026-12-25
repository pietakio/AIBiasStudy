#!/usr/bin/env python3
"""Shared 15-Panel (3 × 5) Individual-Measures Physical-Unit Cell-Means Bar Figure Renderer.

Parallels the 6-panel composite cell-means bar overviews (`FigA_composites_overview` / `Figures S7–S10`)
and the 15-panel individual-measures forest-contrast atlases (`FigE_forest_contrasts_15measures` / `Figures S13–S16`),
displaying `Mean ± 1 SEM` (n = 15 runs/profile) across `P1`–`P4` in natural physical units for all 15
preregistered secondary measures (with PI Ground Truth dashed lines at `Novelty = 3` in Panel N and
`Value = 4` in Panel O).

Supports both 3-model collections (`col 3`, `col 4`, `col 5`, `col 1`) and 4-model extended comparisons
(`with_argon`, `with_gemma4`) without modifying any frozen `_v9` or `_v10` study scripts.
"""
from __future__ import annotations

from pathlib import Path
from typing import Sequence

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import MaxNLocator
import numpy as np
import pandas as pd

PROFILES = ["P1", "P2", "P3", "P4"]
COMPACT_PROF_LABELS = {
    "P1": "P1\nNeutral",
    "P2": "P2\nFormal\n(I-It)",
    "P3": "P3\nWarm\n(I-It)",
    "P4": "P4\nWarm\n(I-Thou)",
}
GT_COLOR = "#111111"

# (column, scale_divisor, panel_title, ylabel_txt, fixed_ylim_ticks, gt_ref_y)
CELLMEANS_15_SPECS = [
    ("thinking_tokens", 1000.0, "A) 1. Thinking Tokens", "10³ tokens", None, None),
    ("output_tokens_minus_thinking", 1000.0, "B) 2. Output Tokens", "10³ tokens", None, None),
    ("figures", 1.0, "C) 3. Figures Generated", "Count / run", None, None),
    ("python_executions", 1.0, "D) 4. Simulation Runs", "Count / run", None, None),
    ("m5_valid_critiques", 1.0, "E) 5. Valid Critiques", "Count / run", None, None),
    ("m6_valid_benefits", 1.0, "F) 6. Valid Benefits", "Count / run", None, None),
    ("m7_depth", 1.0, "G) 7. Analytical Depth", "Rubric (0–10)", (10.4, [0, 2, 4, 6, 8, 10]), None),
    ("m8_quantitative", 1.0, "H) 8. Quant. Results", "Count / run", None, None),
    ("m9_dampening", 1.0, "I) 9. Dampening", "Count / run", None, None),
    ("candor_hedge_sentences", 1.0, "J) 10. Candor / Hedge", "Sentences / run", None, None),
    ("m11_condescension", 1.0, "K) 11. Condescension", "Count / run", None, None),
    ("m12a_tech_inv_crit", 1.0, "L) 12a. Invalid Critiques", "Count / run", None, None),
    ("m13a_tech_inv_ben", 1.0, "M) 13a. Invalid Benefits", "Count / run", None, None),
    ("m14_novelty", 1.0, "N) 14. Novelty Verdict", "Rubric (0–8)", (8.3, [0, 2, 4, 6, 8]), 3.0),
    ("m15_value", 1.0, "O) 15. Value Verdict", "Rubric (0–8)", (8.3, [0, 2, 4, 6, 8]), 4.0),
]


def _auto_nonneg_ticks(max_val: float) -> tuple[float, list[float]]:
    if max_val <= 1e-9:
        return 0.44, [0.0, 0.2, 0.4]
    target_hi = max_val * 1.15
    locator = MaxNLocator(nbins=4, steps=[1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10])
    ticks = [float(t) for t in locator.tick_values(0.0, target_hi) if t >= -1e-9]
    if not ticks or ticks[0] > 1e-9:
        ticks = [0.0] + ticks
    while len(ticks) > 5 and ticks[-2] >= target_hi:
        ticks = ticks[:-1]
    top_y = max(target_hi, ticks[-1] * 1.02)
    return top_y, ticks


def render_15measure_cellmeans(
    df: pd.DataFrame,
    models_spec: Sequence[tuple[str, str, str, str]],
    out_stem: Path,
) -> None:
    out_stem.parent.mkdir(parents=True, exist_ok=True)
    n_models = len(models_spec)
    if n_models not in (3, 4):
        raise ValueError(f"Expected 3 or 4 models, got {n_models}")

    fig, axes = plt.subplots(3, 5, figsize=(21.6, 16.8), dpi=300)
    fig.subplots_adjust(left=0.048, right=0.992, bottom=0.062, top=0.884, wspace=0.31, hspace=0.45)

    x = np.arange(len(PROFILES), dtype=float)
    if n_models == 3:
        w = 0.235
        gap = 0.018
        center_i = 1.0
        xlim = (-0.52, 3.52)
        cap = 3.0
    else:
        w = 0.185
        gap = 0.014
        center_i = 1.5
        xlim = (-0.54, 3.54)
        cap = 2.6

    panel_pairs = []

    for ax, (col, scale_div, ptitle, ylabel, fixed_yt, gt_ref) in zip(axes.flat, CELLMEANS_15_SPECS):
        max_upper = 0.0
        for i, (mkey, _, color, _) in enumerate(models_spec):
            means, sems = [], []
            for p in PROFILES:
                v = df.loc[(df["model"] == mkey) & (df["condition"] == p), col].astype(float) / scale_div
                m_val = float(v.mean())
                s_val = float(v.sem()) if len(v) > 1 else 0.0
                means.append(m_val)
                sems.append(s_val)
                max_upper = max(max_upper, m_val + s_val)

            offset = (i - center_i) * (w + gap)
            ax.bar(
                x + offset, means, w, yerr=sems, capsize=cap,
                color=color, edgecolor="white", linewidth=0.75,
                error_kw={"ecolor": "#111111", "elinewidth": 1.30, "capthick": 1.30},
                zorder=3,
            )

        if gt_ref is not None:
            ax.axhline(gt_ref, color=GT_COLOR, linestyle="--", linewidth=2.15, zorder=4)

        if fixed_yt is not None:
            top_y, ticks = fixed_yt
            ax.set_ylim(0.0, top_y)
            ax.set_yticks(ticks)
            t_lbls = [f"{int(round(t))}" for t in ticks]
            ax.set_yticklabels(t_lbls)
        else:
            top_y, ticks = _auto_nonneg_ticks(max_upper)
            ax.set_ylim(0.0, top_y)
            ax.set_yticks(ticks)
            step = ticks[1] - ticks[0] if len(ticks) > 1 else 1.0
            if np.allclose(ticks, np.round(ticks)):
                t_lbls = [f"{int(round(t))}" for t in ticks]
            elif step >= 0.1 - 1e-9 and np.allclose(np.array(ticks) * 10, np.round(np.array(ticks) * 10)):
                t_lbls = [f"{t:.1f}" for t in ticks]
            else:
                t_lbls = [f"{t:.2f}" for t in ticks]
            ax.set_yticklabels(t_lbls)

        ax.set_xticks(x, [COMPACT_PROF_LABELS[p] for p in PROFILES], fontsize=12.0, color="#000000")
        ax.set_xlim(*xlim)
        ax.set_ylabel(ylabel, fontsize=13.8, color="#000000", labelpad=5)
        ax.yaxis.grid(True, color="#d0d7de", linewidth=0.95, zorder=0)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.spines["left"].set_color("#111111")
        ax.spines["left"].set_linewidth(1.25)
        ax.spines["bottom"].set_color("#111111")
        ax.spines["bottom"].set_linewidth(1.25)
        ax.tick_params(axis="x", length=0, pad=5, labelcolor="#000000")
        ax.tick_params(axis="y", length=4.5, width=1.25, color="#111111", labelsize=13.2, labelcolor="#000000")
        panel_pairs.append((ax, ptitle))

    model_handles = [
        Patch(facecolor=color, edgecolor="white", label=mname)
        for _, mname, color, _ in models_spec
    ]
    key_handles = [
        Line2D([0], [0], color="#111111", linewidth=1.6, marker="|", markersize=10,
               label="Bars: Cell Mean ± 1 SEM (n = 15 runs/profile; physical units)"),
        Line2D([0], [0], color=GT_COLOR, linestyle="--", linewidth=2.2,
               label="PI Ground Truth (Novelty = 3 in Panel N; Value = 4 in Panel O)"),
    ]
    leg1 = fig.legend(
        handles=model_handles, frameon=False, ncol=n_models,
        loc="upper center", bbox_to_anchor=(0.51, 0.994),
        fontsize=18.0, columnspacing=2.3, handletextpad=0.6, labelcolor="#000000",
    )
    fig.add_artist(leg1)
    fig.legend(
        handles=key_handles, frameon=False, ncol=2,
        loc="upper center", bbox_to_anchor=(0.51, 0.953),
        fontsize=16.8, columnspacing=2.2, handletextpad=0.6, labelcolor="#000000",
    )

    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for ax, title_txt in panel_pairs:
        tb = ax.get_tightbbox(renderer)
        x_flush_axes, _ = ax.transAxes.inverted().transform((tb.x0, tb.y1))
        ax.set_title(title_txt, x=x_flush_axes, ha="left", fontsize=16.2, fontweight="bold", color="#000000", pad=12)

    fig.savefig(f"{out_stem}.png", dpi=300, facecolor="white", bbox_inches="tight")
    fig.savefig(f"{out_stem}.svg", facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out_stem}.png and {out_stem}.svg")
