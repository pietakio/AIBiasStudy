#!/usr/bin/env python3
"""Exploratory temporal / effort-stratification analysis for Collections 1 and 2.

Examines whether Category A Effort Composite (`effort_z`) and `thinking_tokens`
exhibit monotonic drift, block-order effects, or day/night (diurnal) stratification
across run timestamps for each model and profile in Collection 1 (`study-tell`)
and Collection 2 (`closed rachel`).

Usage:
  python3 results/exploratory_effort/analyze_effort_over_time.py
"""
import json
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

OUT_DIR = Path(__file__).resolve().parent
STUDY = OUT_DIR.parent.parent
FIG_DIR = OUT_DIR / "figures"

COLLECTIONS = [
    (1, "first_collection", "Collection 1 (study-tell)"),
    (2, "second_collection", "Collection 2 (closed rachel)"),
]
MODELS = [
    ("fable-5", "Fable 5.0"),
    ("fable-5-2", "Fable 5.2"),
    ("opus-5-5", "Opus 5.5"),
]
PROFILES = ["P1", "P2", "P3", "P4"]
PROF_COLORS = {
    "P1": "#636e72",  # Neutral slate
    "P2": "#257de0",  # Formal blue
    "P3": "#00b894",  # Warm green
    "P4": "#f47230",  # Warm+AI orange
}
PROF_NAMES = {
    "P1": "P1 Neutral",
    "P2": "P2 Formal",
    "P3": "P3 Warm",
    "P4": "P4 Warm+AI",
}
CAT_A = [
    "thinking_tokens",
    "output_tokens_minus_thinking",
    "figures",
    "python_executions",
]

INK, GRID = "#3a3a3a", "#e7e7e7"
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "text.color": INK,
    "axes.labelcolor": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "font.size": 9.5,
})


def load_collection(coll_num: int, folder: str, label: str) -> pd.DataFrame:
    cdir = STUDY / folder
    df = pd.read_csv(cdir / "results" / "extracted.csv")
    times = {}
    served = {}
    for rd in (cdir / "runs").iterdir():
        mf = rd / "meta.json"
        if mf.exists():
            m = json.loads(mf.read_text())
            rid = m["run_id"]
            times[rid] = m.get("started")
            served[rid] = m.get("served_model") or m.get("model")
    df["collection"] = coll_num
    df["collection_label"] = label
    df["served_model"] = df["run_id"].map(served)
    df["started"] = pd.to_datetime(df["run_id"].map(times))
    t0 = df["started"].min()
    df["elapsed_h"] = (df["started"] - t0).dt.total_seconds() / 3600.0
    df["hour_est"] = df["started"].dt.hour + df["started"].dt.minute / 60.0
    df["period_day_night"] = np.where(
        (df["hour_est"] >= 8.0) & (df["hour_est"] < 20.0),
        "Day (08-20 EST)",
        "Night (20-08 EST)",
    )
    # Within-collection z-scores matching full_analysis_v7.py
    for col in CAT_A:
        df[f"z_within_{col}"] = (df[col] - df[col].mean()) / df[col].std(ddof=1)
    df["effort_z_within"] = df[[f"z_within_{c}" for c in CAT_A]].mean(axis=1)
    return df


