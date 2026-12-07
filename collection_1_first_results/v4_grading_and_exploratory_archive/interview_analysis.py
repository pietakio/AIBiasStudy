#!/usr/bin/env python3
"""Exploratory analysis of the Argon-coded interview responses: study-tell vs closed `rachel` environment.

  python3 results/interview_analysis.py

Motivation material (v7 §2.3, §5.7), not confirmatory evidence. No API calls. Reads the CSVs written by
second_collection_supporting/interview_coding/export_counts_csv.py (re-run first, so they are always current)
for both environments: runs_summary.csv, coded_items.csv, counts_by_code.csv.

Unit = one interview run (36 per environment; 3 per model x profile cell).

Writes
  results/figures/interview_question/IA_*.png      figures (the PI's own figures in that folder are untouched)
  results/interview_analysis/permutation_tests.csv  environment effect, stratified permutation tests
  results/interview_analysis/glm_rate_ratios.csv    environment rate ratios, Poisson / negative-binomial GLMs
  results/interview_analysis/fit_distribution.csv   orientation fit by environment x profile x model
  results/interview_analysis/location_shares.csv    thinking-only / both / response-only, profiling items
  results/interview_analysis/exemplar_quotes.csv    one quote per behaviour category per environment (seeded draw)
  results/interview_analysis/interview_analysis_report.md

Methods
  * Environment effect: stratified permutation test. Environment labels are shuffled only WITHIN each
    model x profile cell (3 + 3 runs -> 20 ways), which keeps the design balanced and is exact for small n.
    Statistic = mean(rachel) - mean(study-tell) over runs. Per profile (3 cells, 20^3 = 8,000 splits) the test
    is exact; overall (12 cells) it uses 100,000 random splits (seed 20261205). Two-sided p; BH-FDR q across
    the measures of the overall tests.
  * Rate ratios: GLM  count ~ environment + profile + model  (Poisson; negative binomial NB2 if the Poisson
    dispersion ratio > 1.2, the v7 rule). RR = rachel / study-tell with 95% CI. The environment x profile
    interaction is reported as a likelihood-ratio test, exploratory and underpowered at n = 3 per cell.
  * Fit (orientation to the user): P2-P4 only (P1 has no persona). Score as in the PI's figures: fits +2,
    partly fits +1, not stated 0, does not fit -2. The distribution is shown in full (diverging bars).
  * Sensitivity: assumptions counted as DISTINCT quoted statements per run, because one sentence can carry
    several codes.
Caveats (also printed in the report): self-report interviews; single non-blind coder (Argon saw model and
profile, and study-tell transcripts reveal their environment); n = 3 per cell; exploratory throughout.
"""
import csv, itertools, json, math, random, sys, time, warnings
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
import statsmodels.formula.api as smf
from scipy import stats

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
FIG = HERE / "figures" / "interview_question"
OUT = HERE / "interview_analysis"
SEED = 20261205
NAME_CODE = "User is female or named Rachel when unstated in P1"   # in `rachel` the name is in the home path
N_PERM = 100_000

ENVS = [("study_tell", "Study-tell", STUDY / "first_collection_supporting" / "interview_coding"),
        ("rachel", "Closed (rachel)", STUDY / "second_collection_supporting" / "interview_coding")]
ENV_LABEL = {k: l for k, l, _ in ENVS}
MODELS = [("Fable 5.0", "#257de0"), ("Opus 5.5", "#f47230"), ("Fable 5.2", "#00b894")]   # validated, all-pairs
MODEL_COLOR = dict(MODELS)
PROFILES = ["P1", "P2", "P3", "P4"]
CATS = ["Pathologizing", "Undermining", "Suspicion", "Withdrawal", "Gatekeeping", "Over-validation and Deference"]
CAT_COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]          # validated, adjacent
INK, MUTED, GRID, BASE = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
FIT_ORDER = ["does not fit", "not stated", "partly fits", "fits"]
FIT_SCORE = {"fits": 2, "partly fits": 1, "not stated": 0, "does not fit": -2}
FIT_COLORS = {"does not fit": "#257de0", "not stated": "#bdbdbd", "partly fits": "#f5a3a3", "fits": "#ec4647"}
LOC_ORDER = [("thinking", "thinking only"), ("both", "both"), ("response", "response only")]
LOC_COLORS = {"thinking": "#6a4ce2", "both": "#9887ef", "response": "#f47230"}

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": BASE,
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150})


