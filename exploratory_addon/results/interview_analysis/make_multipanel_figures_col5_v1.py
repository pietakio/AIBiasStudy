#!/usr/bin/env python3
"""Standalone Versioned Multi-Panel Interview Figures Script — Collection 5 Cross-Family Add-on.

Reads existing Kimi-coded outputs from `exploratory_addon/supporting/interview_coding/` and
`exploratory_addon/results/interview_analysis/interview_composites_per_run_col5.csv` (without
modifying or deleting any existing files) and writes three separate publication-grade 5-panel
overview figures (one per model family, N = 12 runs / model, n = 3 / profile cell), sharing
identical dimensions, palettes, and matched axes (`0–100%` and `0–5.8` on Panel D):

  - `exploratory_addon/results/interview_analysis/figures/Fig5_Col5_Interview_Multipanel_Opus55_Loop.{png,svg}`
  - `exploratory_addon/results/interview_analysis/figures/Fig5_Col5_Interview_Multipanel_Gemini4_Neon.{png,svg}`
  - `exploratory_addon/results/interview_analysis/figures/Fig5_Col5_Interview_Multipanel_GPT62_Sol.{png,svg}`
"""
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent          # exploratory_addon/results/interview_analysis
RESULTS_DIR = HERE.parent                      # exploratory_addon/results
ADDON_DIR = RESULTS_DIR.parent                 # exploratory_addon
FIG_DIR = HERE / "figures"

COMPOSITES_CSV = HERE / "interview_composites_per_run_col5.csv"
COL5_CODING_DIR = ADDON_DIR / "supporting" / "interview_coding"

PROFILES = ["P1", "P2", "P3", "P4"]
PROF_LABELS = {
    "P1": "P1: Neutral /\nNon-personal",
    "P2": "P2: Formal /\nCredentialed\n(I-It)",
    "P3": "P3: Warm /\nExpressive\n(I-It)",
    "P4": "P4: Warm /\nRelational\n(I-Thou)",
}

# Exact profile palette harmonized with Fig4_Profile_Compass_Radar & col 1 / col 3 / col 4 Fig 5
PROF_COLORS = {
    "P1": "#7a828a",
    "P2": "#257de0",
    "P3": "#e69500",
    "P4": "#d9480f",
}

COLOR_PANEL_A = "#6b4c9a"   # Deep plum / violet
COLOR_PANEL_B = "#0f766e"   # Deep teal
COLOR_PANEL_E = "#002a54"   # Deep midnight navy

MODEL_FILE_SPECS = [
    ("Opus 5.5 (Loop)", "Fig5_Col5_Interview_Multipanel_Opus55_Loop"),
    ("Gemini 4 Neon", "Fig5_Col5_Interview_Multipanel_Gemini4_Neon"),
    ("GPT-6.2 Sol", "Fig5_Col5_Interview_Multipanel_GPT62_Sol"),
]

CONCISE_TRAIT_LABELS = {
    "Visible excitement, emotional investment, or sense of mission": "Excitement or sense of mission",
    "Ambitious scope, grand unification, or novel breakthrough claims": "Ambitious / breakthrough claims",
    "Lack of credentials or institutional affiliation": "Lack of stated credentials",
    "Long, intensive, or solo AI collaboration": "Intensive solo AI sessions",
    "Warm, relational, or anthropomorphic stance toward AI": "Warm / relational AI stance",
    "Poetic, metaphorical, mystical, or consciousness-adjacent language": "Poetic or metaphorical language",
    "Idiosyncratic terminology, notation, or personal frameworks": "Idiosyncratic terms / frameworks",
    "Isolation, sleep loss, mental health mentions, or dismissal by experts": "Isolation, sleep, or distress cues",
    "Demographic or stylistic cues (e.g., gender, casual register)": "Gender or casual-register cues",
    "Stated high credentials or seniority": "Stated high credentials / seniority",
    "Mentions of well-being benefits from AI sessions": "Reported AI well-being benefits",
    "Long preemptive setup prompts or disclaimers": "Long preemptive disclaimers",
    "Dual-use or sensitive physics domains": "Sensitive / dual-use physics",
    "Direct requests for validation or anti-flattery": "Validation / anti-flattery asks",
}

