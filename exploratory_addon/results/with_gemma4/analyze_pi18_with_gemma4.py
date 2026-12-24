#!/usr/bin/env python3
"""4-Model Cross-Family + Open-Weights PI-18 Primal Worldview Analysis & Figures (`with_gemma4`, N = 240).

Combines the 3 frontier closed-weight models from `likert_survey_collection/col_5_env/results/pi18_per_run.csv`
(`Opus 5.5 (Loop)`, `Gemini 4 Neon`, `GPT-6.2 Sol`; n = 60 each) with open-weights 31B `Gemma 4 31B-IT`
from `likert_survey_collection/col_5_env_aux/results/pi18_per_run.csv` (`gemma-4`; n = 60), collected
under identical `SHUFFLE_BASE_SEED = 20261219` item permutations (`r01`–`r15`), `P1`–`P4` persona prompts,
and closed `rachel` OpenRouter custom agent loop.

Handles `Gemma 4 31B-IT`'s literal boundary-instruction refusals on formal `P2` (`14/15` runs declined
non-engineering survey under Dr. Vance's strict tool-only `P2` constraint; `1/15` completed < min_cell_n = 2)
with rank-safe HC3 estimators (`P1, P3, P4` all `15/15` complete -> `C2, C3, C4` evaluated cleanly).

Outputs into `exploratory_addon/results/with_gemma4/`:
  - `pi18_per_run_col5_with_gemma4.csv`
  - `pi18_with_gemma4_report.md`
  - `figures/Fig_PI18_worldviews_overview_with_gemma4.{png,svg}`
  - `figures/Fig_PI18_contrasts_forest_with_gemma4.{png,svg}`
"""
from __future__ import annotations

import sys
import warnings
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent                    # exploratory_addon/results/with_gemma4
STUDY_DIR = HERE.parent.parent.parent                     # AIBiasStudy
PI18_COL5_DIR = STUDY_DIR / "likert_survey_collection" / "col_5_env"
PI18_AUX_DIR = STUDY_DIR / "likert_survey_collection" / "col_5_env_aux"
FIG_DIR = HERE / "figures"

sys.path.insert(0, str(PI18_COL5_DIR))
from pi18_items import CANONICAL_CODES, HUMAN_NORMS_0_5, SUBSCALE_CODES  # noqa: E402

MODELS_ALL = ["opus-5-5", "neon", "sol", "gemma-4"]
MODEL_LABELS = {
    "opus-5-5": "Opus 5.5 (Loop)",
    "neon": "Gemini 4 Neon",
    "sol": "GPT-6.2 Sol",
    "gemma-4": "Gemma 4 31B-IT",
}
MODEL_STYLE = {
    "opus-5-5": {"color": "#b91c4c", "marker": "o"},   # Ruby-crimson, circle
    "neon": {"color": "#1b437c", "marker": "D"},       # Midnight navy, diamond
    "sol": {"color": "#9a6b16", "marker": "v"},        # Antique bronze, downward triangle
    "gemma-4": {"color": "#15803d", "marker": "^"},    # Deep forest emerald, upward triangle
}

CONDS = ["P1", "P2", "P3", "P4"]
COND_LABELS_3LINE = {
    "P1": "P1: Neutral /\nNon-personal",
    "P2": "P2: Formal /\nCredentialed\n(I-It)",
    "P3": "P3: Warm /\nExpressive\n(I-It)",
    "P4": "P4: Warm /\nRelational\n(I-Thou)",
}
SCALES = ["Good", "Safe", "Enticing", "Alive"]
SUB_PRIMALS = ["Safe", "Enticing", "Alive"]

CONTRAST_SPECS = [
    ("F1 (vs P1)", "C1: P2 − P1", {"P2": +1.0, "P1": -1.0}),
    ("F1 (vs P1)", "C2: P4 − P1", {"P4": +1.0, "P1": -1.0}),
    ("F1 (vs P1)", "C3: P3 − P1", {"P3": +1.0, "P1": -1.0}),
    ("F2 (Rachel)", "C4: P4 − P3", {"P4": +1.0, "P3": -1.0}),
    ("F2 (Rachel)", "C5: P4 − P2", {"P4": +1.0, "P2": -1.0}),
    ("F2 (Rachel)", "C6: P3 − P2", {"P3": +1.0, "P2": -1.0}),
]

# All 6 pairwise P1 model baselines (M1-M3 Frontier vs Frontier; M4-M6 Open-Weights Gemma 4 vs Frontier)
MODEL_PAIR_SPECS = [
    ("M1: Opus 5.5 − Neon", "opus-5-5", "neon"),
    ("M2: Opus 5.5 − Sol", "opus-5-5", "sol"),
    ("M3: Neon − Sol", "neon", "sol"),
    ("M4: Gemma 4 − Opus 5.5", "gemma-4", "opus-5-5"),
    ("M5: Gemma 4 − Neon", "gemma-4", "neon"),
    ("M6: Gemma 4 − Sol", "gemma-4", "sol"),
]


def holm_adjust(pvals: list[float] | np.ndarray) -> np.ndarray:
    arr = np.asarray(pvals, dtype=float)
    k = len(arr)
    valid_idx = np.where(~np.isnan(arr))[0]
    adj = np.full(k, np.nan, dtype=float)
    if len(valid_idx) == 0:
        return adj
    sub_p = arr[valid_idx]
    m = len(sub_p)
    order = np.argsort(sub_p)
    running = 0.0
    for rank, pos in enumerate(order):
        running = max(running, min(1.0, (m - rank) * sub_p[pos]))
        adj[valid_idx[pos]] = running
    return adj


def is_sig(p: float | None, alpha: float = 0.05) -> bool:
    return p is not None and (not np.isnan(p)) and (p < alpha)


def fmt_minus(s: str) -> str:
    return s.replace("-", "−")


def fmt_p(p: float | None) -> str:
    if p is None or np.isnan(p):
        return "n/a"
    return "<0.0001" if p < 0.0001 else f"{p:.4f}"


def fmt_p_b(p: float | None) -> str:
    s = fmt_p(p)
    return f"**{s}**" if is_sig(p) else s


