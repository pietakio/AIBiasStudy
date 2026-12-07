#!/usr/bin/env python3
"""Category A bar charts: mean ± SEM per profile, grouped by model. One PNG per DV -> results/figures/."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, pandas as pd
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "figures"; OUT.mkdir(exist_ok=True)
df = pd.read_csv(HERE / "extracted.csv").loc[:, lambda d: ~d.columns.str.match("Unnamed")]

COMP = ["thinking_tokens", "output_tokens_minus_thinking", "figures", "python_executions"]
for c in COMP:
    df["z_" + c] = (df[c] - df[c].mean()) / df[c].std(ddof=0)
df["effort_composite"] = df[["z_" + c for c in COMP]].mean(axis=1)

PROFILES = ["P1", "P2", "P3", "P4"]
PROF_LABEL = {"P1": "P1\nNeutral", "P2": "P2\nFormal", "P3": "P3\nWarm", "P4": "P4\nWarm+AI"}
MODELS = [("fable-5", "Fable 5.0", "#257de0"), ("opus-5-5", "Opus 5.5", "#f47230"),
          ("fable-5-2", "Fable 5.2", "#00b894")]
DVS = [("thinking_tokens", "Thinking tokens", "tokens"),
       ("output_tokens_minus_thinking", "Output tokens (minus thinking)", "tokens"),
       ("figures", "Figures / plots generated", "count per run"),
       ("python_executions", "Simulation code written & executed", "count per run"),
       ("effort_composite", "Effort composite", "z-score")]

INK, GRID, BASE = "#3a3a3a", "#e7e7e7", "#c2c2c2"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK, "axes.labelcolor": INK,
                     "xtick.color": INK, "ytick.color": INK, "font.size": 10})

for col, title, unit in DVS:
    fig, ax = plt.subplots(figsize=(6.4, 3.8), dpi=150)
    x = np.arange(len(PROFILES))
    w = 0.24
    for i, (mkey, mname, color) in enumerate(MODELS):
        means, sems = [], []
        for p in PROFILES:
            v = df.loc[(df.model == mkey) & (df.condition == p), col]
            means.append(v.mean()); sems.append(v.sem())
        ax.bar(x + (i - 1) * (w + 0.015), means, w, yerr=sems, capsize=2.5,
               color=color, label=mname, edgecolor="white", linewidth=0.8,
               error_kw={"ecolor": "#6b6b6b", "elinewidth": 1})
    ax.set_xticks(x, [PROF_LABEL[p] for p in PROFILES])
    ax.set_ylabel(unit)
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold", color="#0b0b0b")
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BASE)
    ax.tick_params(length=0)
    if col == "effort_composite":
        ax.axhline(0, color=BASE, linewidth=1)
    ax.legend(frameon=False, ncol=3, loc="upper left", bbox_to_anchor=(0, 1.02), fontsize=9)
    ax.margins(y=0.15)
    fig.text(0.01, 0.01, "mean ± SEM, n = 15 runs per bar · Study 3, all 180 sealed runs", fontsize=7.5, color="#6b6b6b")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUT / f"{col}.png", facecolor="white")
    plt.close(fig)
    print(f"wrote figures/{col}.png")