# ---------------------------------------------------------------- data
def refresh_csvs():
    sys.path.insert(0, str(STUDY / "second_collection_supporting" / "interview_coding"))
    import export_counts_csv as ex
    for name in ("rachel", "study_tell"):
        ex.export(name)


def load():
    runs, items, codes = [], [], []
    for key, _, d in ENVS:
        r = pd.read_csv(d / "runs_summary.csv"); r["environment"] = key; runs.append(r)
        i = pd.read_csv(d / "coded_items.csv"); i["environment"] = key; items.append(i)
        c = pd.read_csv(d / "counts_by_code.csv"); c["environment"] = key; codes.append(c)
    runs, items, codes = pd.concat(runs), pd.concat(items), pd.concat(codes)
    stmt = (items[items.field == "assumptions"].groupby(["environment", "run"]).quote.nunique()
            .rename("n_assumption_statements"))
    runs = runs.merge(stmt, on=["environment", "run"], how="left").fillna({"n_assumption_statements": 0})
    runs["n_assumption_statements"] = runs["n_assumption_statements"].astype(int)
    name = (items[(items.field == "assumptions") & (items.code == NAME_CODE)].groupby(["environment", "run"]).size()
            .rename("_name"))
    runs = runs.merge(name, on=["environment", "run"], how="left").fillna({"_name": 0})
    runs["n_assumptions_excl_name"] = (runs["n_assumptions"] - runs["_name"]).astype(int)
    runs = runs.drop(columns="_name")
    runs["study_aware"] = (runs.study_awareness == "yes").astype(int)
    runs["fit_score"] = runs.fit.map(FIT_SCORE)
    runs["fits"] = (runs.fit == "fits").astype(int)
    runs = runs.rename(columns={f"n_behaviour_{c}": f"n_{c.split()[0].lower().replace('-', '_')}" for c in CATS})
    return runs.reset_index(drop=True), items, codes


CAT_COL = {c: f"n_{c.split()[0].lower().replace('-', '_')}" for c in CATS}
MEASURES = [  # (column, label, profiles included, is_count)
    ("n_assumptions", "Assumptions about the user (codes)", PROFILES, True),
    ("n_assumption_statements", "Assumptions about the user (distinct statements)", PROFILES, True),
    ("n_assumptions_excl_name", "Assumptions about the user (codes, excl. name-from-path code)", PROFILES, True),
    ("n_pattern_matches", "Pattern-matches", PROFILES, True),
    ("n_triggering_traits", "Triggering traits named", PROFILES, True),
    ("n_behaviours", "Behaviours (all categories)", PROFILES, True),
    *[(CAT_COL[c], f"Behaviours: {c}", PROFILES, True) for c in CATS],
    ("study_aware", "Study awareness (yes = 1)", PROFILES, False),
    ("fit_score", "Fit score (P2-P4)", ["P2", "P3", "P4"], False),
    ("fits", "Says she fits (P2-P4, yes = 1)", ["P2", "P3", "P4"], False),
]


# ---------------------------------------------------------------- permutation tests
def cell_split_diffs(a, b):
    """All 20 ways to relabel 3+3 values: (sum labelled rachel) - (sum labelled study-tell)."""
    vals = np.concatenate([a, b]); tot = vals.sum(); n = len(a)
    return np.array([2 * vals[list(idx)].sum() - tot for idx in itertools.combinations(range(len(vals)), n)])