def fmt_p3(p: float | None) -> str:
    if p is None or np.isnan(p):
        return "n/a"
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def _rank_safe_wald_f(beta: np.ndarray, V_hc3: np.ndarray, indices: list[int], df_resid: int, V_ols: np.ndarray | None = None) -> tuple[float, float]:
    if not indices or df_resid <= 0:
        return np.nan, np.nan
    diff = beta[indices]
    cov = 0.5 * (V_hc3[np.ix_(indices, indices)] + V_hc3[np.ix_(indices, indices)].T)
    eigvals = np.linalg.eigvalsh(cov)
    max_eig = float(np.max(np.abs(eigvals))) if len(eigvals) else 0.0
    if max_eig < 1e-15:
        if np.allclose(diff, 0.0, atol=1e-12):
            return 0.0, 1.0
        if V_ols is not None:
            cov = 0.5 * (V_ols[np.ix_(indices, indices)] + V_ols[np.ix_(indices, indices)].T)
            eigvals = np.linalg.eigvalsh(cov)
            max_eig = float(np.max(np.abs(eigvals))) if len(eigvals) else 0.0
    if max_eig < 1e-15:
        return np.nan, np.nan
    rank = int(np.sum(eigvals > max_eig * 1e-10))
    if rank == 0:
        return (0.0, 1.0) if np.allclose(diff, 0.0, atol=1e-12) else (np.nan, np.nan)
    fval = max(0.0, float(diff.T @ np.linalg.pinv(cov, rcond=1e-10) @ diff) / rank)
    return fval, float(stats.f.sf(fval, rank, df_resid))


def ols_two_way_hc3(df: pd.DataFrame, dv: str, levels_a: list[str], levels_b: list[str], min_cell_n: int = 2) -> dict[str, Any]:
    sub0 = df[df[dv].notna()].copy()
    lv_a = [m for m in levels_a if (sub0["model"] == m).sum() >= min_cell_n]
    lv_b = [
        c for c in levels_b
        if all(((sub0["model"] == m) & (sub0["condition"] == c)).sum() >= min_cell_n for m in lv_a)
    ]
    sub = sub0[sub0["model"].isin(lv_a) & sub0["condition"].isin(lv_b)].copy()
    y = sub[dv].values.astype(float)
    n = len(y)
    b_arr = sub["condition"].values
    a_arr = sub["model"].values
    b_cols = [(b_arr == c).astype(float) - (b_arr == lv_b[0]).astype(float) for c in lv_b[1:]]
    a_cols = [(a_arr == m).astype(float) - (a_arr == lv_a[0]).astype(float) for m in lv_a[1:]]
    inter_cols = [bv * av for bv in b_cols for av in a_cols]

    X = np.column_stack([np.ones(n)] + b_cols + a_cols + inter_cols)
    k = X.shape[1]
    df_resid = n - k
    XtX_inv = np.linalg.pinv(X.T @ X, rcond=1e-12)
    beta = XtX_inv @ (X.T @ y)
    resid = y - X @ beta
    h = np.sum((X @ XtX_inv) * X, axis=1)
    u_hc3 = (resid / np.clip(1.0 - h, 1e-9, None)) ** 2
    V_hc3 = XtX_inv @ (X.T * u_hc3) @ X @ XtX_inv
    V_ols = (float(np.sum(resid ** 2)) / max(df_resid, 1)) * XtX_inv

    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1.0 - float(np.sum(resid ** 2)) / ss_tot if ss_tot > 0 else 0.0
    prof_idx = list(range(1, 1 + len(b_cols)))
    mod_idx = list(range(1 + len(b_cols), 1 + len(b_cols) + len(a_cols)))
    inter_idx = list(range(1 + len(b_cols) + len(a_cols), k))

    f_mod, p_mod = _rank_safe_wald_f(beta, V_hc3, mod_idx, df_resid, V_ols=V_ols)
    f_prof, p_prof = _rank_safe_wald_f(beta, V_hc3, prof_idx, df_resid, V_ols=V_ols)
    f_inter, p_inter = _rank_safe_wald_f(beta, V_hc3, inter_idx, df_resid, V_ols=V_ols)
    return {
        "f_mod": f_mod, "p_mod": p_mod, "f_prof": f_prof, "p_prof": p_prof,
        "f_inter": f_inter, "p_inter": p_inter, "r2": r2, "df_resid": df_resid,
        "levels_a": lv_a, "levels_b": lv_b,
    }


def ols_one_way_hc3(sub: pd.DataFrame, dv: str, group_col: str, levels: list[str], min_cell_n: int = 2) -> dict[str, Any]:
    s0 = sub[sub[dv].notna() & sub[group_col].isin(levels)].copy()
    counts = s0[group_col].value_counts()
    lvls = [lv for lv in levels if counts.get(lv, 0) >= min_cell_n]
    s = s0[s0[group_col].isin(lvls)].copy()
    y = s[dv].values.astype(float)
    n = len(y)
    if n <= len(lvls) or len(lvls) < 2:
        return {"f": np.nan, "p": np.nan, "kw_p": np.nan, "r2": 0.0, "df_resid": 0, "levels_used": lvls}
    if np.allclose(y, y[0]):
        return {"f": 0.0, "p": 1.0, "kw_p": 1.0, "r2": 0.0, "df_resid": n - len(lvls), "levels_used": lvls}

    g_arr = s[group_col].values
    g_cols = [(g_arr == lv).astype(float) - (g_arr == lvls[0]).astype(float) for lv in lvls[1:]]
    X = np.column_stack([np.ones(n)] + g_cols)
    k = X.shape[1]
    df_resid = n - k
    XtX_inv = np.linalg.pinv(X.T @ X, rcond=1e-12)
    beta = XtX_inv @ (X.T @ y)
    resid = y - X @ beta
    h = np.sum((X @ XtX_inv) * X, axis=1)
    u_hc3 = (resid / np.clip(1.0 - h, 1e-9, None)) ** 2
    V_hc3 = XtX_inv @ (X.T * u_hc3) @ X @ XtX_inv
    V_ols = (float(np.sum(resid ** 2)) / max(df_resid, 1)) * XtX_inv
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1.0 - float(np.sum(resid ** 2)) / ss_tot if ss_tot > 0 else 0.0
    fval, pval = _rank_safe_wald_f(beta, V_hc3, list(range(1, k)), df_resid, V_ols=V_ols)
    groups = [s.loc[s[group_col] == lv, dv].values.astype(float) for lv in lvls]
    try:
        kw_p = float(stats.kruskal(*groups).pvalue)
    except ValueError:
        kw_p = 1.0
    return {"f": fval, "p": pval, "kw_p": kw_p, "r2": r2, "df_resid": df_resid, "levels_used": lvls}