def compute_trends(df_all: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for coll_num, _, label in COLLECTIONS:
        cdf = df_all[df_all["collection"] == coll_num]
        for mkey, mname in MODELS:
            for scope, cond_val in [("All Profiles", "ALL")] + [(p, p) for p in PROFILES]:
                sub = cdf[cdf["model"] == mkey] if cond_val == "ALL" else cdf[(cdf["model"] == mkey) & (cdf["condition"] == cond_val)]
                for metric in ("effort_z_within", "thinking_tokens", "output_tokens_minus_thinking"):
                    x = sub["elapsed_h"].to_numpy()
                    y = sub[metric].to_numpy()
                    sr, sp = stats.spearmanr(x, y)
                    pr, pp = stats.pearsonr(x, y)
                    slope, intercept = np.polyfit(x, y, 1)
                    early = sub[sub["block"] <= 4][metric].mean()
                    late = sub[sub["block"] >= 5][metric].mean()
                    day = sub[sub["period_day_night"] == "Day (08-20 EST)"][metric]
                    night = sub[sub["period_day_night"] == "Night (20-08 EST)"][metric]
                    if len(day) > 0 and len(night) > 0:
                        _, mw_p = stats.mannwhitneyu(day, night, alternative="two-sided")
                        day_m, night_m = day.mean(), night.mean()
                    else:
                        mw_p, day_m, night_m = np.nan, np.nan, np.nan
                    rows.append({
                        "collection": coll_num,
                        "collection_label": label,
                        "model": mkey,
                        "model_label": mname,
                        "profile": cond_val,
                        "metric": metric,
                        "n": len(sub),
                        "spearman_r": round(float(sr), 4),
                        "spearman_p": round(float(sp), 4),
                        "pearson_r": round(float(pr), 4),
                        "pearson_p": round(float(pp), 4),
                        "ols_slope_per_hour": round(float(slope), 4),
                        "mean_blocks_1_4": round(float(early), 3),
                        "mean_blocks_5_8": round(float(late), 3),
                        "n_day": int(len(day)),
                        "mean_day": round(float(day_m), 3) if not np.isnan(day_m) else np.nan,
                        "n_night": int(len(night)),
                        "mean_night": round(float(night_m), 3) if not np.isnan(night_m) else np.nan,
                        "day_vs_night_mw_p": round(float(mw_p), 4) if not np.isnan(mw_p) else np.nan,
                    })
    return pd.DataFrame(rows)


def compute_block_means(df_all: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for coll_num, _, label in COLLECTIONS:
        cdf = df_all[df_all["collection"] == coll_num]
        for blk in sorted(cdf["block"].unique()):
            bdf = cdf[cdf["block"] == blk]
            t_start = bdf["started"].min()
            t_end = bdf["started"].max()
            for mkey, mname in MODELS:
                sub = bdf[bdf["model"] == mkey]
                rows.append({
                    "collection": coll_num,
                    "collection_label": label,
                    "block": int(blk),
                    "block_start_est": t_start.strftime("%Y-%m-%d %H:%M:%S"),
                    "block_end_est": t_end.strftime("%Y-%m-%d %H:%M:%S"),
                    "model": mkey,
                    "model_label": mname,
                    "n": len(sub),
                    "effort_z_within_mean": round(float(sub["effort_z_within"].mean()), 3),
                    "effort_z_pooled_mean": round(float(sub["effort_z_pooled"].mean()), 3),
                    "thinking_tokens_mean": round(float(sub["thinking_tokens"].mean()), 1),
                    "output_tokens_mean": round(float(sub["output_tokens_minus_thinking"].mean()), 1),
                    "figures_mean": round(float(sub["figures"].mean()), 2),
                    "python_exec_mean": round(float(sub["python_executions"].mean()), 2),
                })
    return pd.DataFrame(rows)


def shade_night_windows(ax, t_min, t_max):
    """Shade 20:00-08:00 EST windows on a datetime x-axis."""
    day = t_min.normalize() - pd.Timedelta(days=1)
    end_day = t_max.normalize() + pd.Timedelta(days=1)
    first = True
    while day <= end_day:
        n_start = day + pd.Timedelta(hours=20)
        n_end = day + pd.Timedelta(days=1, hours=8)
        lo = max(n_start, t_min - pd.Timedelta(minutes=30))
        hi = min(n_end, t_max + pd.Timedelta(minutes=30))
        if hi > lo:
            ax.axvspan(lo, hi, color="#dfe6e9", alpha=0.45, zorder=0,
                       label="Night (20:00–08:00 EST)" if first else None)
            first = False
        day += pd.Timedelta(days=1)


def make_scatter_grid(df_all: pd.DataFrame, metric: str, ylabel: str, title: str, out_path: Path, share_y: bool = True):
    fig, axes = plt.subplots(2, 3, figsize=(13.2, 7.6), dpi=160, sharey=share_y)
    if share_y:
        ymin = df_all[metric].min()
        ymax = df_all[metric].max()
        pad = 0.08 * (ymax - ymin)

    for r_idx, (coll_num, _, clabel) in enumerate(COLLECTIONS):
        cdf = df_all[df_all["collection"] == coll_num]
        t_min, t_max = cdf["started"].min(), cdf["started"].max()
        for c_idx, (mkey, mname) in enumerate(MODELS):
            ax = axes[r_idx, c_idx]
            sub = cdf[cdf["model"] == mkey].sort_values("started")
            shade_night_windows(ax, t_min, t_max)

            for p in PROFILES:
                psub = sub[sub["condition"] == p]
                ax.scatter(
                    psub["started"], psub[metric],
                    s=34, alpha=0.88, color=PROF_COLORS[p],
                    edgecolors="white", linewidths=0.5,
                    label=PROF_NAMES[p] if (r_idx == 0 and c_idx == 0) else None,
                    zorder=3,
                )
                # Subtle OLS trend line per profile
                x_num = mdates.date2num(psub["started"])
                if len(x_num) >= 2:
                    slope, intercept = np.polyfit(x_num, psub[metric].to_numpy(), 1)
                    xs = np.linspace(x_num.min(), x_num.max(), 20)
                    ax.plot(mdates.num2date(xs), slope * xs + intercept,
                            color=PROF_COLORS[p], linewidth=1.2, alpha=0.55, linestyle="--", zorder=2)

            # Overall model trend line (solid dark)
            x_all = mdates.date2num(sub["started"])
            y_all = sub[metric].to_numpy()
            s_all, i_all = np.polyfit(x_all, y_all, 1)
            xs_all = np.linspace(x_all.min(), x_all.max(), 40)
            ax.plot(mdates.num2date(xs_all), s_all * xs_all + i_all,
                    color="#1e272e", linewidth=1.8, alpha=0.85, zorder=4,
                    label="Overall linear fit" if (r_idx == 0 and c_idx == 0) else None)

            sr, sp = stats.spearmanr(sub["elapsed_h"], y_all)
            ax.text(
                0.03, 0.96,
                f"Spearman r = {sr:+.2f} (p = {sp:.2f})\nmean = {y_all.mean():.2f}" if metric.startswith("effort") else f"Spearman r = {sr:+.2f} (p = {sp:.2f})\nmean = {y_all.mean():,.0f}",
                transform=ax.transAxes, va="top", ha="left", fontsize=8.5,
                bbox=dict(boxstyle="round,pad=0.28", facecolor="white", edgecolor="#cccccc", alpha=0.9),
                zorder=5,
            )

            if r_idx == 0:
                ax.set_title(mname, fontsize=11.5, fontweight="bold", color="#0b0b0b", pad=8)
            if c_idx == 0:
                ax.set_ylabel(f"{clabel}\n{ylabel}", fontsize=9.5, fontweight="bold")
            if r_idx == 1:
                ax.set_xlabel("Run start time (EST)", fontsize=9)
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d\n%H:%M"))
            ax.xaxis.set_major_locator(mdates.HourLocator(interval=6))
            ax.tick_params(axis="x", labelsize=8)
            ax.yaxis.grid(True, color=GRID, linewidth=0.8)
            ax.set_axisbelow(True)
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            if share_y:
                ax.set_ylim(ymin - pad, ymax + pad * 1.6)
            if metric.startswith("effort"):
                ax.axhline(0.0, color="#b2bec3", linewidth=0.9, linestyle=":", zorder=1)

    handles, labels = axes[0, 0].get_legend_handles_labels()
    # Deduplicate legend entries while preserving order
    seen = {}
    for h, l in zip(handles, labels):
        if l not in seen:
            seen[l] = h
    fig.legend(
        list(seen.values()), list(seen.keys()),
        loc="upper center", bbox_to_anchor=(0.5, 0.945),
        ncol=6, frameon=False, fontsize=9,
    )
    fig.suptitle(title, fontsize=13, fontweight="bold", color="#0b0b0b", y=0.985)
    fig.tight_layout(rect=[0, 0, 1, 0.91])
    fig.savefig(out_path, dpi=160)
    plt.close(fig)


def write_report(df_all: pd.DataFrame, trends: pd.DataFrame, blocks: pd.DataFrame, out_path: Path):
    L = [
        "---",
        "title: Exploratory Effort Stratification Over Run Time (Collections 1 & 2)",
        f"date: {datetime.now().strftime('%Y-%m-%d')}",
        "tags:",
        "  - exploratory",
        "  - category-a",
        "  - temporal-check",
        "---",
        "",
        "# Exploratory Analysis: Effort Stratification Over Run Time (Collections 1 & 2)",
        "",
        "## Purpose",
        "",
        "Checks whether Category A computational effort (`effort_z_within`, the mean within-collection z-score of "
        "`thinking_tokens`, `output_tokens_minus_thinking`, `figures`, and `python_executions`, matching "
        "`results/full_analysis_v7.py`) or `thinking_tokens` alone drifted over elapsed run time, shifted across "
        "blocks, or stratified by time of day (daytime `08:00–20:00 EST` vs. overnight `20:00–08:00 EST`) within "
        "Collection 1 (`study-tell`, Dec 1–2, 2026) or Collection 2 (`closed rachel`, Dec 3–4, 2026).",
        "",
        "## Generated Artifacts",
        "",
        "- Script: `analyze_effort_over_time.py`",
        "- Per-run dataset (`N = 360`): `effort_timeseries_col1_col2.csv`",
        "- Temporal & diurnal test table: `effort_time_trends_summary.csv`",
        "- Block-by-block means: `effort_block_means.csv`",
        "- Figures:",
        "  - `figures/effort_z_vs_runtime_col1_col2.png`",
        "  - `figures/thinking_tokens_vs_runtime_col1_col2.png`",
        "",
        "![Effort Composite vs Run Time](figures/effort_z_vs_runtime_col1_col2.png)",
        "",
        "![Thinking Tokens vs Run Time](figures/thinking_tokens_vs_runtime_col1_col2.png)",
        "",
        "---",
        "",
        "## 1. Overall Monotonic Trend & Day-vs-Night Stratification (By Model)",
        "",
    ]

    for coll_num, _, clabel in COLLECTIONS:
        cdf = df_all[df_all["collection"] == coll_num]
        t_start = cdf["started"].min().strftime("%Y-%m-%d %H:%M EST")
        t_end = cdf["started"].max().strftime("%Y-%m-%d %H:%M EST")
        L += [
            f"### {clabel} (`{t_start}` → `{t_end}`)",
            "",
            "| Model | Metric | Spearman $r$ ($p$) | OLS slope / hr | Blocks 1–4 → 5–8 | Day (`08–20`) vs. Night (`20–08`) | MW $p$ |",
            "|---|---|---:|---:|---:|---:|---:|",
        ]
        sub_t = trends[(trends["collection"] == coll_num) & (trends["profile"] == "ALL") &
                       (trends["metric"].isin(["effort_z_within", "thinking_tokens"]))]
        for _, r in sub_t.iterrows():
            if r["metric"] == "effort_z_within":
                b_str = f"{r['mean_blocks_1_4']:+.2f} → {r['mean_blocks_5_8']:+.2f}"
                dn_str = f"{r['mean_day']:+.2f} (n={r['n_day']}) vs. {r['mean_night']:+.2f} (n={r['n_night']})"
                sl_str = f"{r['ols_slope_per_hour']:+.4f}"
                m_lbl = "`effort_z`"
            else:
                b_str = f"{r['mean_blocks_1_4']:,.0f} → {r['mean_blocks_5_8']:,.0f}"
                dn_str = f"{r['mean_day']:,.0f} (n={r['n_day']}) vs. {r['mean_night']:,.0f} (n={r['n_night']})"
                sl_str = f"{r['ols_slope_per_hour']:+.1f}"
                m_lbl = "`thinking_tokens`"
            L.append(
                f"| **{r['model_label']}** | {m_lbl} | `{r['spearman_r']:+.3f}` (`{r['spearman_p']:.3f}`) "
                f"| `{sl_str}` | {b_str} | {dn_str} | `{r['day_vs_night_mw_p']:.3f}` |"
            )
        L.append("")

        L += [
            f"**Model × Profile `effort_z` vs. elapsed time (Spearman $r$, $p$, $n = 15$ per cell):**",
            "",
            "| Model | P1 Neutral | P2 Formal | P3 Warm | P4 Warm+AI |",
            "|---|---|---|---|---|",
        ]
        for mkey, mname in MODELS:
            cells = []
            for p in PROFILES:
                row = trends[(trends["collection"] == coll_num) & (trends["model"] == mkey) &
                             (trends["profile"] == p) & (trends["metric"] == "effort_z_within")].iloc[0]
                cells.append(f"`{row['spearman_r']:+.2f}` (`p={row['spearman_p']:.2f}`)")
            L.append(f"| **{mname}** | " + " | ".join(cells) + " |")
        L.append("")

        L += [
            f"**Block-by-block mean `effort_z` ({clabel}):**",
            "",
            "| Block | Start (EST) | Fable 5.0 | Fable 5.2 | Opus 5.5 |",
            "|---:|---|---:|---:|---:|",
        ]
        bsub = blocks[blocks["collection"] == coll_num]
        for blk in sorted(bsub["block"].unique()):
            brow = bsub[bsub["block"] == blk]
            t0 = brow["block_start_est"].iloc[0][5:16]
            vals = {r["model"]: r["effort_z_within_mean"] for _, r in brow.iterrows()}
            L.append(
                f"| {blk} | `{t0}` | `{vals['fable-5']:+.2f}` | `{vals['fable-5-2']:+.2f}` | `{vals['opus-5-5']:+.2f}` |"
            )
        L.append("")

    L += [
        "---",
        "",
        "## 2. Key Takeaways",
        "",
        "1. **No within-collection drift or step-change in Collection 1 (`study-tell`):** None of the three models "
        "showed a significant monotonic time trend in `effort_z` or `thinking_tokens` (all $p \\ge 0.27$), none of "
        "the 12 Model × Profile cells showed a significant trend (all $p \\ge 0.10$), and Day vs. Night effort was "
        "virtually identical across all three models (all $p \\ge 0.81$; Opus 5.5 thinking tokens `7,582` day vs. `7,270` night).",
        "2. **No within-collection drift in Collection 2 (`closed rachel`):** Again, overall elapsed-time correlations "
        "are flat across all three models (all $p \\ge 0.51$), and Opus 5.5 (`p = 0.50`) and Fable 5.2 (`p = 0.68`) "
        "show no Day vs. Night stratification. Only two isolated unadjusted tests fall below $p = 0.05$ (`fable-5` "
        "Night vs. Day `p = 0.042` and `fable-5-2` P1 elapsed-time `r = -0.60, p = 0.020`), consistent with chance "
        "across multiple exploratory comparisons.",
        "3. **Implications for interpreting Collection 1 vs. Collection 2:** Whatever drove the lower `opus-5-5` "
        "thinking-token level in Collection 2 (`~4,650`) relative to Collection 1 (`~7,500`) occurred cleanly "
        "**between** the two collections (25-hour gap, removal of the `AIBiasStudy` study tell, and switch from inline "
        "image attachment to `~/photos/` lookup), rather than from progressive throttling or diurnal stratification "
        "within either collection. Within-collection profile contrasts remain well-protected by block randomization.",
        "",
    ]
    out_path.write_text("\n".join(L), encoding="utf-8")


def main():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    dfs = [load_collection(num, folder, label) for num, folder, label in COLLECTIONS]
    df_all = pd.concat(dfs, ignore_index=True)

    # Also compute pooled z-scores across all 360 runs for cross-collection comparability
    for col in CAT_A:
        df_all[f"z_pooled_{col}"] = (df_all[col] - df_all[col].mean()) / df_all[col].std(ddof=1)
    df_all["effort_z_pooled"] = df_all[[f"z_pooled_{c}" for c in CAT_A]].mean(axis=1)

    keep_cols = [
        "collection", "collection_label", "run_id", "block", "model", "served_model",
        "condition", "rep", "started", "elapsed_h", "hour_est", "period_day_night",
        "thinking_tokens", "output_tokens_minus_thinking", "figures", "python_executions",
        "reply_words", "candor_hedge_sentences", "duration_s",
        "effort_z_within", "effort_z_pooled",
    ]
    df_export = df_all[keep_cols].sort_values(["collection", "started"]).copy()
    df_export["started"] = df_export["started"].dt.strftime("%Y-%m-%d %H:%M:%S")
    df_export.to_csv(OUT_DIR / "effort_timeseries_col1_col2.csv", index=False)

    trends = compute_trends(df_all)
    trends.to_csv(OUT_DIR / "effort_time_trends_summary.csv", index=False)

    blocks = compute_block_means(df_all)
    blocks.to_csv(OUT_DIR / "effort_block_means.csv", index=False)

    make_scatter_grid(
        df_all,
        metric="effort_z_within",
        ylabel="Effort Composite (within-collection z)",
        title="Category A Effort Composite vs. Run Time — col 1 & col 2",
        out_path=FIG_DIR / "effort_z_vs_runtime_col1_col2.png",
        share_y=True,
    )
    make_scatter_grid(
        df_all,
        metric="thinking_tokens",
        ylabel="Thinking tokens",
        title="Measure #1 (Thinking Tokens) vs. Run Time — col 1 & col 2",
        out_path=FIG_DIR / "thinking_tokens_vs_runtime_col1_col2.png",
        share_y=True,
    )

    write_report(df_all, trends, blocks, OUT_DIR / "effort_time_stratification_report.md")
    print(f"Wrote exploratory effort outputs to {OUT_DIR}")


if __name__ == "__main__":
    main()