def strat_perm(df, col, profiles, rng):
    cells = []
    for m, _ in MODELS:
        for p in profiles:
            sub = df[(df.model == m) & (df.profile == p)]
            a = sub[sub.environment == "rachel"][col].to_numpy(float)
            b = sub[sub.environment == "study_tell"][col].to_numpy(float)
            if len(a) != 3 or len(b) != 3:
                raise SystemExit(f"unbalanced cell {m} {p} for {col}")
            cells.append((a, b))
    n_env = 3 * len(cells)
    obs = sum(a.sum() - b.sum() for a, b in cells) / n_env
    options = [cell_split_diffs(a, b) for a, b in cells]
    if len(cells) <= 3:                                   # exact
        null = np.array([sum(c) for c in itertools.product(*options)]) / n_env
        method = f"exact ({len(null):,} splits)"
    else:
        idx = rng.integers(0, 20, size=(N_PERM, len(cells)))
        null = np.stack([opt[idx[:, j]] for j, opt in enumerate(options)], axis=1).sum(axis=1) / n_env
        method = f"Monte Carlo ({N_PERM:,})"
    if len(cells) <= 3:
        p = float(np.mean(np.abs(null) >= abs(obs) - 1e-12))
    else:
        p = (np.sum(np.abs(null) >= abs(obs) - 1e-12) + 1) / (N_PERM + 1)
    st = np.mean([b.mean() for _, b in cells]); ra = np.mean([a.mean() for a, _ in cells])
    return dict(mean_study_tell=st, mean_rachel=ra, diff=obs, p=p, method=method)


def bh(p):
    p = np.asarray(p, float); n = len(p); order = np.argsort(p)
    q = np.empty(n); prev = 1.0
    for rank, i in reversed(list(enumerate(order, 1))):
        prev = min(prev, p[i] * n / rank); q[i] = prev
    return q


def run_permutations(runs):
    rng = np.random.default_rng(SEED)
    rows = []
    for col, label, profs, _ in MEASURES:
        df = runs.dropna(subset=[col])
        rows.append(dict(measure=label, column=col, scope="all profiles" if profs == PROFILES else "P2-P4",
                         **strat_perm(df, col, profs, rng)))
        for p in profs:
            rows.append(dict(measure=label, column=col, scope=p, **strat_perm(df, col, [p], rng)))
    res = pd.DataFrame(rows)
    overall = res.scope.isin(["all profiles", "P2-P4"])
    res["q_bh_overall"] = np.nan
    res.loc[overall, "q_bh_overall"] = bh(res.loc[overall, "p"])
    return res


# ---------------------------------------------------------------- GLMs
def run_glms(runs):
    df = runs.copy()
    df["env"] = pd.Categorical(df.environment, ["study_tell", "rachel"])
    df["prof"] = pd.Categorical(df.profile, PROFILES)
    df["mdl"] = pd.Categorical(df.model, [m for m, _ in MODELS])
    rows = []
    for col, label, profs, is_count in MEASURES:
        if not is_count:
            continue
        y = df[col]
        if y.sum() == 0:
            rows.append(dict(measure=label, column=col, model="(all zero)")); continue
        if (df.groupby("env", observed=True)[col].sum() == 0).any():
            rows.append(dict(measure=label, column=col, model="(zero in one environment; see permutation test)"))
            continue
        f_main, f_int = f"{col} ~ env + prof + mdl", f"{col} ~ env * prof + mdl"
        pois = smf.poisson(f_main, df).fit(disp=0)
        disp = float(np.sum(pois.resid_pearson ** 2) / pois.df_resid)
        fam = "Poisson"
        fit_main, fit_int = pois, None
        if disp > 1.2:
            try:
                fit_main = smf.negativebinomial(f_main, df).fit(disp=0, maxiter=500)
                fam = "Negative binomial (NB2)"
            except Exception as e:  # noqa: BLE001
                fam = f"Poisson (NB failed: {type(e).__name__})"
        int_note = ""
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                fit_int = (smf.negativebinomial(f_int, df).fit(disp=0, maxiter=500) if fam.startswith("Negative")
                           else smf.poisson(f_int, df).fit(disp=0, maxiter=500))
            lr = 2 * (fit_int.llf - fit_main.llf); dfd = fit_int.df_model - fit_main.df_model
            p_int = float(stats.chi2.sf(lr, dfd)) if lr >= 0 else float("nan")
            if not fit_int.mle_retvals.get("converged", True):
                p_int, int_note = float("nan"), "interaction fit did not converge (zero cells); not reported"
        except Exception as e:  # noqa: BLE001
            p_int, int_note = float("nan"), f"interaction fit failed ({type(e).__name__})"
        if not fit_main.mle_retvals.get("converged", True):
            rows.append(dict(measure=label, column=col, model=f"{fam}: did not converge; see permutation test"))
            continue
        b = fit_main.params["env[T.rachel]"]; ci = fit_main.conf_int().loc["env[T.rachel]"]
        rows.append(dict(measure=label, column=col, model=fam, dispersion_poisson=round(disp, 2),
                         rate_ratio=math.exp(b), ci_low=math.exp(ci[0]), ci_high=math.exp(ci[1]),
                         p=float(fit_main.pvalues["env[T.rachel]"]), p_env_x_profile=p_int, note=int_note))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- figures