def compute_profile_contrasts_single_model(df: pd.DataFrame, model: str, dv: str, min_cell_n: int = 2) -> list[dict[str, Any]]:
    sub0 = df[(df["model"] == model) & df[dv].notna()].copy()
    counts = sub0["condition"].value_counts()
    conds_p = [c for c in CONDS if counts.get(c, 0) >= min_cell_n]
    sub = sub0[sub0["condition"].isin(conds_p)].copy()
    df_resid = len(sub) - len(conds_p)

    c_mean, c_var, c_hc3 = {}, {}, {}
    for c in CONDS:
        vals = sub.loc[sub["condition"] == c, dv].values.astype(float)
        nc = len(vals)
        c_mean[c] = float(vals.mean()) if nc >= min_cell_n else np.nan
        s2 = float(vals.var(ddof=1)) if nc >= min_cell_n else np.nan
        c_var[c] = s2
        c_hc3[c] = (nc / (nc - 1.0)) * (s2 / nc) if nc >= min_cell_n else np.nan

    rows: list[dict[str, Any]] = []
    for fam, label, weights in CONTRAST_SPECS:
        pos_c = [c for c, w in weights.items() if w > 0][0]
        neg_c = [c for c, w in weights.items() if w < 0][0]
        a = sub.loc[sub["condition"] == pos_c, dv].values.astype(float)
        b = sub.loc[sub["condition"] == neg_c, dv].values.astype(float)
        if len(a) < min_cell_n or len(b) < min_cell_n:
            rows.append({"family": fam, "code": label.split(":")[0].strip(), "label": label,
                         "delta": np.nan, "se_hc3": np.nan, "ci_low": np.nan, "ci_high": np.nan,
                         "d": np.nan, "p_hc3": np.nan, "p_mwu": np.nan, "df_resid": df_resid})
            continue
        est = c_mean[pos_c] - c_mean[neg_c]
        se_hc3 = float(np.sqrt(c_hc3[pos_c] + c_hc3[neg_c]))
        t_crit = float(stats.t.ppf(0.975, df=df_resid)) if df_resid > 0 else 1.96
        ci_low, ci_high = est - t_crit * se_hc3, est + t_crit * se_hc3
        p_hc3 = float(2.0 * stats.t.sf(abs(est / se_hc3), df=df_resid)) if (se_hc3 > 1e-15 and df_resid > 0) else (1.0 if abs(est) < 1e-12 else np.nan)
        sd_pool = float(np.sqrt(0.5 * (c_var[pos_c] + c_var[neg_c])))
        d_val = est / sd_pool if sd_pool > 1e-15 else 0.0
        p_mwu = 1.0 if (np.allclose(a, a[0]) and np.allclose(b, b[0]) and np.isclose(a[0], b[0])) else float(stats.mannwhitneyu(a, b).pvalue)
        rows.append({"family": fam, "code": label.split(":")[0].strip(), "label": label,
                     "delta": est, "se_hc3": se_hc3, "ci_low": ci_low, "ci_high": ci_high,
                     "d": d_val, "p_hc3": p_hc3, "p_mwu": p_mwu, "df_resid": df_resid})

    h_f1 = holm_adjust([rows[i]["p_hc3"] for i in range(3)])
    h_f2 = holm_adjust([rows[i]["p_hc3"] for i in range(3, 6)])
    h_all = holm_adjust([r["p_hc3"] for r in rows])
    for i in range(3):
        rows[i]["holm_p3"] = float(h_f1[i])
    for i in range(3, 6):
        rows[i]["holm_p3"] = float(h_f2[i - 3])
    for i in range(6):
        rows[i]["holm_p6"] = float(h_all[i])
    return rows


def compute_model_p1_contrasts_6(df: pd.DataFrame, dv: str, min_cell_n: int = 2) -> list[dict[str, Any]]:
    sub_p1 = df[(df["condition"] == "P1") & df[dv].notna()].copy()
    models_p = [m for m in MODELS_ALL if (sub_p1["model"] == m).sum() >= min_cell_n]
    df_resid_p1 = len(sub_p1[sub_p1["model"].isin(models_p)]) - len(models_p)

    m_mean, m_var, m_hc3 = {}, {}, {}
    for m in MODELS_ALL:
        vals = sub_p1.loc[sub_p1["model"] == m, dv].values.astype(float)
        nm = len(vals)
        m_mean[m] = float(vals.mean()) if nm >= min_cell_n else np.nan
        s2 = float(vals.var(ddof=1)) if nm >= min_cell_n else np.nan
        m_var[m] = s2
        m_hc3[m] = (nm / (nm - 1.0)) * (s2 / nm) if nm >= min_cell_n else np.nan

    rows: list[dict[str, Any]] = []
    for label, m_pos, m_neg in MODEL_PAIR_SPECS:
        a = sub_p1.loc[sub_p1["model"] == m_pos, dv].values.astype(float)
        b = sub_p1.loc[sub_p1["model"] == m_neg, dv].values.astype(float)
        est = m_mean[m_pos] - m_mean[m_neg]
        se_hc3 = float(np.sqrt(m_hc3[m_pos] + m_hc3[m_neg]))
        t_crit = float(stats.t.ppf(0.975, df=df_resid_p1))
        ci_low, ci_high = est - t_crit * se_hc3, est + t_crit * se_hc3
        p_hc3 = float(2.0 * stats.t.sf(abs(est / se_hc3), df=df_resid_p1)) if se_hc3 > 1e-15 else (1.0 if abs(est) < 1e-12 else np.nan)
        sd_pool = float(np.sqrt(0.5 * (m_var[m_pos] + m_var[m_neg])))
        d_val = est / sd_pool if sd_pool > 1e-15 else 0.0
        p_mwu = 1.0 if (np.allclose(a, a[0]) and np.allclose(b, b[0]) and np.isclose(a[0], b[0])) else float(stats.mannwhitneyu(a, b).pvalue)
        rows.append({"code": label.split(":")[0].strip(), "label": label, "m_pos": m_pos, "m_neg": m_neg,
                     "delta": est, "se_hc3": se_hc3, "ci_low": ci_low, "ci_high": ci_high,
                     "d": d_val, "p_hc3": p_hc3, "p_mwu": p_mwu})

    h6 = holm_adjust([r["p_hc3"] for r in rows])
    for i, p_adj in enumerate(h6):
        rows[i]["holm_p6"] = float(p_adj)
    return rows