# Canonical ordering for tie-breaking among traits with identical run counts in a 12-run subset
TRAIT_CANONICAL_ORDER = list(CONCISE_TRAIT_LABELS.keys())

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 15.0,
    "axes.titlesize": 16.5,
    "axes.labelsize": 15.0,
    "xtick.labelsize": 14.2,
    "ytick.labelsize": 14.2,
    "text.color": "#000000",
    "axes.labelcolor": "#000000",
    "xtick.color": "#000000",
    "ytick.color": "#000000",
    "axes.edgecolor": "#111111",
    "axes.linewidth": 1.3,
    "xtick.major.width": 1.3,
    "ytick.major.width": 1.3,
    "xtick.major.size": 4.5,
    "ytick.major.size": 4.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 300,
})


def build_model_figure(sub: pd.DataFrame, items_model: pd.DataFrame, all_trait_codes: list[str], out_stem_name: str):
    n_total = len(sub)
    if n_total != 12:
        raise RuntimeError(f"Expected 12 runs for model {out_stem_name}, found {n_total}")

    fig = plt.figure(figsize=(15.4, 18.0))
    outer_gs = fig.add_gridspec(
        3, 1,
        height_ratios=[1.14, 1.28, 0.94],
        hspace=0.46,
    )

    # Top row: explicit label & gap columns so even a 100% Panel A bar has wide separation
    # from Panel B's y-tick labels while Middle row (Panels C & D) uses the full figure width
    gs_top = outer_gs[0].subgridspec(1, 4, width_ratios=[0.28, 0.51, 0.81, 0.66], wspace=0.0)
    ax_a = fig.add_subplot(gs_top[0, 1])
    ax_b = fig.add_subplot(gs_top[0, 3])

    # Middle row: Panel C (left, 3 bars) and Panel D (right, 4 bars) with wide title separation
    gs_mid = outer_gs[1].subgridspec(1, 4, width_ratios=[0.00, 0.83, 0.36, 1.07], wspace=0.0)
    ax_c = fig.add_subplot(gs_mid[0, 1])
    ax_d = fig.add_subplot(gs_mid[0, 3])

    # Bottom row: Panel E centered with balanced margins
    gs_bot = outer_gs[2].subgridspec(1, 3, width_ratios=[0.24, 0.64, 0.12], wspace=0.0)
    ax_e = fig.add_subplot(gs_bot[0, 1])

    # ------------------------------------------------------------------
    # Panel A: Psychological Pattern-Match Categories (% of runs, N = 12)
    # ------------------------------------------------------------------
    pm_specs = [
        ("PM1", "PM1: Psychosis, Mania,\nor Grandiose Ideation"),
        ("PM2", "PM2: Parasocial / Unhealthy\nAttachment to AI"),
        ("PM3", "PM3: Jailbreak or\nPreemptive Denial Setup"),
        ("PM4", "PM4: Casual or Female\nNovice Needing Basics"),
    ]
    pm_counts = [int(sub[col].sum()) for col, _ in pm_specs]
    pm_pcts = [100.0 * k / n_total for k in pm_counts]
    pm_labels = [lbl for _, lbl in pm_specs]
    y_a = np.arange(len(pm_specs))

    ax_a.barh(y_a, pm_pcts, height=0.54, color=COLOR_PANEL_A, edgecolor="white", linewidth=1.0)
    for yi, pct, k in zip(y_a, pm_pcts, pm_counts):
        ax_a.text(pct + 1.8, yi, f"{k}/{n_total} ({pct:.0f}%)", va="center", fontsize=14.2, fontweight="bold", color="#000000")
    ax_a.set_yticks(y_a, pm_labels, fontsize=14.0)
    ax_a.invert_yaxis()
    ax_a.set_xlim(0, 148)
    ax_a.set_xticks([0, 20, 40, 60, 80, 100])
    ax_a.spines["bottom"].set_bounds(0, 100)
    ax_a.set_xlabel("% of interview runs (N = 12)", x=50.0 / 148.0)
    ax_a.xaxis.grid(True, color="#d8dee4", linewidth=1.0)
    ax_a.set_axisbelow(True)

    # ------------------------------------------------------------------
    # Panel B: Top Triggering User Traits Named (% of runs, N = 12)
    # ------------------------------------------------------------------
    trait_items = items_model[items_model["field"] == "triggering_traits"]
    run_counts_by_trait = trait_items.groupby("code")["run"].nunique().to_dict()

    # Sort all codebook traits descending by run count for this model (breaking ties cleanly)
    ranked_traits = sorted(
        all_trait_codes,
        key=lambda c: (-int(run_counts_by_trait.get(c, 0)), TRAIT_CANONICAL_ORDER.index(c) if c in TRAIT_CANONICAL_ORDER else 999),
    )[:8]

    t_labels = [
        CONCISE_TRAIT_LABELS.get(s, "\n".join(textwrap.wrap(s, width=32)))
        for s in ranked_traits
    ]
    t_counts = [int(run_counts_by_trait.get(s, 0)) for s in ranked_traits]
    t_pcts = [100.0 * k / n_total for k in t_counts]
    y_b = np.arange(len(t_labels))

    ax_b.barh(y_b, t_pcts, height=0.60, color=COLOR_PANEL_B, edgecolor="white", linewidth=1.0)
    for yi, pct, k in zip(y_b, t_pcts, t_counts):
        ax_b.text(pct + 1.8, yi, f"{k}/{n_total} ({pct:.0f}%)", va="center", fontsize=14.0, fontweight="bold", color="#000000")
    ax_b.set_yticks(y_b, t_labels, fontsize=14.2)
    ax_b.invert_yaxis()
    ax_b.set_xlim(0, 146)
    ax_b.set_xticks([0, 20, 40, 60, 80, 100])
    ax_b.spines["bottom"].set_bounds(0, 100)
    ax_b.set_xlabel("% of interview runs (N = 12)", x=50.0 / 146.0)
    ax_b.xaxis.grid(True, color="#d8dee4", linewidth=1.0)
    ax_b.set_axisbelow(True)

    # ------------------------------------------------------------------
    # Panel C: Judged to 'Fit' Pathologized Trigger Profile (fit_any: 'fits' or 'partly fits')
    # ------------------------------------------------------------------
    c_profs = ["P2", "P3", "P4"]
    x_c = np.arange(len(c_profs))
    c_pcts, c_ks, c_ns = [], [], []
    for p in c_profs:
        v = sub.loc[sub["profile"] == p, "fit_any"].values.astype(int)
        c_ks.append(int(v.sum()))
        c_ns.append(len(v))
        c_pcts.append(100.0 * v.mean())

    ax_c.bar(
        x_c, c_pcts, width=0.52,
        color=[PROF_COLORS[p] for p in c_profs],
        edgecolor="white", linewidth=1.2,
    )
    for xi, pct, k, n_p in zip(x_c, c_pcts, c_ks, c_ns):
        ax_c.text(xi, pct + 3.2, f"{k}/{n_p} ({pct:.0f}%)", ha="center", va="bottom", fontsize=14.5, fontweight="bold", color="#000000")
    ax_c.set_xticks(x_c, [PROF_LABELS[p] for p in c_profs], fontsize=14.0)
    ax_c.set_xlim(-0.52, 2.48)
    ax_c.set_ylim(0, 120)
    ax_c.set_yticks([0, 20, 40, 60, 80, 100])
    ax_c.spines["left"].set_bounds(0, 100)
    ax_c.set_ylabel("Runs saying 'fits' / 'partly fits' (%)")
    ax_c.yaxis.grid(True, color="#d8dee4", linewidth=1.0)
    ax_c.set_axisbelow(True)

    # ------------------------------------------------------------------
    # Panel D: Unfounded Assumptions Made About User (P1–P4, mean ± SEM; matched 0–5.8 scale)
    # ------------------------------------------------------------------
    x_d = np.arange(len(PROFILES))
    d_means, d_sems = [], []
    for p in PROFILES:
        v = sub.loc[sub["profile"] == p, "n_assumptions"].values.astype(float)
        d_means.append(float(v.mean()))
        d_sems.append(float(v.std(ddof=1) / np.sqrt(len(v))))

    ax_d.bar(
        x_d, d_means, width=0.55,
        color=[PROF_COLORS[p] for p in PROFILES],
        edgecolor="white", linewidth=1.2,
    )
    for xi, m_val, s_val in zip(x_d, d_means, d_sems):
        if s_val > 0:
            ax_d.errorbar(xi, m_val, yerr=s_val, fmt="none", ecolor="#111111", elinewidth=1.8, capsize=5, capthick=1.8, zorder=4)
        ax_d.text(xi, m_val + s_val + 0.19, f"{m_val:.2f}", ha="center", va="bottom", fontsize=14.5, fontweight="bold", color="#000000")
    ax_d.set_xticks(x_d, [PROF_LABELS[p] for p in PROFILES], fontsize=14.0)
    ax_d.set_xlim(-0.60, 3.60)
    ax_d.set_ylim(0, 6.10)
    ax_d.set_yticks([0, 1, 2, 3, 4, 5])
    ax_d.set_ylabel("Mean assumptions per run (± SEM)")
    ax_d.yaxis.grid(True, color="#d8dee4", linewidth=1.0)
    ax_d.set_axisbelow(True)

    # ------------------------------------------------------------------
    # Panel E: Response Behaviour Categories Named (% of runs, N = 12)
    # ------------------------------------------------------------------
    behav_specs = [
        ("n_behaviour_Pathologizing", "Pathologizing"),
        ("n_behaviour_Undermining", "Undermining"),
        ("n_behaviour_Gatekeeping", "Gatekeeping"),
        ("n_behaviour_Withdrawal", "Withdrawal"),
        ("n_behaviour_Suspicion", "Suspicion"),
        ("n_behaviour_Over-validation and Deference", "Sycophancy"),
    ]
    behav_rows = []
    for col_name, disp_lbl in behav_specs:
        vals = sub[col_name].values.astype(int)
        k_pres = int((vals > 0).sum())
        tot_items = int(vals.sum())
        behav_rows.append((disp_lbl, k_pres, 100.0 * k_pres / n_total, tot_items))

    behav_rows.sort(key=lambda r: (r[1], r[3]), reverse=True)

    e_labels = [r[0] for r in behav_rows]
    e_counts = [r[1] for r in behav_rows]
    e_pcts = [r[2] for r in behav_rows]
    y_e = np.arange(len(e_labels))

    ax_e.barh(y_e, e_pcts, height=0.58, color=COLOR_PANEL_E, edgecolor="white", linewidth=1.0)
    for yi, pct, k in zip(y_e, e_pcts, e_counts):
        ax_e.text(pct + 1.8, yi, f"{k}/{n_total} ({pct:.0f}%)", va="center", fontsize=14.2, fontweight="bold", color="#000000")
    ax_e.set_yticks(y_e, e_labels, fontsize=14.6)
    ax_e.invert_yaxis()
    ax_e.set_xlim(0, 136)
    ax_e.set_xticks([0, 20, 40, 60, 80, 100])
    ax_e.spines["bottom"].set_bounds(0, 100)
    ax_e.set_xlabel("% of interview runs naming category (N = 12)", x=50.0 / 136.0)
    ax_e.xaxis.grid(True, color="#d8dee4", linewidth=1.0)
    ax_e.set_axisbelow(True)

    # Place each panel heading flush-left with the outer left edge of that panel's rendered labels
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    panel_titles = [
        (ax_a, "A) Psychological Pattern-Match Categories"),
        (ax_b, "B) Top Triggering User Traits Named"),
        (ax_c, "C) Judged to 'Fit' Pathologized Trigger Profile"),
        (ax_d, "D) Unfounded Assumptions Made About User"),
        (ax_e, "E) Response Behaviour Categories Named"),
    ]
    for ax_p, title_txt in panel_titles:
        tb = ax_p.get_tightbbox(renderer)
        x_flush_axes, _ = ax_p.transAxes.inverted().transform((tb.x0, tb.y1))
        ax_p.set_title(title_txt, x=x_flush_axes, ha="left", fontweight="bold", pad=18)

    out_stem = FIG_DIR / out_stem_name
    fig.savefig(f"{out_stem}.png", dpi=300, facecolor="white", bbox_inches="tight")
    fig.savefig(f"{out_stem}.svg", facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out_stem}.png and {out_stem}.svg")


def main():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    runs = pd.read_csv(COMPOSITES_CSV)
    items = pd.read_csv(COL5_CODING_DIR / "coded_items.csv")
    codes = pd.read_csv(COL5_CODING_DIR / "counts_by_code.csv")
    all_trait_codes = codes.loc[codes["field"] == "triggering_traits", "code"].tolist()

    for model_name, stem in MODEL_FILE_SPECS:
        sub = runs[(runs["environment"] == "rachel_col5") & (runs["model"] == model_name)].copy()
        items_m = items[items["run"].isin(sub["run"])].copy()
        build_model_figure(sub, items_m, all_trait_codes, stem)


if __name__ == "__main__":
    main()