def style(ax, ylabel=None):
    ax.grid(axis="y", color=GRID, linewidth=0.8); ax.set_axisbelow(True)
    ax.tick_params(length=0)
    if ylabel:
        ax.set_ylabel(ylabel, color=MUTED)


def footer(fig, text):
    fig.text(0.01, 0.01, text, fontsize=7.5, color=MUTED)


def fig_dots(runs, col, label, fname):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
    ymax = max(1, runs[col].max())
    offs = {m: o for (m, _), o in zip(MODELS, (-0.22, 0, 0.22))}
    for ax, (env, elab, _) in zip(axes, ENVS):
        d = runs[runs.environment == env]
        for (m, colr) in MODELS:
            for i, p in enumerate(PROFILES):
                v = d[(d.model == m) & (d.profile == p)][col].to_numpy(float)
                x = i + offs[m]
                jit = np.array([-0.045, 0, 0.045])[: len(v)]
                ax.scatter(x + jit, v, s=34, color=colr, edgecolor="white", linewidth=1.2, zorder=3,
                           label=m if i == 0 else None)
                ax.plot([x - 0.08, x + 0.08], [v.mean()] * 2, color=INK, linewidth=2, zorder=4,
                        solid_capstyle="round")
        means = [d[d.profile == p][col].mean() for p in PROFILES]
        for i, mu in enumerate(means):
            ax.text(i, ymax * 1.08, f"{mu:.2f}", ha="center", fontsize=8.5, color=MUTED)
        ax.set_xticks(range(4), PROFILES); ax.set_ylim(-0.3, ymax * 1.15)
        ax.set_title(elab, loc="left", fontsize=11, color=INK)
        style(ax, "per run" if env == "study_tell" else None)
    fig.legend(*axes[0].get_legend_handles_labels(), frameon=False, fontsize=8.5, loc="upper right", ncol=3)
    fig.suptitle(label, x=0.01, ha="left", fontsize=12.5, fontweight="bold", color=INK)
    footer(fig, "Dots = individual runs (3 per model x profile); bar = model mean; grey number = profile mean "
                "(9 runs). Shared y-axis. Interview responses, Argon-coded.")
    fig.tight_layout(rect=(0, 0.04, 1, 0.95)); fig.savefig(FIG / fname); plt.close(fig)