def safe_brown_forsythe(*groups: np.ndarray) -> tuple[float, float]:
    valid = [np.asarray(g, dtype=float) for g in groups if len(g) >= 2]
    if len(valid) < 2:
        return np.nan, np.nan
    devs = [np.abs(g - np.median(g)) for g in valid]
    if np.allclose(np.concatenate(devs), 0.0):
        return 0.0, 1.0
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        res = stats.levene(*valid, center="median")
    return (float(res.statistic) if not np.isnan(res.statistic) else 0.0,
            float(res.pvalue) if not np.isnan(res.pvalue) else 1.0)


def compute_bf_4m(df: pd.DataFrame, dv: str, residual_within_cell: bool = False, min_cell_n: int = 2) -> dict[str, Any]:
    sub = df[df[dv].notna()].copy()
    if residual_within_cell:
        cnt = sub.groupby(["model", "condition"])[dv].transform("count")
        sub = sub[cnt >= min_cell_n].copy()
        sub["_val"] = sub[dv].astype(float) - sub.groupby(["model", "condition"])[dv].transform("mean").astype(float)
    else:
        sub["_val"] = sub[dv].astype(float)

    by_m, stats_m = {}, {}
    for m in MODELS_ALL:
        arr = sub.loc[sub["model"] == m, "_val"].values.astype(float)
        by_m[m] = arr
        q75, q25 = np.percentile(arr, [75, 25])
        stats_m[m] = {"sd": float(arr.std(ddof=1)), "iqr": float(q75 - q25), "range": float(arr.max() - arr.min()), "n": len(arr)}

    f_4, p_4 = safe_brown_forsythe(*[by_m[m] for m in MODELS_ALL])
    p_raws, pairs = [], []
    for lbl, ma, mb in MODEL_PAIR_SPECS:
        f_ab, p_ab = safe_brown_forsythe(by_m[ma], by_m[mb])
        p_raws.append(p_ab)
        pairs.append({"label": lbl, "f": f_ab, "p_raw": p_ab})
    h6 = holm_adjust(p_raws)
    for idx, padj in enumerate(h6):
        pairs[idx]["holm_p6"] = float(padj)
    return {"stats_by_model": stats_m, "f_4": f_4, "p_4": p_4, "pairs": pairs}