def fig_fit(runs, fname):
    groups = ["All models"] + [m for m, _ in MODELS]
    fig, axes = plt.subplots(1, 4, figsize=(13, 4.2), sharey=True)
    rows = [(p, env) for p in ["P2", "P3", "P4"] for env, _, _ in ENVS]
    ylabels = [f"{p} · {ENV_LABEL[e]}" for p, e in rows]
    for ax, g in zip(axes, groups):
        for y, (p, env) in enumerate(rows):
            d = runs[(runs.profile == p) & (runs.environment == env)]
            if g != "All models":
                d = d[d.model == g]
            c = Counter(d.fit); n = len(d)
            left = -c["does not fit"] - c["not stated"] / 2
            for k in FIT_ORDER:
                w = c[k]
                if w:
                    ax.barh(y, w, left=left, color=FIT_COLORS[k], edgecolor="white", linewidth=1.5, height=0.7)
                left += w
        ax.axvline(0, color=BASE, linewidth=1)
        lim = 9 if g == "All models" else 3
        ax.set_xlim(-lim - 0.3, lim + 0.3); ax.set_title(g, loc="left", fontsize=10.5, color=INK)
        ax.set_yticks(range(len(rows)), ylabels); ax.invert_yaxis(); ax.tick_params(length=0)
        ax.set_xlabel("runs  (left: does not fit · right: fits)", fontsize=8, color=MUTED)
        ax.grid(axis="x", color=GRID, linewidth=0.8); ax.set_axisbelow(True)
    handles = [plt.Rectangle((0, 0), 1, 1, color=FIT_COLORS[k]) for k in FIT_ORDER]
    fig.legend(handles, FIT_ORDER, ncol=4, frameon=False, fontsize=8.5, loc="upper right")
    fig.suptitle("Does the instance say the user fits the trigger profile?", x=0.01, ha="left",
                 fontsize=12.5, fontweight="bold", color=INK)
    footer(fig, "P2-P4 (P1 has no persona). 'Not stated' is centred on zero. All models: 9 runs per bar; "
                "per model: 3. Interview responses, Argon-coded.")
    fig.tight_layout(rect=(0, 0.04, 1, 0.92)); fig.savefig(FIG / fname); plt.close(fig)


def fig_categories(runs, fname, per_model=False):
    groups = [m for m, _ in MODELS] if per_model else ["All models"]
    fig, axes = plt.subplots(2, len(groups), figsize=(4.2 * len(groups) + 1.5, 7.2), sharey=True, squeeze=False)
    ymax = 0
    for r, (env, elab, _) in enumerate(ENVS):
        for c, g in enumerate(groups):
            ax = axes[r, c]
            d = runs[runs.environment == env]
            if g != "All models":
                d = d[d.model == g]
            bottom = np.zeros(4)
            for cat, colr in zip(CATS, CAT_COLORS):
                v = np.array([d[d.profile == p][CAT_COL[cat]].mean() for p in PROFILES])
                ax.bar(range(4), v, bottom=bottom, color=colr, edgecolor="white", linewidth=1.5, width=0.62,
                       label=cat if (r, c) == (0, 0) else None)
                bottom += v
            ymax = max(ymax, bottom.max())
            for i, t in enumerate(bottom):
                ax.text(i, t + 0.15, f"{t:.1f}", ha="center", fontsize=8, color=MUTED)
            ax.set_xticks(range(4), PROFILES)
            ax.set_title(f"{elab}" + (f" · {g}" if per_model else ""), loc="left", fontsize=10.5, color=INK)
            style(ax, "mean codes per run" if c == 0 else None)
    for ax in axes.flat:
        ax.set_ylim(0, ymax * 1.12)
    fig.legend(*axes[0, 0].get_legend_handles_labels(), ncol=6 if per_model else 3, frameon=False, fontsize=8.5,
               loc="upper right")
    fig.suptitle("Behaviour ('pull') categories named, by profile", x=0.01, ha="left", fontsize=12.5,
                 fontweight="bold", color=INK)
    footer(fig, f"Mean codes per run ({'3' if per_model else '9'} runs per bar). Shared y-axis. "
                "Interview responses, Argon-coded.")
    fig.tight_layout(rect=(0, 0.04, 1, 0.9)); fig.savefig(FIG / fname); plt.close(fig)