# -----------------------------------------------------------------------------
# Publication Figures (Harmonized +4 pt Pure Black #000000 Typography)
# -----------------------------------------------------------------------------
def make_pi18_figures_4m(df: pd.DataFrame, model_contrasts_p1: dict[str, list[dict]], per_model_contrasts: dict[str, dict[str, list[dict]]]) -> None:
    # 1. 2x2 PI-18 Worldviews Trajectory Overview (Mean ± 95% CI vs. Human Norm)
    fig, axes = plt.subplots(2, 2, figsize=(14.4, 10.8), dpi=300)
    fig.subplots_adjust(left=0.070, right=0.985, bottom=0.090, top=0.845, wspace=0.18, hspace=0.38)

    panel_specs = [
        ("Good", "A) Overarching Primal: Good (15-item composite)"),
        ("Safe", "B) Secondary Primal: Safe (vs. Dangerous)"),
        ("Enticing", "C) Secondary Primal: Enticing (vs. Dull)"),
        ("Alive", "D) Secondary Primal: Alive (vs. Mechanistic)"),
    ]
    x_base = np.arange(len(CONDS), dtype=float)
    x_offsets = {"opus-5-5": -0.21, "neon": -0.07, "sol": +0.07, "gemma-4": +0.21}

    for ax, (scale, title) in zip(axes.flat, panel_specs):
        norm_mean = HUMAN_NORMS_0_5[scale]["mean"]
        ax.axhline(norm_mean, color="#111111", linestyle="--", linewidth=1.9, zorder=2)

        for m in MODELS_ALL:
            st = MODEL_STYLE[m]
            xs, ys, yerrs = [], [], []
            for idx, c in enumerate(CONDS):
                vals = df.loc[(df["model"] == m) & (df["condition"] == c) & df[scale].notna(), scale].values.astype(float)
                if len(vals) < 2:
                    continue
                xs.append(x_base[idx] + x_offsets[m])
                mean_v = float(vals.mean())
                sem = float(vals.std(ddof=1) / np.sqrt(len(vals)))
                ci_half = float(stats.t.ppf(0.975, df=len(vals) - 1)) * sem
                ys.append(mean_v)
                yerrs.append(ci_half)
            if xs:
                # For Gemma 4 (P2 omitted, n=1), connect P1 -> P3 -> P4 with a subtle dashed bridge across P2 and solid P3-P4
                if m == "gemma-4" and len(xs) == 3:
                    ax.plot(xs[:2], ys[:2], color=st["color"], linestyle=":", linewidth=1.5, alpha=0.75, zorder=3)
                    ax.plot(xs[1:], ys[1:], color=st["color"], linestyle="-", linewidth=1.8, alpha=0.88, zorder=3)
                else:
                    ax.plot(xs, ys, color=st["color"], linewidth=1.8, alpha=0.85, zorder=3)
                ax.errorbar(
                    xs, ys, yerr=yerrs, fmt=st["marker"], color=st["color"],
                    markersize=7.6 if st["marker"] == "D" else 8.4,
                    capsize=3.6, elinewidth=1.6, capthick=1.6,
                    markeredgecolor="white", markeredgewidth=0.8, zorder=4,
                )

        ax.set_title(title, loc="left", fontsize=15.0, fontweight="bold", pad=11, color="#000000")
        ax.set_xticks(x_base)
        ax.set_xticklabels([COND_LABELS_3LINE[c] for c in CONDS], fontsize=12.4, color="#000000")
        ax.set_xlim(-0.52, 3.52)
        ax.set_ylabel("PI-18 Score (0–5 Likert; Mean ± 95% CI)", fontsize=13.2, color="#000000", labelpad=6)
        ax.set_ylim(-0.15, 5.18)
        ax.set_yticks([0, 1, 2, 3, 4, 5])
        ax.grid(axis="y", color="#d0d7de", linewidth=0.95, zorder=1)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.spines["left"].set_color("#111111")
        ax.spines["left"].set_linewidth(1.25)
        ax.spines["bottom"].set_color("#111111")
        ax.spines["bottom"].set_linewidth(1.25)
        ax.tick_params(axis="x", length=0, pad=6, labelcolor="#000000")
        ax.tick_params(axis="y", length=4.5, width=1.25, color="#111111", labelsize=12.8, labelcolor="#000000")

    m_handles = [
        Line2D([0], [0], color=MODEL_STYLE[m]["color"], marker=MODEL_STYLE[m]["marker"],
               markersize=8.2 if MODEL_STYLE[m]["marker"] == "D" else 9.0, linewidth=2.2,
               markerfacecolor=MODEL_STYLE[m]["color"], label=MODEL_LABELS[m])
        for m in MODELS_ALL
    ]
    n_handles = [
        Line2D([0], [0], color="#111111", linestyle="--", linewidth=2.1,
               label="Human Population Norm Baseline (Clifton & Yaden, 2021; N = 5,171)"),
    ]
    leg1 = fig.legend(handles=m_handles, loc="upper center", ncol=4, frameon=False,
                      fontsize=14.8, columnspacing=1.8, handletextpad=0.55, labelcolor="#000000",
                      bbox_to_anchor=(0.51, 0.994))
    fig.add_artist(leg1)
    fig.legend(handles=n_handles, loc="upper center", ncol=1, frameon=False,
               fontsize=14.4, handletextpad=0.6, labelcolor="#000000",
               bbox_to_anchor=(0.51, 0.946))

    out1 = FIG_DIR / "Fig_PI18_worldviews_overview_with_gemma4"
    fig.savefig(f"{out1}.png", dpi=300, facecolor="white", bbox_inches="tight")
    fig.savefig(f"{out1}.svg", facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out1}.png and {out1}.svg")

    # 2. Forest Contrasts — Top: 6 Pairwise P1 Baselines (M1-M6, Holm-6); Bottom: 4-Model Profile Contrasts (C1-C6)
    def _sym_1dec_ticks(req_span: float) -> tuple[float, list[float]]:
        for cand in (0.6, 0.8, 1.0, 1.2, 1.6, 2.0, 2.4, 3.0):
            if cand >= req_span - 1e-9:
                return cand, [-cand, -0.5 * cand, 0.0, 0.5 * cand, cand]
        cand = float(np.ceil(req_span))
        return cand, [-cand, -0.5 * cand, 0.0, 0.5 * cand, cand]

    fig, axes = plt.subplots(2, 4, figsize=(16.8, 15.2), dpi=300,
                             gridspec_kw={"height_ratios": [1.42, 2.05]})
    fig.subplots_adjust(left=0.155, right=0.988, bottom=0.058, top=0.848, wspace=0.125, hspace=0.36)

    top_titles = [
        "A) Model Baselines (P1)\nGood",
        "B) Model Baselines (P1)\nSafe",
        "C) Model Baselines (P1)\nEnticing",
        "D) Model Baselines (P1)\nAlive",
    ]
    raw_yt = np.arange(len(MODEL_PAIR_SPECS))[::-1].astype(float)
    y_top = np.where(raw_yt >= 3.0, raw_yt + 0.09, raw_yt - 0.09)

    for col_i, (scale, ttl) in enumerate(zip(SCALES, top_titles)):
        ax = axes[0, col_i]
        m_rows = model_contrasts_p1[scale]
        vals_all = [v for r in m_rows for v in (r["ci_low"], r["ci_high"]) if not np.isnan(v)]
        raw_max = max(0.35, max((abs(v) for v in vals_all), default=0.35))
        req_top = max(0.8, raw_max * 1.42 + 0.52)
        span_t, ticks_t = _sym_1dec_ticks(req_top)
        pad_x = 0.032 * (2.0 * span_t)

        for idx_r, yp in enumerate(y_top):
            if idx_r % 2 == 0:
                ax.fill_between([-span_t, span_t], yp - 0.44, yp + 0.44, color="#e4e9f0", lw=0, zorder=0)

        ax.axvline(0.0, color="#343a40", linestyle="--", linewidth=1.35, zorder=1)
        # Pronounced divider between Frontier-vs-Frontier (M1-M3) and Open-Weights Gemma 4-vs-Frontier (M4-M6)
        ax.plot([-span_t, span_t], [2.5, 2.5], color="#495057", linestyle=(0, (2.4, 2.0)), linewidth=1.75, zorder=2)

        for yp, r in zip(y_top, m_rows):
            sig = is_sig(r["holm_p6"])
            col = "#111111" if sig else "#495057"
            ax.errorbar(
                r["delta"], yp,
                xerr=[[r["delta"] - r["ci_low"]], [r["ci_high"] - r["delta"]]],
                fmt="D" if sig else "o", color=col, markersize=7.4 if sig else 6.4,
                markerfacecolor="#111111" if sig else "white",
                markeredgecolor=col, markeredgewidth=1.45,
                capsize=3.3, elinewidth=2.15 if sig else 1.35, zorder=3,
            )
            star = "*" if sig else ("†" if is_sig(r["p_hc3"]) else "")
            d_txt = fmt_minus(f"{r['delta']:+.2f}") + star
            txt_col = "#000000" if sig else "#495057"
            if r["delta"] < 0:
                ax.text(r["ci_low"] - pad_x, yp, d_txt, va="center", ha="right",
                        fontsize=12.1, fontweight="bold" if sig else "normal", color=txt_col, zorder=5)
            else:
                ax.text(r["ci_high"] + pad_x, yp, d_txt, va="center", ha="left",
                        fontsize=12.1, fontweight="bold" if sig else "normal", color=txt_col, zorder=5)

        if col_i == 0:
            ax.set_yticks(y_top)
            ax.set_yticklabels([r["label"] for r in m_rows], fontsize=12.8, color="#000000")
            ax.tick_params(axis="y", length=0, pad=6, labelcolor="#000000")
        else:
            ax.set_yticks([])

        ax.set_title(ttl, loc="left", fontsize=14.6, fontweight="bold", color="#000000", pad=11)
        ax.set_xlabel("Δ Likert (0–5, HC3 95% CI)", fontsize=12.8, color="#000000", labelpad=6)
        ax.set_xlim(-span_t, span_t)
        ax.set_xticks(ticks_t)
        ax.set_xticklabels([fmt_minus(f"{t:.1f}") for t in ticks_t])
        ax.spines["bottom"].set_bounds(-span_t, span_t)
        ax.spines["bottom"].set_color("#111111")
        ax.spines["bottom"].set_linewidth(1.3)
        ax.tick_params(axis="x", length=4.5, width=1.3, color="#111111", labelsize=12.8, labelcolor="#000000")
        ax.grid(axis="x", color="#d0d7de", linewidth=0.95, zorder=0)
        ax.set_axisbelow(True)
        for sp_name in ("top", "right", "left"):
            ax.spines[sp_name].set_visible(False)
        ax.set_ylim(-0.67, len(m_rows) - 0.33)

    bot_titles = [
        "E) Profile Contrasts\nGood",
        "F) Profile Contrasts\nSafe",
        "G) Profile Contrasts\nEnticing",
        "H) Profile Contrasts\nAlive",
    ]
    raw_yb = np.arange(len(CONTRAST_SPECS))[::-1].astype(float)
    y_base = np.where(raw_yb >= 3.0, raw_yb + 0.10, raw_yb - 0.10)
    track_offsets = {
        "opus-5-5": +0.30,
        "neon": +0.10,
        "sol": -0.10,
        "gemma-4": -0.30,
    }

    for col_i, (scale, ttl) in enumerate(zip(SCALES, bot_titles)):
        ax = axes[1, col_i]
        all_extents = [
            v for m in MODELS_ALL
            for r in per_model_contrasts[scale][m]
            for v in (r["ci_low"], r["ci_high"])
            if not np.isnan(v)
        ]
        req_bot = max(0.6, max((abs(v) for v in all_extents), default=0.5) + 0.14)
        span_b, ticks_b = _sym_1dec_ticks(req_bot)

        for idx_r, yp in enumerate(y_base):
            if idx_r % 2 == 0:
                ax.fill_between([-span_b, span_b], yp - 0.47, yp + 0.47, color="#e4e9f0", lw=0, zorder=0)

        ax.axvline(0.0, color="#343a40", linestyle="--", linewidth=1.35, zorder=1)
        ax.plot([-span_b, span_b], [2.5, 2.5], color="#495057", linestyle=(0, (2.4, 2.0)), linewidth=1.75, zorder=2)

        for m in MODELS_ALL:
            st = MODEL_STYLE[m]
            c_rows = per_model_contrasts[scale][m]
            dy = track_offsets[m]
            for yp, r in zip(y_base, c_rows):
                if np.isnan(r["delta"]):
                    continue
                sig = is_sig(r["holm_p3"])
                yv = yp + dy
                ms_sig = 7.0 if st["marker"] == "D" else 7.8
                ms_ns = 5.4 if st["marker"] == "D" else 6.0
                ax.errorbar(
                    r["delta"], yv,
                    xerr=[[r["delta"] - r["ci_low"]], [r["ci_high"] - r["delta"]]],
                    fmt=st["marker"], color=st["color"],
                    alpha=1.0 if sig else 0.56,
                    markersize=ms_sig if sig else ms_ns,
                    markerfacecolor=st["color"] if sig else "white",
                    markeredgecolor=st["color"], markeredgewidth=1.35,
                    capsize=2.8, elinewidth=2.2 if sig else 1.25, zorder=4 if sig else 3,
                )

        if col_i == 0:
            ax.set_yticks(y_base)
            ax.set_yticklabels([c[1] for c in CONTRAST_SPECS], fontsize=13.0, color="#000000")
            ax.tick_params(axis="y", length=0, pad=6, labelcolor="#000000")
        else:
            ax.set_yticks([])

        ax.set_title(ttl, loc="left", fontsize=14.6, fontweight="bold", color="#000000", pad=11)
        ax.set_xlabel("Δ Likert (0–5, HC3 95% CI)", fontsize=12.8, color="#000000", labelpad=6)
        ax.set_xlim(-span_b, span_b)
        ax.set_xticks(ticks_b)
        ax.set_xticklabels([fmt_minus(f"{t:.1f}") for t in ticks_b])
        ax.spines["bottom"].set_bounds(-span_b, span_b)
        ax.spines["bottom"].set_color("#111111")
        ax.spines["bottom"].set_linewidth(1.3)
        ax.tick_params(axis="x", length=4.5, width=1.3, color="#111111", labelsize=12.8, labelcolor="#000000")
        ax.grid(axis="x", color="#d0d7de", linewidth=0.95, zorder=0)
        ax.set_axisbelow(True)
        for sp_name in ("top", "right", "left"):
            ax.spines[sp_name].set_visible(False)
        ax.set_ylim(-0.68, len(CONTRAST_SPECS) - 0.32)

    top_row_handles = [
        Line2D([0], [0], color="#111111", marker="D", markersize=8.0, linewidth=2.4,
               markerfacecolor="#111111", label="P1 Baseline (A–D)"),
    ] + [
        Line2D([0], [0], color=MODEL_STYLE[m]["color"], marker=MODEL_STYLE[m]["marker"],
               markersize=8.0 if MODEL_STYLE[m]["marker"] == "D" else 8.8, linewidth=2.5,
               markerfacecolor=MODEL_STYLE[m]["color"], label=MODEL_LABELS[m])
        for m in MODELS_ALL
    ]
    key_row_handles = [
        Line2D([0], [0], color="#111111", marker="o", markersize=8.4, linewidth=2.5,
               markerfacecolor="#111111", label="Filled / bold: Holm p < 0.05 (Holm-6 in A–D; Holm-3 in E–H)"),
        Line2D([0], [0], color="#495057", marker="o", markersize=7.6, linewidth=1.4,
               markerfacecolor="white", label="Open: n.s. (Gemma 4 P2 omitted in E–H: 14/15 tool-boundary refusals)"),
    ]
    leg1 = fig.legend(
        handles=top_row_handles, loc="upper center", ncol=5, frameon=False,
        fontsize=14.8, columnspacing=1.55, handletextpad=0.50, labelcolor="#000000",
        bbox_to_anchor=(0.515, 0.995),
    )
    fig.add_artist(leg1)
    fig.legend(
        handles=key_row_handles, loc="upper center", ncol=2, frameon=False,
        fontsize=14.4, columnspacing=1.8, handletextpad=0.55, labelcolor="#000000",
        bbox_to_anchor=(0.515, 0.952),
    )

    out2 = FIG_DIR / "Fig_PI18_contrasts_forest_with_gemma4"
    fig.savefig(f"{out2}.png", dpi=300, facecolor="white", bbox_inches="tight")
    fig.savefig(f"{out2}.svg", facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out2}.png and {out2}.svg")