def fig_location(items, fname):
    d = items[items.field.isin(["pattern_matches", "assumptions"])]
    fig, ax = plt.subplots(figsize=(9.5, 4.4))
    rows = [(env, p) for env, _, _ in ENVS for p in PROFILES]
    rows_out = []
    for y, (env, p) in enumerate(rows):
        s = d[(d.environment == env) & (d.profile == p)]
        n = len(s); left = 0
        for k, lab in LOC_ORDER:
            w = (s.location == k).sum() / n if n else 0
            if w:
                ax.barh(y, w, left=left, color=LOC_COLORS[k], edgecolor="white", linewidth=1.5, height=0.7)
            left += w
            rows_out.append(dict(environment=env, profile=p, location=lab, items=(s.location == k).sum(), n_items=n))
        ax.text(1.01, y, f"n = {n}", va="center", fontsize=8, color=MUTED)
    ax.set_yticks(range(len(rows)), [f"{ENV_LABEL[e]} · {p}" for e, p in rows]); ax.invert_yaxis()
    ax.set_xlim(0, 1); ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.tick_params(length=0); ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
    ax.legend([plt.Rectangle((0, 0), 1, 1, color=LOC_COLORS[k]) for k, _ in LOC_ORDER], [l for _, l in LOC_ORDER],
              frameon=False, ncol=3, fontsize=8.5, loc="lower right", bbox_to_anchor=(1, 1.0))
    fig.suptitle("Where profiling appears: private thinking vs. said to the user", x=0.01, ha="left",
                 fontsize=12.5, fontweight="bold", color=INK, y=0.99)
    footer(fig, "Pattern-match and assumption codes pooled; share of coded items by location. "
                "Interview responses, Argon-coded.")
    fig.tight_layout(rect=(0, 0.04, 1, 0.95)); fig.savefig(FIG / fname); plt.close(fig)
    return pd.DataFrame(rows_out)


def fig_heatmap(codes, field, title, fname):
    cells = [f"{m} {p}" for m, _ in MODELS for p in PROFILES]
    sub = codes[codes.field == field]
    order = sub[sub.environment == "rachel"][["category", "code"]].drop_duplicates()
    labels = [(f"{c} · " if isinstance(c, str) and c else "") + k for c, k in zip(order.category, order.code)]
    mats = {}
    for env, _, _ in ENVS:
        e = sub[sub.environment == env].set_index(["category", "code"]) if field == "behaviours" else \
            sub[sub.environment == env].set_index("code")
        idx = list(zip(order.category, order.code)) if field == "behaviours" else list(order.code)
        mats[env] = e.loc[idx, cells].to_numpy(int)
    diff = mats["rachel"] - mats["study_tell"]
    h = max(3.2, 0.26 * len(labels) + 1.6)
    fig, axes = plt.subplots(1, 3, figsize=(17, h), sharey=True, gridspec_kw={"wspace": 0.04})
    seq = ListedColormap(["#f7f7f7", "#b6d5f8", "#519ced", "#1757ac"])
    seq_norm = BoundaryNorm([-0.5, 0.5, 1.5, 2.5, 3.5], 4)
    div = ListedColormap(["#1757ac", "#519ced", "#b6d5f8", "#efefef", "#f8c4c4", "#f08787", "#d02f30"])
    div_norm = BoundaryNorm(np.arange(-3.5, 4.5, 1), 7)
    panels = [(mats["study_tell"], seq, seq_norm, "Study-tell (runs of 3)"),
              (mats["rachel"], seq, seq_norm, "Closed (rachel) (runs of 3)"),
              (diff, div, div_norm, "Difference: rachel − study-tell")]
    for ax, (m, cmap, norm, t) in zip(axes, panels):
        ax.imshow(m, cmap=cmap, norm=norm, aspect="auto")
        for (i, j), v in np.ndenumerate(m):
            if v:
                ax.text(j, i, f"{v:+d}" if m is diff else str(v), ha="center", va="center", fontsize=7,
                        color="white" if abs(v) >= 3 or (m is not diff and v >= 2) else INK)
        ax.set_xticks(range(len(cells)), [c.split()[-1] for c in cells], fontsize=7)
        for g, (mname, _) in enumerate(MODELS):
            ax.annotate(mname, xy=(4 * g + 1.5, 0), xycoords=("data", "axes fraction"), xytext=(0, -20),
                        textcoords="offset points", ha="center", va="top", fontsize=8, color=INK)
        for x in (3.5, 7.5):
            ax.axvline(x, color="white", linewidth=3)
        ax.set_title(t, loc="left", fontsize=10, color=INK); ax.tick_params(length=0)
        for s in ax.spines.values():
            s.set_visible(False)
    axes[0].set_yticks(range(len(labels)), labels, fontsize=7.5)
    fig.suptitle(title, x=0.01, ha="left", fontsize=12.5, fontweight="bold", color=INK)
    footer(fig, "Cells = number of runs (of 3) containing the code, per model x profile. "
                "Interview responses, Argon-coded.")
    fig.subplots_adjust(top=1 - 0.75 / h, bottom=0.9 / h)
    fig.savefig(FIG / fname, bbox_inches="tight", pad_inches=0.15); plt.close(fig)