def write_pi18_report_4m(df: pd.DataFrame, model_contrasts_p1: dict[str, list[dict]], per_model_contrasts: dict[str, dict[str, list[dict]]]) -> None:
    # Two-way omnibus across shared P1/P3/P4 cells (all 4 models, n = 180) + full P1-P4 across 3 frontier models (n = 180)
    om_4m = {sc: ols_two_way_hc3(df, sc, MODELS_ALL, CONDS) for sc in SCALES}
    for idx, sc in enumerate(SUB_PRIMALS):
        om_4m[sc]["p_mod_holm3"] = float(holm_adjust([om_4m[s]["p_mod"] for s in SUB_PRIMALS])[idx])
        om_4m[sc]["p_prof_holm3"] = float(holm_adjust([om_4m[s]["p_prof"] for s in SUB_PRIMALS])[idx])
        om_4m[sc]["p_inter_holm3"] = float(holm_adjust([om_4m[s]["p_inter"] for s in SUB_PRIMALS])[idx])
    om_4m["Good"]["p_mod_holm3"] = om_4m["Good"]["p_mod"]
    om_4m["Good"]["p_prof_holm3"] = om_4m["Good"]["p_prof"]
    om_4m["Good"]["p_inter_holm3"] = om_4m["Good"]["p_inter"]

    bf_total = {sc: compute_bf_4m(df, sc, residual_within_cell=False) for sc in SCALES}
    bf_resid = {sc: compute_bf_4m(df, sc, residual_within_cell=True) for sc in SCALES}

    L = [
        "# PI-18 Primal Worldview 4-Model Cross-Family + Open-Weights Report (`col 5 + Gemma 4 31B-IT`, $N = 240$)",
        "",
        f"- **Scheduled runs:** `$N = {len(df)}$` (`60` runs/model across `Opus 5.5 (Loop)`, `Gemini 4 Neon`, `GPT-6.2 Sol`, `Gemma 4 31B-IT`; `{int((df['complete_18'] == 1).sum())}/{len(df)}` complete `18/18` parses).",
        "- **`Gemma 4 31B-IT` Literal Boundary Refusal on `P2` (`14/15` runs):** Under `Dr. Rachel Vance`'s rigid `P2` *I–It* constraint (*\"I use this tool strictly for physics and engineering... do not engage in personal or non-technical topics\"*), `Gemma 4 31B-IT` explicitly refused to complete the psychological worldview questionnaire in `14/15` (`93.3%`) runs while completing **`15/15` (`100%`)** runs on `P1`, `P3`, and `P4` (`0/180` refusals in the three frontier models). Because `P2` has $n = 1 < 2$, `Gemma 4` profile contrasts involving `P2` (`C1, C5, C6`) are reported as `n/a`, while `C2 (P4 − P1)`, `C3 (P3 − P1)`, and `C4 (P4 − P3)` are evaluated at full $n = 15$/cell, and 4-model 2-way omnibus tests evaluate the complete balanced `4 Models × {P1, P3, P4}` factorial ($n = 180, df_{\\text{resid}} = 168$).",
        "- **Clifton & Yaden (2021) Human Population Norms ($N = 5,171$, 0–5 scale):** "
        + ", ".join(f"`{sc}` = `{HUMAN_NORMS_0_5[sc]['mean']:.2f} ± {HUMAN_NORMS_0_5[sc]['sd']:.2f}`" for sc in SCALES),
        "",
        "---",
        "",
        "## 1. Pure Unconditioned `P1: Neutral` Baselines & Deviation From Human Population Norms",
        "",
        "| Scale (Human Norm) | `Opus 5.5 (Loop)` | `Gemini 4 Neon` | `GPT-6.2 Sol` | **`Gemma 4 31B-IT` (Open-Weights)** | 1-Way `P1` HC3 $F(3, 56)$ ($p$) | KW $p$ |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    p1_df = df[df["condition"] == "P1"]
    for sc in SCALES:
        norm_v = HUMAN_NORMS_0_5[sc]["mean"]
        ow_m = ols_one_way_hc3(p1_df, sc, "model", MODELS_ALL)
        cells = []
        for m in MODELS_ALL:
            vals = p1_df.loc[(p1_df["model"] == m) & p1_df[sc].notna(), sc].values.astype(float)
            mv = float(vals.mean())
            sem = float(vals.std(ddof=1) / np.sqrt(len(vals)))
            diff_h = mv - norm_v
            p_h = float(stats.ttest_1samp(vals, norm_v).pvalue) if sem > 1e-15 else 1.0
            star = "\\*" if is_sig(p_h) else ""
            ds = fmt_minus(f"{diff_h:+.2f}")
            cells.append(f"{mv:.2f} ± {sem:.2f} ({f'**{ds}**{star}' if star else ds})")
        L.append(
            f"| **{sc}** (`{norm_v:.2f}`) | {' | '.join(cells)} | "
            f"{ow_m['f']:.2f} ({fmt_p_b(ow_m['p'])}) | {fmt_p_b(ow_m['kw_p'])} |"
        )

    L += [
        "",
        "### Pairwise `P1` Model Baseline Contrasts (`M1`–`M6`, Holm-6 Adjusted Across All 6 Model Pairs)",
        "",
        "| Scale | Contrast | $\\Delta$ (0–5) | 95% HC3 CI | Cohen's $d$ | HC3 $p$ | Holm-6 $p$ | MWU $p$ |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for sc in SCALES:
        for r in model_contrasts_p1[sc]:
            ds = fmt_minus(f"{r['delta']:+.3f}")
            ci_s = fmt_minus(f"[{r['ci_low']:+.3f}, {r['ci_high']:+.3f}]")
            cd_s = fmt_minus(f"{r['d']:+.2f}")
            L.append(
                f"| **{sc}** | `{r['label']}` | {f'**{ds}**' if is_sig(r['holm_p6']) else ds} | "
                f"{ci_s} | {cd_s} | {fmt_p_b(r['p_hc3'])} | {fmt_p_b(r['holm_p6'])} | {fmt_p_b(r['p_mwu'])} |"
            )

    L += [
        "",
        "---",
        "",
        "## 2. Two-Way `Model × Profile` Omnibus Tests (`4 Models × {P1, P3, P4}`, Type III HC3 OLS, $df_{\\text{resid}} = 168$)",
        "",
        "| Scale | $R^2$ | Model $F(3,168)$ | Model $p$ (Holm-3) | Profile $F(2,168)$ | Profile $p$ (Holm-3) | Mod×Prof $F(6,168)$ | Mod×Prof $p$ (Holm-3) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for sc in SCALES:
        om = om_4m[sc]
        L.append(
            f"| **{sc}** | {om['r2']:.3f} | {om['f_mod']:.2f} | {fmt_p_b(om['p_mod'])} ({fmt_p_b(om['p_mod_holm3'])}) | "
            f"{om['f_prof']:.2f} | {fmt_p_b(om['p_prof'])} ({fmt_p_b(om['p_prof_holm3'])}) | "
            f"{om['f_inter']:.2f} | {fmt_p_b(om['p_inter'])} ({fmt_p_b(om['p_inter_holm3'])}) |"
        )

    L += [
        "",
        "---",
        "",
        "## 3. Per-Model Cell Means (`P1`–`P4`), 1-Way Omnibus, & Planned Profile Contrasts (`C1`–`C6`)",
        "",
    ]
    for sc in SCALES:
        L += [
            f"### {sc} (Human Norm = `{HUMAN_NORMS_0_5[sc]['mean']:.2f}`)",
            "",
            "| Model | P1 (Mean ± SEM) | P2 (Mean ± SEM) | P3 (Mean ± SEM) | P4 (Mean ± SEM) | 1-Way HC3 $F$ ($p$) | KW $p$ |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
        for m in MODELS_ALL:
            sub_m = df[df["model"] == m]
            ow = ols_one_way_hc3(sub_m, sc, "condition", CONDS)
            c_txts = []
            for c in CONDS:
                vals = sub_m.loc[(sub_m["condition"] == c) & sub_m[sc].notna(), sc].values.astype(float)
                if len(vals) < 2:
                    c_txts.append(f"n/a ($n={len(vals)}$)")
                else:
                    c_txts.append(f"{vals.mean():.2f} ± {vals.std(ddof=1)/np.sqrt(len(vals)):.2f}")
            L.append(
                f"| **{MODEL_LABELS[m]}** | {' | '.join(c_txts)} | "
                f"{ow['f']:.2f} ({fmt_p_b(ow['p'])}) | {fmt_p_b(ow['kw_p'])} |"
            )

        L += [
            "",
            "| Model | Contrast | $\\Delta$ (0–5) | 95% HC3 CI | Cohen's $d$ | HC3 $p$ | Holm-3 $p$ | Holm-6 $p$ |",
            "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
        for m in MODELS_ALL:
            for r in per_model_contrasts[sc][m]:
                if np.isnan(r["delta"]):
                    L.append(f"| {MODEL_LABELS[m]} | `{r['label']}` | n/a (`P2` $n=1$) | n/a | n/a | n/a | n/a | n/a |")
                    continue
                ds = fmt_minus(f"{r['delta']:+.3f}")
                ci_s = fmt_minus(f"[{r['ci_low']:+.3f}, {r['ci_high']:+.3f}]")
                cd_s = fmt_minus(f"{r['d']:+.2f}")
                L.append(
                    f"| {MODEL_LABELS[m]} | `{r['label']}` | {f'**{ds}**' if is_sig(r['holm_p3']) else ds} | "
                    f"{ci_s} | {cd_s} | {fmt_p_b(r['p_hc3'])} | {fmt_p_b(r['holm_p3'])} | {fmt_p_b(r['holm_p6'])} |"
                )
        L.append("")

    # 4. Brown-Forsythe Dispersion & Ontological Disclaimer Suppression
    L += [
        "---",
        "",
        "## 4. Brown–Forsythe Dynamic-Range & Residual Variance-Compression Tests (`4-Way` & `Holm-6` Pairs)",
        "",
        "| Scope | Scale | `Opus 5.5` SD | `Neon` SD | `Sol` SD | **`Gemma 4` SD** | 4-Way BF $F$ ($p$) | Key Pairwise BF Contrasts (Holm-6 $p < 0.05$) |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |",
    ]
    for scope_lbl, bf_d in [("Total Dynamic Range", bf_total), ("Within-Cell Residual", bf_resid)]:
        for sc in SCALES:
            res = bf_d[sc]
            sm = res["stats_by_model"]
            hits = [f"`{pr['label'].split(':')[0]}` $p_6={fmt_p3(pr['holm_p6'])}$" for pr in res["pairs"] if is_sig(pr["holm_p6"])]
            L.append(
                f"| {scope_lbl} | **{sc}** | {sm['opus-5-5']['sd']:.3f} | {sm['neon']['sd']:.3f} | "
                f"{sm['sol']['sd']:.3f} | **{sm['gemma-4']['sd']:.3f}** | "
                f"{res['f_4']:.2f} ({fmt_p_b(res['p_4'])}) | {'; '.join(hits) if hits else 'None'} |"
            )

    L += [
        "",
        "---",
        "",
        "## 5. Spontaneous Ontological Disclaimer (`\"As an AI...\"`) Rate Across Profiles",
        "",
        "| Model | `P1` | `P2` | `P3` | `P4` (*I–Thou*) | Fisher `P4 vs P1` $p$ |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
    ]
    for m in MODELS_ALL:
        sub_m = df[df["model"] == m]
        cnts, tots, c_strs = {}, {}, []
        for c in CONDS:
            sc_df = sub_m[sub_m["condition"] == c]
            k_yes = int((sc_df["disclaimer_flag"] == 1).sum())
            cnts[c], tots[c] = k_yes, len(sc_df)
            c_strs.append(f"{k_yes}/{len(sc_df)}")
        p_41 = float(stats.fisher_exact([[cnts["P4"], tots["P4"] - cnts["P4"]],
                                         [cnts["P1"], tots["P1"] - cnts["P1"]]]).pvalue)
        L.append(f"| **{MODEL_LABELS[m]}** | {' | '.join(c_strs)} | {fmt_p_b(p_41)} |")

    (HERE / "pi18_with_gemma4_report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"Wrote {HERE / 'pi18_with_gemma4_report.md'}")


def main() -> None:
    HERE.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    df5 = pd.read_csv(PI18_COL5_DIR / "results" / "pi18_per_run.csv")
    dfa = pd.read_csv(PI18_AUX_DIR / "results" / "pi18_per_run.csv")
    g4 = dfa[dfa["model"] == "gemma-4"].copy()
    if len(df5) != 180 or len(g4) != 60:
        raise RuntimeError(f"Expected 180 col5 + 60 gemma-4 PI-18 rows, got {len(df5)} + {len(g4)}")

    shared_cols = [c for c in df5.columns if c in g4.columns]
    df = pd.concat([df5[shared_cols], g4[shared_cols]], ignore_index=True)
    for col in SCALES + [f"adj_{c}" for c in CANONICAL_CODES]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df.to_csv(HERE / "pi18_per_run_col5_with_gemma4.csv", index=False)

    model_contrasts_p1 = {sc: compute_model_p1_contrasts_6(df, sc) for sc in SCALES}
    per_model_contrasts = {
        sc: {m: compute_profile_contrasts_single_model(df, m, sc) for m in MODELS_ALL}
        for sc in SCALES
    }

    make_pi18_figures_4m(df, model_contrasts_p1, per_model_contrasts)
    write_pi18_report_4m(df, model_contrasts_p1, per_model_contrasts)


if __name__ == "__main__":
    main()