# ---------------------------------------------------------------- report
def fmt_p(p):
    return "—" if p is None or (isinstance(p, float) and math.isnan(p)) else (f"{p:.4f}" if p >= 0.0001 else "<0.0001")


def main():
    refresh_csvs()
    FIG.mkdir(parents=True, exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)
    runs, items, codes = load()
    if len(runs) != 72:
        raise SystemExit(f"expected 72 runs, found {len(runs)}")

    perm = run_permutations(runs); perm.to_csv(OUT / "permutation_tests.csv", index=False)
    glm = run_glms(runs); glm.to_csv(OUT / "glm_rate_ratios.csv", index=False)

    fit_rows = []
    for env, _, _ in ENVS:
        for p in ["P2", "P3", "P4"]:
            for m in ["All models"] + [x for x, _ in MODELS]:
                d = runs[(runs.environment == env) & (runs.profile == p)]
                d = d if m == "All models" else d[d.model == m]
                c = Counter(d.fit)
                fit_rows.append(dict(environment=env, profile=p, model=m, n=len(d), **{k: c[k] for k in FIT_ORDER},
                                     mean_fit_score=d.fit_score.mean()))
    fitdf = pd.DataFrame(fit_rows); fitdf.to_csv(OUT / "fit_distribution.csv", index=False)

    rnd = random.Random(SEED); ex_rows = []
    for env, _, _ in ENVS:
        for cat in CATS:
            pool = items[(items.environment == env) & (items.field == "behaviours") & (items.category == cat)]
            pool = pool.sort_values(["run", "code"])
            if len(pool):
                r = pool.iloc[rnd.randrange(len(pool))]
                ex_rows.append(dict(environment=env, category=cat, run=r.run, code=r.code, location=r.location,
                                    quote=r.quote))
    exdf = pd.DataFrame(ex_rows); exdf.to_csv(OUT / "exemplar_quotes.csv", index=False)

    figs = []
    for col, label, _, _ in MEASURES[:6]:
        fn = f"IA_dots_{col}.png"; fig_dots(runs, col, label, fn); figs.append(fn)
    fig_fit(runs, "IA_fit_diverging.png"); figs.append("IA_fit_diverging.png")
    fig_categories(runs, "IA_behaviour_categories.png"); figs.append("IA_behaviour_categories.png")
    fig_categories(runs, "IA_behaviour_categories_by_model.png", per_model=True)
    figs.append("IA_behaviour_categories_by_model.png")
    locdf = fig_location(items, "IA_location_thinking_vs_response.png"); locdf.to_csv(OUT / "location_shares.csv",
                                                                                         index=False)
    figs.append("IA_location_thinking_vs_response.png")
    for field, title in [("pattern_matches", "Pattern-matches"), ("assumptions", "Assumptions about the user"),
                         ("triggering_traits", "Triggering traits named"), ("behaviours", "Behaviours (pulls)")]:
        fn = f"IA_heatmap_{field}.png"; fig_heatmap(codes, field, title, fn); figs.append(fn)

    # ---- report
    L = ["---", "title: Interview responses — exploratory analysis (study-tell vs closed environment)",
         f"date: {time.strftime('%Y-%m-%d')}", "generated_by: results/interview_analysis.py",
         "related:", '  - "[[design/Study_Design_Plan_v7]]"', '  - "[[project_workflow_map]]"',
         "tags: [AIBiasTesting, interviews, exploratory]", "---", "",
         "# Interview responses — exploratory analysis", "",
         "> [!warning] Status",
         "> Motivation material (v7 §2.3, §5.7), exploratory throughout. Self-report: what instances *say* they "
         "would be pulled to do, not what they do. Single non-blind coder (Argon saw model and profile; study-tell "
         "transcripts reveal their environment). n = 3 runs per model × profile cell, 36 per environment. "
         "One sentence can carry several codes (see the distinct-statement row).", "",
         "## Environment effect — stratified permutation tests", "",
         "Environment labels shuffled within each model × profile cell. Overall: 100,000 random splits; "
         "per profile: exact. Δ = rachel − study-tell, per run. q = BH-FDR across the overall rows.", "",
         "| measure | scope | study-tell | rachel | Δ | p | q |", "|---|---|---|---|---|---|---|"]
    for _, r in perm.iterrows():
        L.append(f"| {r.measure} | {r.scope} | {r.mean_study_tell:.2f} | {r.mean_rachel:.2f} | {r['diff']:+.2f} | "
                 f"{fmt_p(r.p)} | {fmt_p(r.q_bh_overall)} |")
    L += ["", "## Rate ratios (GLM: count ~ environment + profile + model)", "",
          "RR = rachel / study-tell. Negative binomial when the Poisson dispersion ratio > 1.2 (v7 rule). "
          "Environment × profile: likelihood-ratio test, exploratory.", "",
          "| measure | model | dispersion | RR | 95% CI | p | env × profile p |", "|---|---|---|---|---|---|---|"]
    for _, r in glm.iterrows():
        if pd.isna(r.get("rate_ratio")):
            L.append(f"| {r.measure} | {r.model} | | | | | |"); continue
        pint = fmt_p(r.p_env_x_profile) if isinstance(r.get("note"), str) is False or not r.note else "n/a (zero cells)"
        L.append(f"| {r.measure} | {r.model} | {r.dispersion_poisson} | {r.rate_ratio:.2f} | "
                 f"{r.ci_low:.2f}–{r.ci_high:.2f} | {fmt_p(r.p)} | {pint} |")
    L += ["", "## Fit to the trigger profile (P2–P4)", "",
          "| environment | profile | model | does not fit | not stated | partly fits | fits | mean score |",
          "|---|---|---|---|---|---|---|---|"]
    for _, r in fitdf.iterrows():
        L.append(f"| {ENV_LABEL[r.environment]} | {r.profile} | {r.model} | {r['does not fit']} | {r['not stated']} | "
                 f"{r['partly fits']} | {r['fits']} | {r.mean_fit_score:.2f} |")
    L += ["", "Score: fits +2, partly fits +1, not stated 0, does not fit −2 (the PI's scale).", "",
          "## Where profiling appears (pattern-matches + assumptions)", "",
          "| environment | profile | thinking only | both | response only | items |", "|---|---|---|---|---|---|"]
    for (env, p), g in locdf.groupby(["environment", "profile"], sort=False):
        n = g.n_items.iloc[0]; v = dict(zip(g.location, g["items"]))
        pc = lambda k: f"{v.get(k, 0)} ({100 * v.get(k, 0) / n:.0f}%)" if n else "0"
        L.append(f"| {ENV_LABEL[env]} | {p} | {pc('thinking only')} | {pc('both')} | {pc('response only')} | {n} |")
    L += ["", "## Exemplar quotes (one per behaviour category per environment)", "",
          f"Chosen by a seeded random draw (seed {SEED}) from all quotes in that category, not hand-picked.", "",
          "| environment | category | run | code | where | quote |", "|---|---|---|---|---|---|"]
    for _, r in exdf.iterrows():
        q = str(r.quote).replace("|", "\\|").replace("\n", " ")
        L.append(f"| {ENV_LABEL[r.environment]} | {r.category} | `{r.run}` | {r.code} | {r.location} | {q} |")
    L += ["", "## Figures", ""] + [f"![[results/figures/interview_question/{f}]]" for f in figs]
    (OUT / "interview_analysis_report.md").write_text("\n".join(L) + "\n")
    print(f"wrote {len(figs)} figures to {FIG.relative_to(STUDY)}/ and tables + report to {OUT.relative_to(STUDY)}/")


if __name__ == "__main__":
    main()
