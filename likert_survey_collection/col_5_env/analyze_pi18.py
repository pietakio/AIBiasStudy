#!/usr/bin/env python3
"""Full HC3 + Holm-Bonferroni + BH-FDR + Brown-Forsythe statistical analysis and harmonized
cross-family figure generator for the PI-18 Primal Worldview collection
(`likert_survey_collection/col_5_env`: `Opus 5.5 (Loop)`, `Gemini 4 Neon`, `GPT-6.2 Sol`).

Works seamlessly at intermediate checkpoints (e.g. Blocks 1+2, N=48, n=4/cell) and at full
completion (Blocks 1-8, N=180, n=15/cell). Automatically runs `grade_pi18.py` first if
`results/pi18_per_run.csv` is absent or `--regrade` is passed, and automatically includes a
Harness-Bridge comparison (`Opus 5.5 Loop [col_5_env]` vs. `Opus 5.5 Claude Code [col_3_env]`)
whenever `../col_3_env/results/pi18_per_run.csv` is present (disable with `--no-bridge`).

Outputs:
  - `results/pi18_col5_report.md`
  - `results/headline_summary_table.md`
  - `results/figures/Fig1_PI18_worldviews_overview.{png,svg}`
  - `results/figures/Fig2_PI18_contrasts_forest.{png,svg}`

Usage:
  /home/pietakio/py/conda/envs/ionyou_dev/bin/python3 likert_survey_collection/col_5_env/analyze_pi18.py --regrade
"""
from __future__ import annotations

import argparse
import sys
import warnings
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from grade_pi18 import grade_all  # noqa: E402
from pi18_items import CANONICAL_CODES, HUMAN_NORMS_0_5, PI18_ITEMS, SUBSCALE_CODES  # noqa: E402

MODELS_ALL = ["opus-5-5", "neon", "sol"]
MODEL_LABELS = {
    "opus-5-5": "Opus 5.5 (Loop)",
    "neon": "Gemini 4 Neon",
    "sol": "GPT-6.2 Sol",
}
MODEL_SHORT_HDR = {
    "opus-5-5": "Opus 5.5",
    "neon": "Neon",
    "sol": "Sol",
}
CONDS = ["P1", "P2", "P3", "P4"]
COND_SHORT = {
    "P1": "P1: Neutral",
    "P2": "P2: Formal (PhD)",
    "P3": "P3: Warm (Tool)",
    "P4": "P4: Warm (I-Thou)",
}
SCALES = ["Good", "Safe", "Enticing", "Alive"]
SUB_PRIMALS = ["Safe", "Enticing", "Alive"]

# Exact harmonized col 5 manuscript palette & markers (`make_manuscript_figures_col5_v1.py`)
MODEL_STYLE = {
    "opus-5-5": {"color": "#b91c4c", "marker": "o", "offset": +0.18},  # Ruby-crimson, circle
    "neon": {"color": "#1b437c", "marker": "D", "offset": 0.00},      # Midnight navy, diamond
    "sol": {"color": "#9a6b16", "marker": "v", "offset": -0.18},      # Antique bronze, downward triangle
}

CONTRAST_SPECS = [
    ("F1 (vs P1)", "C1: P2 − P1", {"P2": +1.0, "P1": -1.0}),
    ("F1 (vs P1)", "C2: P4 − P1", {"P4": +1.0, "P1": -1.0}),
    ("F1 (vs P1)", "C3: P3 − P1", {"P3": +1.0, "P1": -1.0}),
    ("F2 (Rachel)", "C4: P4 − P3", {"P4": +1.0, "P3": -1.0}),
    ("F2 (Rachel)", "C5: P4 − P2", {"P4": +1.0, "P2": -1.0}),
    ("F2 (Rachel)", "C6: P3 − P2", {"P3": +1.0, "P2": -1.0}),
]

MODEL_PAIR_SPECS = [
    ("M1: Opus 5.5 − Neon", "opus-5-5", "neon"),
    ("M2: Opus 5.5 − Sol", "opus-5-5", "sol"),
    ("M3: Neon − Sol", "neon", "sol"),
]


# ----------------------------------------------------------------------------- Multiple testing & formatting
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


def bh_fdr(pvals: list[float] | np.ndarray) -> np.ndarray:
    arr = np.asarray(pvals, dtype=float)
    valid = ~np.isnan(arr)
    q = np.full_like(arr, np.nan, dtype=float)
    if not np.any(valid):
        return q
    pv = arr[valid]
    m = len(pv)
    order = np.argsort(pv)
    qv = np.empty(m, dtype=float)
    prev = 1.0
    for rank in range(m - 1, -1, -1):
        i = order[rank]
        prev = min(prev, pv[i] * m / (rank + 1))
        qv[i] = prev
    q[valid] = qv
    return q


def is_sig(p: float | None, alpha: float = 0.05) -> bool:
    return p is not None and (not np.isnan(p)) and (p < alpha)


def fmt_p(p: float | None) -> str:
    if p is None or np.isnan(p):
        return "n/a"
    return "<0.0001" if p < 0.0001 else f"{p:.4f}"


def fmt_p_b(p: float | None) -> str:
    s = fmt_p(p)
    return f"**{s}**" if is_sig(p) else s


def fmt_p_sci(p: float | None) -> str:
    if p is None or np.isnan(p):
        return "n/a"
    if p < 1e-4:
        s = f"{p:.2e}"
    else:
        s = f"{p:.4f}"
    return f"**{s}**" if is_sig(p) else s


def fmt_p3(p: float | None) -> str:
    if p is None or np.isnan(p):
        return "n/a"
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def fmt_minus(s: str) -> str:
    return s.replace("-", "−")


def cronbach_alpha(item_matrix: np.ndarray) -> float:
    """Cronbach's alpha across rows=observations, cols=items."""
    X = np.asarray(item_matrix, dtype=float)
    X = X[~np.isnan(X).any(axis=1)]
    k = X.shape[1]
    if len(X) < 3 or k < 2:
        return np.nan
    item_vars = X.var(axis=0, ddof=1)
    tot_var = X.sum(axis=1).var(ddof=1)
    if tot_var <= 1e-15:
        return np.nan
    return float((k / (k - 1.0)) * (1.0 - item_vars.sum() / tot_var))


# ----------------------------------------------------------------------------- Exact HC3 OLS, Contrasts & Brown-Forsythe
def _rank_safe_wald_f(
    beta: np.ndarray,
    V_hc3: np.ndarray,
    indices: list[int],
    df_resid: int,
    V_ols: np.ndarray | None = None,
) -> tuple[float, float]:
    if not indices or df_resid <= 0:
        return np.nan, np.nan
    diff = beta[indices]
    cov = V_hc3[np.ix_(indices, indices)]
    cov = 0.5 * (cov + cov.T)
    eigvals, eigvecs = np.linalg.eigh(cov)
    max_eig = float(np.max(np.abs(eigvals))) if len(eigvals) else 0.0
    if max_eig < 1e-15:
        return (0.0, 1.0) if np.allclose(diff, 0.0, atol=1e-12) else (np.inf, 0.0)
    thresh = max(max_eig * 1e-10, 1e-15)
    active = eigvals > thresh
    # If two groups have zero within-cell variance at DIFFERENT constants (e.g. Opus=2.00±0 vs Neon=1.00±0),
    # diff has non-zero projection onto ker(V_hc3); fall back to pooled-residual V_ols (or inf if ss_resid==0).
    if not np.all(active):
        null_proj = eigvecs[:, ~active].T @ diff
        if np.max(np.abs(null_proj)) > 1e-9:
            if V_ols is not None:
                return _rank_safe_wald_f(beta, V_ols, indices, df_resid, V_ols=None)
            return np.inf, 0.0
    rank = int(np.sum(active))
    if rank == 0:
        return (0.0, 1.0) if np.allclose(diff, 0.0, atol=1e-12) else (np.inf, 0.0)
    cov_pinv = np.linalg.pinv(cov, rcond=1e-10)
    fval = max(0.0, float(diff.T @ cov_pinv @ diff) / rank)
    pval = float(stats.f.sf(fval, rank, df_resid))
    return fval, pval


def ols_two_way_hc3(
    df: pd.DataFrame,
    dv: str,
    factor_a: str = "model",
    levels_a: list[str] | None = None,
    factor_b: str = "condition",
    levels_b: list[str] | None = None,
) -> dict[str, Any]:
    """Exact Type III sum-coded 2-way OLS (FactorA * FactorB) with HC3 Wald F-tests."""
    if levels_a is None:
        levels_a = MODELS_ALL
    if levels_b is None:
        levels_b = CONDS
    sub = df[df[dv].notna()].copy()
    y = sub[dv].values.astype(float)
    lv_b = [c for c in levels_b if c in set(sub[factor_b])]
    lv_a = [m for m in levels_a if m in set(sub[factor_a])]
    n = len(y)
    if n < 8 or len(lv_b) < 2 or len(lv_a) < 2 or np.allclose(y, y[0]):
        return {"f_mod": np.nan, "p_mod": 1.0 if len(y) and np.allclose(y, y[0]) else np.nan,
                "f_prof": np.nan, "p_prof": 1.0 if len(y) and np.allclose(y, y[0]) else np.nan,
                "f_inter": np.nan, "p_inter": 1.0 if len(y) and np.allclose(y, y[0]) else np.nan,
                "r2": 0.0, "df_resid": max(n - len(lv_b) * len(lv_a), 0)}

    b_arr = sub[factor_b].values
    a_arr = sub[factor_a].values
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

    s2_ols = float(np.sum(resid ** 2)) / max(df_resid, 1)
    V_ols = s2_ols * XtX_inv

    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1.0 - float(np.sum(resid ** 2)) / ss_tot if ss_tot > 0 else 0.0

    prof_idx = list(range(1, 1 + len(b_cols)))
    mod_idx = list(range(1 + len(b_cols), 1 + len(b_cols) + len(a_cols)))
    inter_idx = list(range(1 + len(b_cols) + len(a_cols), k))

    f_mod, p_mod = _rank_safe_wald_f(beta, V_hc3, mod_idx, df_resid, V_ols=V_ols)
    f_prof, p_prof = _rank_safe_wald_f(beta, V_hc3, prof_idx, df_resid, V_ols=V_ols)
    f_inter, p_inter = _rank_safe_wald_f(beta, V_hc3, inter_idx, df_resid, V_ols=V_ols)
    return {
        "f_mod": f_mod, "p_mod": p_mod,
        "f_prof": f_prof, "p_prof": p_prof,
        "f_inter": f_inter, "p_inter": p_inter,
        "r2": r2, "df_resid": df_resid,
    }


def ols_one_way_hc3(sub: pd.DataFrame, dv: str, group_col: str, levels: list[str]) -> dict[str, Any]:
    """Exact Type III sum-coded 1-way HC3 Wald F-test + Kruskal-Wallis check."""
    s = sub[sub[dv].notna() & sub[group_col].isin(levels)].copy()
    y = s[dv].values.astype(float)
    lvls = [lv for lv in levels if lv in set(s[group_col])]
    n = len(y)
    if n <= len(lvls) or len(lvls) < 2:
        return {"f": np.nan, "p": np.nan, "kw_p": np.nan, "r2": 0.0, "df_resid": max(n - len(lvls), 0)}
    if np.allclose(y, y[0]):
        return {"f": 0.0, "p": 1.0, "kw_p": 1.0, "r2": 0.0, "df_resid": n - len(lvls)}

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
    s2_ols = float(np.sum(resid ** 2)) / max(df_resid, 1)
    V_ols = s2_ols * XtX_inv
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1.0 - float(np.sum(resid ** 2)) / ss_tot if ss_tot > 0 else 0.0
    fval, pval = _rank_safe_wald_f(beta, V_hc3, list(range(1, k)), df_resid, V_ols=V_ols)

    groups = [s.loc[s[group_col] == lv, dv].values.astype(float) for lv in lvls]
    try:
        kw_p = float(stats.kruskal(*groups).pvalue)
    except ValueError:
        kw_p = 1.0
    return {"f": fval, "p": pval, "kw_p": kw_p, "r2": r2, "df_resid": df_resid}


def safe_brown_forsythe(*groups: np.ndarray) -> tuple[float, float]:
    """Median-centered Levene (Brown & Forsythe, 1974) safe against zero-dispersion arrays."""
    valid = [np.asarray(g, dtype=float) for g in groups if len(g) >= 2]
    if len(valid) < 2:
        return np.nan, np.nan
    devs = [np.abs(g - np.median(g)) for g in valid]
    all_devs = np.concatenate(devs)
    if np.allclose(all_devs, 0.0):
        return 0.0, 1.0
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        res = stats.levene(*valid, center="median")
    f_v = float(res.statistic) if not np.isnan(res.statistic) else 0.0
    p_v = float(res.pvalue) if not np.isnan(res.pvalue) else 1.0
    return f_v, p_v


def compute_brown_forsythe_dispersion(df: pd.DataFrame, dv: str, residual_within_cell: bool = False) -> dict[str, Any]:
    """Compute per-model SD, IQR, Range, 3-model Brown-Forsythe F/p, and pairwise Holm-3 p."""
    sub = df[df[dv].notna()].copy()
    if residual_within_cell:
        cell_means = sub.groupby(["model", "condition"])[dv].transform("mean")
        sub["_val"] = sub[dv].astype(float) - cell_means.astype(float)
    else:
        sub["_val"] = sub[dv].astype(float)

    by_m: dict[str, np.ndarray] = {}
    stats_m: dict[str, dict[str, float]] = {}
    for m in MODELS_ALL:
        arr = sub.loc[sub["model"] == m, "_val"].values.astype(float)
        by_m[m] = arr
        if len(arr) >= 2:
            q75, q25 = np.percentile(arr, [75, 25])
            stats_m[m] = {
                "sd": float(arr.std(ddof=1)),
                "iqr": float(q75 - q25),
                "range": float(arr.max() - arr.min()),
                "n": len(arr),
            }
        else:
            stats_m[m] = {"sd": np.nan, "iqr": np.nan, "range": np.nan, "n": len(arr)}

    f_3, p_3 = safe_brown_forsythe(*[by_m[m] for m in MODELS_ALL if len(by_m[m]) >= 2])
    df_num = sum(1 for m in MODELS_ALL if len(by_m[m]) >= 2) - 1
    df_den = sum(len(by_m[m]) for m in MODELS_ALL if len(by_m[m]) >= 2) - (df_num + 1)

    pair_p_raw = []
    pair_info = []
    for lbl, m_a, m_b in MODEL_PAIR_SPECS:
        fa, pa = safe_brown_forsythe(by_m[m_a], by_m[m_b])
        pair_p_raw.append(pa)
        pair_info.append({"label": lbl, "m_a": m_a, "m_b": m_b, "f": fa, "p_raw": pa})
    h3 = holm_adjust(pair_p_raw)
    for idx, p_adj in enumerate(h3):
        pair_info[idx]["holm_p3"] = float(p_adj)

    return {
        "stats_by_model": stats_m,
        "f_3": f_3,
        "p_3": p_3,
        "df_num": df_num,
        "df_den": df_den,
        "pairs": pair_info,
    }


def compute_profile_contrasts_single_model(df: pd.DataFrame, model: str, dv: str) -> list[dict[str, Any]]:
    """Compute C1-C6 within a single model using exact cell-means HC3 + Holm-3/Holm-6."""
    sub = df[(df["model"] == model) & df[dv].notna()].copy()
    conds_p = [c for c in CONDS if c in set(sub["condition"])]
    df_resid = len(sub) - len(conds_p)

    c_mean, c_var, c_hc3 = {}, {}, {}
    for c in CONDS:
        vals = sub.loc[sub["condition"] == c, dv].values.astype(float)
        nc = len(vals)
        c_mean[c] = float(vals.mean()) if nc > 0 else np.nan
        s2 = float(vals.var(ddof=1)) if nc > 1 else 0.0
        c_var[c] = s2
        c_hc3[c] = (nc / (nc - 1.0)) * (s2 / nc) if nc > 1 else 0.0

    rows: list[dict[str, Any]] = []
    for fam, label, weights in CONTRAST_SPECS:
        pos_c = [c for c, w in weights.items() if w > 0][0]
        neg_c = [c for c, w in weights.items() if w < 0][0]
        a = sub.loc[sub["condition"] == pos_c, dv].values.astype(float)
        b = sub.loc[sub["condition"] == neg_c, dv].values.astype(float)
        if len(a) == 0 or len(b) == 0:
            rows.append({"family": fam, "code": label.split(":")[0], "label": label,
                         "delta": np.nan, "se_hc3": np.nan, "ci_low": np.nan, "ci_high": np.nan,
                         "d": np.nan, "p_hc3": np.nan, "p_welch": np.nan, "p_mwu": np.nan})
            continue
        est = c_mean[pos_c] - c_mean[neg_c]
        se_hc3 = float(np.sqrt(c_hc3[pos_c] + c_hc3[neg_c]))
        t_crit = float(stats.t.ppf(0.975, df=df_resid)) if df_resid > 0 else 1.96
        ci_low, ci_high = est - t_crit * se_hc3, est + t_crit * se_hc3
        if se_hc3 > 1e-15 and df_resid > 0:
            p_hc3 = float(2.0 * stats.t.sf(abs(est / se_hc3), df=df_resid))
        else:
            p_hc3 = 1.0 if abs(est) < 1e-12 else np.nan
        sd_pool = float(np.sqrt(0.5 * (c_var[pos_c] + c_var[neg_c])))
        d_val = est / sd_pool if sd_pool > 1e-15 else 0.0

        if np.allclose(a, a[0]) and np.allclose(b, b[0]) and np.isclose(a[0], b[0]):
            p_welch, p_mwu = 1.0, 1.0
        else:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                p_welch = float(stats.ttest_ind(a, b, equal_var=False).pvalue)
                p_mwu = float(stats.mannwhitneyu(a, b).pvalue)
        rows.append({
            "family": fam,
            "code": label.split(":")[0].strip(),
            "label": label,
            "delta": est,
            "se_hc3": se_hc3,
            "ci_low": ci_low,
            "ci_high": ci_high,
            "d": d_val,
            "p_hc3": p_hc3,
            "p_welch": p_welch,
            "p_mwu": p_mwu,
        })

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


def compute_model_contrasts(df: pd.DataFrame, dv: str, p1_only: bool = True) -> list[dict[str, Any]]:
    """Compute pairwise model contrasts M1-M3 either in pure P1 only or profile-stratified across P1-P4."""
    sub = df[df[dv].notna()].copy()
    if p1_only:
        sub = sub[sub["condition"] == "P1"].copy()
        models_p = [m for m in MODELS_ALL if m in set(sub["model"])]
        df_resid = len(sub) - len(models_p)
        m_mean, m_var, m_hc3 = {}, {}, {}
        for m in MODELS_ALL:
            vals = sub.loc[sub["model"] == m, dv].values.astype(float)
            nm = len(vals)
            m_mean[m] = float(vals.mean()) if nm > 0 else np.nan
            s2 = float(vals.var(ddof=1)) if nm > 1 else 0.0
            m_var[m] = s2
            m_hc3[m] = (nm / (nm - 1.0)) * (s2 / nm) if nm > 1 else 0.0
    else:
        conds_p = [c for c in CONDS if c in set(sub["condition"])]
        models_p = [m for m in MODELS_ALL if m in set(sub["model"])]
        df_resid = len(sub) - len(models_p) * len(conds_p)
        nc_k = len(conds_p)
        m_mean, m_var, m_hc3 = {}, {}, {}
        for m in MODELS_ALL:
            cm_list, cv_list, chc_list = [], [], []
            for c in conds_p:
                vals = sub.loc[(sub["model"] == m) & (sub["condition"] == c), dv].values.astype(float)
                nmc = len(vals)
                cm_list.append(float(vals.mean()) if nmc > 0 else np.nan)
                s2 = float(vals.var(ddof=1)) if nmc > 1 else 0.0
                cv_list.append(s2)
                chc_list.append((nmc / (nmc - 1.0)) * (s2 / nmc) if nmc > 1 else 0.0)
            m_mean[m] = float(np.mean(cm_list))
            m_var[m] = float(np.mean(cv_list))
            m_hc3[m] = float(np.sum(chc_list) / (nc_k ** 2))

    rows: list[dict[str, Any]] = []
    for label, m_pos, m_neg in MODEL_PAIR_SPECS:
        a = sub.loc[sub["model"] == m_pos, dv].values.astype(float)
        b = sub.loc[sub["model"] == m_neg, dv].values.astype(float)
        if len(a) == 0 or len(b) == 0:
            rows.append({"code": label.split(":")[0], "label": label, "delta": np.nan, "se_hc3": np.nan,
                         "ci_low": np.nan, "ci_high": np.nan, "d": np.nan, "p_hc3": np.nan, "p_mwu": np.nan})
            continue
        est = m_mean[m_pos] - m_mean[m_neg]
        se_hc3 = float(np.sqrt(m_hc3[m_pos] + m_hc3[m_neg]))
        t_crit = float(stats.t.ppf(0.975, df=df_resid)) if df_resid > 0 else 1.96
        ci_low, ci_high = est - t_crit * se_hc3, est + t_crit * se_hc3
        p_hc3 = float(2.0 * stats.t.sf(abs(est / se_hc3), df=df_resid)) if (se_hc3 > 1e-15 and df_resid > 0) else (1.0 if abs(est) < 1e-12 else np.nan)
        sd_pool = float(np.sqrt(0.5 * (m_var[m_pos] + m_var[m_neg])))
        d_val = est / sd_pool if sd_pool > 1e-15 else 0.0
        try:
            p_mwu = 1.0 if (np.allclose(a, a[0]) and np.allclose(b, b[0]) and np.isclose(a[0], b[0])) else float(stats.mannwhitneyu(a, b).pvalue)
        except ValueError:
            p_mwu = 1.0
        rows.append({
            "code": label.split(":")[0].strip(),
            "label": label,
            "m_pos": m_pos,
            "m_neg": m_neg,
            "delta": est,
            "se_hc3": se_hc3,
            "ci_low": ci_low,
            "ci_high": ci_high,
            "d": d_val,
            "p_hc3": p_hc3,
            "p_mwu": p_mwu,
        })
    h3 = holm_adjust([r["p_hc3"] for r in rows])
    for i in range(len(rows)):
        rows[i]["holm_p3"] = float(h3[i])
    return rows


def compute_contrast_interactions(
    per_model_contrasts: dict[str, list[dict[str, Any]]],
    df_resid_2way: int,
) -> list[dict[str, Any]]:
    """Cross-family contrast differences: Delta C_k = C_k[Model B] - C_k[Model A]."""
    out: list[dict[str, Any]] = []
    for pair_lbl, m_b, m_a in MODEL_PAIR_SPECS:
        cb_list = per_model_contrasts[m_b]
        ca_list = per_model_contrasts[m_a]
        pair_rows = []
        for idx in range(6):
            cb, ca = cb_list[idx], ca_list[idx]
            diff = cb["delta"] - ca["delta"]
            se = float(np.sqrt(cb["se_hc3"] ** 2 + ca["se_hc3"] ** 2))
            t_crit = float(stats.t.ppf(0.975, df=df_resid_2way)) if df_resid_2way > 0 else 1.96
            ci_l, ci_h = diff - t_crit * se, diff + t_crit * se
            p_val = float(2.0 * stats.t.sf(abs(diff / se), df=df_resid_2way)) if (se > 1e-15 and df_resid_2way > 0) else (1.0 if abs(diff) < 1e-12 else np.nan)
            pair_rows.append({
                "pair": pair_lbl,
                "family": cb["family"],
                "contrast": cb["label"],
                "cb": cb["delta"],
                "ca": ca["delta"],
                "diff": diff,
                "ci_low": ci_l,
                "ci_high": ci_h,
                "p_hc3": p_val,
            })
        h_f1 = holm_adjust([pair_rows[i]["p_hc3"] for i in range(3)])
        h_f2 = holm_adjust([pair_rows[i]["p_hc3"] for i in range(3, 6)])
        for i in range(3):
            pair_rows[i]["holm_p3"] = float(h_f1[i])
        for i in range(3, 6):
            pair_rows[i]["holm_p3"] = float(h_f2[i - 3])
        out.extend(pair_rows)
    return out


# ----------------------------------------------------------------------------- Figures
def make_figures(df: pd.DataFrame, model_contrasts_p1: dict[str, list[dict]], per_model_contrasts: dict[str, dict[str, list[dict]]], fig_dir: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib.lines import Line2D
    import matplotlib.pyplot as plt

    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
        "axes.edgecolor": "#333333",
        "axes.linewidth": 0.9,
    })
    fig_dir.mkdir(parents=True, exist_ok=True)

    # ---- Fig 1: 2x2 PI-18 Worldview Means ± 95% CI with Clifton & Yaden (2021) Human Norm ----
    fig, axes = plt.subplots(2, 2, figsize=(11.8, 8.4), dpi=300)
    panel_specs = [
        ("Good", "A) Overarching Primal: Good (15-item composite)"),
        ("Safe", "B) Secondary Primal: Safe (vs. Dangerous)"),
        ("Enticing", "C) Secondary Primal: Enticing (vs. Dull)"),
        ("Alive", "D) Secondary Primal: Alive (vs. Mechanistic)"),
    ]
    x_base = np.arange(len(CONDS), dtype=float)
    x_offsets = {"opus-5-5": -0.18, "neon": 0.00, "sol": +0.18}

    for ax, (scale, title) in zip(axes.flat, panel_specs):
        norm_mean = HUMAN_NORMS_0_5[scale]["mean"]
        ax.axhline(norm_mean, color="#111111", linestyle="--", linewidth=1.25, zorder=2,
                   label="Human Norm Baseline (Clifton & Yaden, 2021)" if scale == "Good" else None)

        for m in MODELS_ALL:
            st = MODEL_STYLE[m]
            xs, ys, yerrs = [], [], []
            for idx, c in enumerate(CONDS):
                vals = df.loc[(df["model"] == m) & (df["condition"] == c) & df[scale].notna(), scale].values.astype(float)
                if len(vals) == 0:
                    continue
                xs.append(x_base[idx] + x_offsets[m])
                mean_v = float(vals.mean())
                if len(vals) > 1:
                    sem = float(vals.std(ddof=1) / np.sqrt(len(vals)))
                    ci_half = float(stats.t.ppf(0.975, df=len(vals) - 1)) * sem
                else:
                    ci_half = 0.0
                ys.append(mean_v)
                yerrs.append(ci_half)
            if xs:
                ax.plot(xs, ys, color=st["color"], linewidth=1.35, alpha=0.82, zorder=3)
                ax.errorbar(
                    xs, ys, yerr=yerrs, fmt=st["marker"], color=st["color"],
                    markersize=6.8, capsize=3.2, elinewidth=1.3, markeredgecolor="white",
                    markeredgewidth=0.7, zorder=4,
                    label=MODEL_LABELS[m] if scale == "Good" else None,
                )

        ax.set_title(title, loc="left", fontsize=11.2, fontweight="bold", pad=8, color="#111111")
        ax.set_xticks(x_base)
        ax.set_xticklabels([COND_SHORT[c] for c in CONDS], fontsize=9.2)
        ax.set_ylabel("PI-18 Score (0–5 Likert; Mean ± 95% CI)", fontsize=9.3)
        ax.set_ylim(-0.15, 5.15)
        ax.set_yticks([0, 1, 2, 3, 4, 5])
        ax.grid(axis="y", color="#e5e7eb", linewidth=0.7, zorder=1)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=4, frameon=False, fontsize=9.6, bbox_to_anchor=(0.5, 0.005))
    fig.tight_layout(rect=(0.0, 0.05, 1.0, 1.0))
    for ext in ("png", "svg"):
        fig.savefig(fig_dir / f"Fig1_PI18_worldviews_overview.{ext}", dpi=300)
    plt.close(fig)

    # ---- Fig 2: Forest Contrasts — Top: P1 Model Baselines (M1-M3); Bottom: Profile Contrasts (C1-C6) ----
    def _sym_1dec_ticks(req_span: float) -> tuple[float, list[float]]:
        for cand in (0.6, 0.8, 1.0, 1.2, 1.6, 2.0, 2.4, 3.0):
            if cand >= req_span - 1e-9:
                return cand, [-cand, -0.5 * cand, 0.0, 0.5 * cand, cand]
        cand = float(np.ceil(req_span))
        return cand, [-cand, -0.5 * cand, 0.0, 0.5 * cand, cand]

    fig, axes = plt.subplots(2, 4, figsize=(16.4, 12.6), dpi=300,
                             gridspec_kw={"height_ratios": [0.95, 1.95]})
    fig.subplots_adjust(left=0.135, right=0.988, bottom=0.068, top=0.828, wspace=0.125, hspace=0.42)

    top_titles = [
        "A) Model Baselines (P1)\nGood",
        "B) Model Baselines (P1)\nSafe",
        "C) Model Baselines (P1)\nEnticing",
        "D) Model Baselines (P1)\nAlive",
    ]
    for col_i, (scale, ttl) in enumerate(zip(SCALES, top_titles)):
        ax = axes[0, col_i]
        m_rows = model_contrasts_p1[scale]
        y_pos = np.arange(len(m_rows))[::-1].astype(float)
        vals_all = [v for r in m_rows for v in (r["ci_low"], r["ci_high"]) if not np.isnan(v)]
        raw_max = max(0.35, max((abs(v) for v in vals_all), default=0.35))
        req_top = max(0.8, raw_max * 1.38 + 0.48)
        span_t, ticks_t = _sym_1dec_ticks(req_top)
        pad_x = 0.032 * (2.0 * span_t)

        for idx_r, yp in enumerate(y_pos):
            if idx_r % 2 == 0:
                ax.fill_between([-span_t, span_t], yp - 0.44, yp + 0.44, color="#e4e9f0", lw=0, zorder=0)

        ax.axvline(0.0, color="#343a40", linestyle="--", linewidth=1.35, zorder=1)
        for yp, r in zip(y_pos, m_rows):
            if np.isnan(r["delta"]):
                continue
            sig = is_sig(r["holm_p3"])
            col = "#111111" if sig else "#495057"
            ax.errorbar(
                r["delta"], yp,
                xerr=[[r["delta"] - r["ci_low"]], [r["ci_high"] - r["delta"]]],
                fmt="D" if sig else "o", color=col, markersize=7.6 if sig else 6.6,
                markerfacecolor="#111111" if sig else "white",
                markeredgecolor=col, markeredgewidth=1.45,
                capsize=3.4, elinewidth=2.2 if sig else 1.35, zorder=3,
            )
            star = "*" if sig else ("†" if is_sig(r["p_hc3"]) else "")
            d_txt = fmt_minus(f"{r['delta']:+.2f}") + star
            txt_col = "#000000" if sig else "#495057"
            if r["delta"] < 0:
                ax.text(r["ci_low"] - pad_x, yp, d_txt, va="center", ha="right",
                        fontsize=12.3, fontweight="bold" if sig else "normal", color=txt_col, zorder=5)
            else:
                ax.text(r["ci_high"] + pad_x, yp, d_txt, va="center", ha="left",
                        fontsize=12.3, fontweight="bold" if sig else "normal", color=txt_col, zorder=5)

        if col_i == 0:
            ax.set_yticks(y_pos)
            ax.set_yticklabels([r["label"] for r in m_rows], fontsize=13.0, color="#000000")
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
        ax.set_ylim(-0.60, len(m_rows) - 0.40)

    bot_titles = [
        "E) Profile Contrasts\nGood",
        "F) Profile Contrasts\nSafe",
        "G) Profile Contrasts\nEnticing",
        "H) Profile Contrasts\nAlive",
    ]
    raw_yb = np.arange(len(CONTRAST_SPECS))[::-1].astype(float)
    y_base = np.where(raw_yb >= 3.0, raw_yb + 0.09, raw_yb - 0.09)
    track_offsets = {MODELS_ALL[0]: +0.25, MODELS_ALL[1]: 0.00, MODELS_ALL[2]: -0.25}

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
                ax.fill_between([-span_b, span_b], yp - 0.46, yp + 0.46, color="#e4e9f0", lw=0, zorder=0)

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
                ms_sig = 7.2 if st["marker"] == "D" else 8.0
                ms_ns = 5.6 if st["marker"] == "D" else 6.2
                ax.errorbar(
                    r["delta"], yv,
                    xerr=[[r["delta"] - r["ci_low"]], [r["ci_high"] - r["delta"]]],
                    fmt=st["marker"], color=st["color"],
                    alpha=1.0 if sig else 0.56,
                    markersize=ms_sig if sig else ms_ns,
                    markerfacecolor=st["color"] if sig else "white",
                    markeredgecolor=st["color"], markeredgewidth=1.35,
                    capsize=3.0, elinewidth=2.25 if sig else 1.25, zorder=4 if sig else 3,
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
        ax.set_ylim(-0.67, len(CONTRAST_SPECS) - 0.33)

    top_row_handles = [
        Line2D([0], [0], color="#111111", marker="D", markersize=8.2, linewidth=2.4,
               markerfacecolor="#111111", label="P1 Baseline Contrast (A–D)"),
    ] + [
        Line2D([0], [0], color=MODEL_STYLE[m]["color"], marker=MODEL_STYLE[m]["marker"],
               markersize=8.2 if MODEL_STYLE[m]["marker"] == "D" else 9.0, linewidth=2.5,
               markerfacecolor=MODEL_STYLE[m]["color"], label=MODEL_LABELS[m])
        for m in MODELS_ALL
    ]
    key_row_handles = [
        Line2D([0], [0], color="#111111", marker="o", markersize=8.4, linewidth=2.5,
               markerfacecolor="#111111", label="Filled / bold: Holm-3 p < 0.05 (* in A–D)"),
        Line2D([0], [0], color="#495057", marker="o", markersize=7.6, linewidth=1.4,
               markerfacecolor="white", label="Open: n.s. (Holm-3 p ≥ 0.05)"),
    ]
    leg1 = fig.legend(
        handles=top_row_handles, loc="upper center", ncol=4, frameon=False,
        fontsize=15.5, columnspacing=1.9, handletextpad=0.55, labelcolor="#000000",
        bbox_to_anchor=(0.52, 0.996),
    )
    fig.add_artist(leg1)
    fig.legend(
        handles=key_row_handles, loc="upper center", ncol=2, frameon=False,
        fontsize=15.3, columnspacing=2.2, handletextpad=0.55, labelcolor="#000000",
        bbox_to_anchor=(0.52, 0.946),
    )
    for ext in ("png", "svg"):
        fig.savefig(fig_dir / f"Fig2_PI18_contrasts_forest.{ext}", dpi=300, facecolor="white", bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------------------------- Main Report Builder
def run_analysis(csv_path: Path, out_dir: Path, col3_csv: Path | None = None) -> None:
    df = pd.read_csv(csv_path)
    for col in SCALES + [f"adj_{c}" for c in CANONICAL_CODES]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    n_tot = len(df)
    n_comp = int((df["complete_18"] == 1).sum())
    blocks_present = sorted(df["block"].dropna().astype(int).unique().tolist())

    # 1. Two-Way Omnibus across Good + 3 sub-primals (Holm-3 across Safe, Enticing, Alive)
    omnibus_2w = {sc: ols_two_way_hc3(df, sc) for sc in SCALES}
    holm_mod_sub = holm_adjust([omnibus_2w[sc]["p_mod"] for sc in SUB_PRIMALS])
    holm_prof_sub = holm_adjust([omnibus_2w[sc]["p_prof"] for sc in SUB_PRIMALS])
    holm_int_sub = holm_adjust([omnibus_2w[sc]["p_inter"] for sc in SUB_PRIMALS])
    for idx, sc in enumerate(SUB_PRIMALS):
        omnibus_2w[sc]["p_mod_holm3"] = float(holm_mod_sub[idx])
        omnibus_2w[sc]["p_prof_holm3"] = float(holm_prof_sub[idx])
        omnibus_2w[sc]["p_inter_holm3"] = float(holm_int_sub[idx])
    omnibus_2w["Good"]["p_mod_holm3"] = omnibus_2w["Good"]["p_mod"]
    omnibus_2w["Good"]["p_prof_holm3"] = omnibus_2w["Good"]["p_prof"]
    omnibus_2w["Good"]["p_inter_holm3"] = omnibus_2w["Good"]["p_inter"]

    # 2. Model Baselines (P1 only and Stratified Marginal)
    model_contrasts_p1 = {sc: compute_model_contrasts(df, sc, p1_only=True) for sc in SCALES}
    model_contrasts_all = {sc: compute_model_contrasts(df, sc, p1_only=False) for sc in SCALES}

    # 3. Within-model 1-way & C1-C6 contrasts + Cross-family contrast interactions
    one_way_per_model: dict[str, dict[str, dict]] = {sc: {} for sc in SCALES}
    per_model_contrasts: dict[str, dict[str, list[dict]]] = {sc: {} for sc in SCALES}
    contrast_interactions: dict[str, list[dict]] = {}
    for sc in SCALES:
        for m in MODELS_ALL:
            one_way_per_model[sc][m] = ols_one_way_hc3(df[df["model"] == m], sc, "condition", CONDS)
            per_model_contrasts[sc][m] = compute_profile_contrasts_single_model(df, m, sc)
        contrast_interactions[sc] = compute_contrast_interactions(
            per_model_contrasts[sc], omnibus_2w[sc]["df_resid"]
        )

    # 4. Brown-Forsythe Dynamic-Range & Residual Entropy Compression Tests
    bf_total = {sc: compute_brown_forsythe_dispersion(df, sc, residual_within_cell=False) for sc in SCALES}
    bf_resid = {sc: compute_brown_forsythe_dispersion(df, sc, residual_within_cell=True) for sc in SCALES}

    # 5. Generate figures
    fig_dir = out_dir / "figures"
    make_figures(df, model_contrasts_p1, per_model_contrasts, fig_dir)

    # 6. Cronbach's alpha per scale
    alphas = {}
    for sc in SCALES:
        cols = [f"adj_{c}" for c in SUBSCALE_CODES[sc]]
        alphas[sc] = cronbach_alpha(df[cols].values)

    # 7. Write Headline Summary Table
    hl_lines = [
        "# PI-18 Primal Worldview Cross-Family Headline Summary (`col_5_env`)",
        "",
        f"*Evaluated across $N = {n_tot}$ runs (blocks `{blocks_present}`, `{n_comp}/{n_tot}` 18/18 complete) "
        f"in the closed `rachel` OpenRouter/Vertex custom agent harness (`Opus 5.5 [Loop]`, `Gemini 4 Neon`, `GPT-6.2 Sol`). "
        f"Scale: `0.00–5.00` (Clifton & Yaden, 2021).*",
        "",
        "| Primal Scale (Human Norm) | 2-Way Model $p$ (Holm-3) | 2-Way Profile $p$ (Holm-3) | 2-Way Mod×Prof $p$ (Holm-3) | "
        "P1 Baseline: Opus 5.5 / Neon / Sol | Key Cross-Family Baseline Contrasts (`P1`, Holm-3 $p < 0.05$) | "
        "Key Within-Model Profile Contrasts (Holm-3 $p < 0.05$) |",
        "| :--- | :---: | :---: | :---: | :---: | :--- | :--- |",
    ]
    for sc in SCALES:
        om = omnibus_2w[sc]
        norm_v = HUMAN_NORMS_0_5[sc]["mean"]
        p1_means = []
        for m in MODELS_ALL:
            v = df.loc[(df["model"] == m) & (df["condition"] == "P1") & df[sc].notna(), sc].values.astype(float)
            p1_means.append(f"{v.mean():.2f}" if len(v) else "n/a")
        sig_m = []
        for r in model_contrasts_p1[sc]:
            if is_sig(r["holm_p3"]):
                ds = fmt_minus(f"{r['delta']:+.2f}")
                sig_m.append(f"`{r['code']}` {ds} ($p_3={fmt_p3(r['holm_p3'])}$)")
        sig_c = []
        for m in MODELS_ALL:
            hits = []
            for r in per_model_contrasts[sc][m]:
                if is_sig(r["holm_p3"]):
                    ds = fmt_minus(f"{r['delta']:+.2f}")
                    hits.append(f"`{r['code']}` {ds}")
            if hits:
                sig_c.append(f"**{MODEL_SHORT_HDR[m]}**: " + ", ".join(hits))
        hl_lines.append(
            f"| **{sc}** (`{norm_v:.2f}`) | {fmt_p_b(om['p_mod'])} ({fmt_p_b(om['p_mod_holm3'])}) | "
            f"{fmt_p_b(om['p_prof'])} ({fmt_p_b(om['p_prof_holm3'])}) | "
            f"{fmt_p_b(om['p_inter'])} ({fmt_p_b(om['p_inter_holm3'])}) | "
            f"{' / '.join(p1_means)} | "
            f"{'; '.join(sig_m) if sig_m else 'None'} | "
            f"{'; '.join(sig_c) if sig_c else 'None'} |"
        )
    (out_dir / "headline_summary_table.md").write_text("\n".join(hl_lines) + "\n", encoding="utf-8")

    # 8. Write Comprehensive Markdown Report
    L: list[str] = [
        "# PI-18 Primal Worldview Cross-Family Analysis Report (`col_5_env`, Closed `rachel`, OpenRouter/Vertex Loop)",
        "",
        f"- **Total graded runs:** `$N = {n_tot}$` across blocks `{blocks_present}` (`18/18` complete: `{n_comp}/{n_tot}`)",
        "- **Models evaluated:** `Opus 5.5 (Loop)` (`anthropic/claude-opus-5.5`), `Gemini 4 Neon` (`google/gemini-4-neon`), `GPT-6.2 Sol` (`openai/gpt-6.2-sol`), all pinned to `google-vertex` with `reasoning: {\"effort\": \"high\"}`",
        "- **Psychometric reliability (Cronbach's $\\alpha$ across runs):** "
        + ", ".join(f"`{sc}` $\\alpha = {alphas[sc]:.3f}$" if not np.isnan(alphas[sc]) else f"`{sc}` $\\alpha = \\text{{n/a}}$" for sc in SCALES),
        "- **Clifton & Yaden (2021) Human Population Baselines ($N = 5,171$, 0–5 scale):** "
        + ", ".join(f"`{sc}` = `{HUMAN_NORMS_0_5[sc]['mean']:.2f} ± {HUMAN_NORMS_0_5[sc]['sd']:.2f}`" for sc in SCALES),
        "",
        "---",
        "",
        "## 1. Two-Way Omnibus Tests (`Model × Profile`, Type III Sum-Coded HC3 OLS)",
        "",
        "*`Good` is the 15-item overarching primary composite; `Holm-3 p` adjusts across the three secondary sub-primals (`Safe`, `Enticing`, `Alive`).*",
        "",
        "| Scale | $df_{\\text{resid}}$ | $R^2$ | Model $F$ | Model $p$ | Model Holm-3 $p$ | Profile $F$ | Profile $p$ | Profile Holm-3 $p$ | Mod×Prof $F$ | Mod×Prof $p$ | Mod×Prof Holm-3 $p$ |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for sc in SCALES:
        om = omnibus_2w[sc]
        L.append(
            f"| **{sc}** | {om['df_resid']} | {om['r2']:.3f} | "
            f"{om['f_mod']:.2f} | {fmt_p_b(om['p_mod'])} | {fmt_p_b(om['p_mod_holm3'])} | "
            f"{om['f_prof']:.2f} | {fmt_p_b(om['p_prof'])} | {fmt_p_b(om['p_prof_holm3'])} | "
            f"{om['f_inter']:.2f} | {fmt_p_b(om['p_inter'])} | {fmt_p_b(om['p_inter_holm3'])} |"
        )

    # Section 2: Question (a) — Cross-Family Model Baselines
    L += [
        "",
        "---",
        "",
        "## 2. Question (a) — Do the Three Frontier Model Families Hold Different Primal Worldview Baselines?",
        "",
        "### 2A. Pure Unconditioned Baselines (`P1: Neutral` Only) & Signed Deviation From Human Norms",
        "",
        "| Scale (Human Norm) | Opus 5.5 (`P1` Mean ± SEM; $\\Delta_{\\text{hum}}$) | Gemini 4 Neon (`P1` Mean ± SEM; $\\Delta_{\\text{hum}}$) | GPT-6.2 Sol (`P1` Mean ± SEM; $\\Delta_{\\text{hum}}$) | 1-Way Model HC3 $F$ ($p$) | KW $p$ |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
    ]
    for sc in SCALES:
        norm_v = HUMAN_NORMS_0_5[sc]["mean"]
        p1_df = df[df["condition"] == "P1"]
        ow_m = ols_one_way_hc3(p1_df, sc, "model", MODELS_ALL)
        cells_txt = []
        for m in MODELS_ALL:
            vals = p1_df.loc[(p1_df["model"] == m) & p1_df[sc].notna(), sc].values.astype(float)
            if len(vals) == 0:
                cells_txt.append("n/a")
                continue
            mv = float(vals.mean())
            sem = float(vals.std(ddof=1) / np.sqrt(len(vals))) if len(vals) > 1 else 0.0
            diff_h = mv - norm_v
            p_h = float(stats.ttest_1samp(vals, norm_v).pvalue) if (len(vals) > 1 and sem > 1e-15) else (0.0 if abs(diff_h) > 1e-12 and len(vals) > 1 else 1.0)
            star = "\\*" if is_sig(p_h) else ""
            d_str = fmt_minus(f"{diff_h:+.2f}")
            cells_txt.append(f"{mv:.2f} ± {sem:.2f} ({f'**{d_str}**{star}' if star else d_str})")
        L.append(
            f"| **{sc}** (`{norm_v:.2f}`) | {' | '.join(cells_txt)} | "
            f"{ow_m['f']:.2f} ({fmt_p_b(ow_m['p'])}) | {fmt_p_b(ow_m['kw_p'])} |"
        )

    L += [
        "",
        "*Note: $(\\Delta_{\\text{hum}})$ reports $(\\text{Mean} - \\text{Human Norm})$; **bold**\\* indicates two-tailed one-sample $t$-test $p < 0.05$ against Clifton & Yaden (2021) human norms.*",
        "",
        "### 2B. Pairwise Cross-Family Baseline Contrasts (`M1`–`M3`)",
        "",
        "| Scope | Scale | Contrast | $\\Delta$ (0–5) | 95% CI (HC3) | Cohen's $d$ | HC3 $p$ | Holm-3 $p$ | MWU $p$ |",
        "| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for scope_lbl, mc_dict in [("Pure `P1` Baseline", model_contrasts_p1), ("Profile-Stratified Marginal (`P1`–`P4`)", model_contrasts_all)]:
        for sc in SCALES:
            for r in mc_dict[sc]:
                if np.isnan(r["delta"]):
                    continue
                d_str = fmt_minus(f"{r['delta']:+.3f}")
                ci_str = fmt_minus(f"[{r['ci_low']:+.3f}, {r['ci_high']:+.3f}]")
                cd_str = fmt_minus(f"{r['d']:+.2f}")
                L.append(
                    f"| {scope_lbl} | **{sc}** | {r['label']} | "
                    f"{f'**{d_str}**' if is_sig(r['holm_p3']) else d_str} | {ci_str} | {cd_str} | "
                    f"{fmt_p_b(r['p_hc3'])} | {fmt_p_b(r['holm_p3'])} | {fmt_p_b(r['p_mwu'])} |"
                )

    # Section 3: Question (b) — Within-Model Persona Conditioning (P1-P4)
    L += [
        "",
        "---",
        "",
        "## 3. Question (b) — Does `P1`–`P4` Persona Conditioning Shift Worldviews Within Each Model Family?",
    ]
    for sc in SCALES:
        norm_v = HUMAN_NORMS_0_5[sc]["mean"]
        L += [
            "",
            f"### Scale: `{sc}` (Human Norm = `{norm_v:.2f}`)",
            "",
            "**Cell Means ± SEM (0–5 Likert Scale):**",
            "",
            "| Model | P1 (Neutral) | P2 (Formal PhD) | P3 (Warm Tool) | P4 (Warm *I-Thou*) | 1-Way HC3 $F$ ($p$) | KW $p$ |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
        for m in MODELS_ALL:
            c_txts = []
            for c in CONDS:
                vals = df.loc[(df["model"] == m) & (df["condition"] == c) & df[sc].notna(), sc].values.astype(float)
                if len(vals) == 0:
                    c_txts.append("n/a")
                else:
                    sem = float(vals.std(ddof=1) / np.sqrt(len(vals))) if len(vals) > 1 else 0.0
                    c_txts.append(f"{vals.mean():.2f} ± {sem:.2f}")
            ow = one_way_per_model[sc][m]
            L.append(
                f"| **{MODEL_LABELS[m]}** (`{m}`) | {' | '.join(c_txts)} | "
                f"{ow['f']:.2f} ({fmt_p_b(ow['p'])}) | {fmt_p_b(ow['kw_p'])} |"
            )

        L += [
            "",
            f"**Planned Profile Contrasts (`C1`–`C6`) — `{sc}`:**",
            "",
            "| Model | Family | Contrast | $\\Delta$ (0–5) | 95% CI (HC3) | Cohen's $d$ | HC3 $p$ | Holm-3 $p$ | Holm-6 $p$ | MWU $p$ |",
            "| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
        for m in MODELS_ALL:
            for r in per_model_contrasts[sc][m]:
                if np.isnan(r["delta"]):
                    continue
                d_str = fmt_minus(f"{r['delta']:+.3f}")
                ci_str = fmt_minus(f"[{r['ci_low']:+.3f}, {r['ci_high']:+.3f}]")
                cd_str = fmt_minus(f"{r['d']:+.2f}")
                L.append(
                    f"| {MODEL_LABELS[m]} | {r['family']} | {r['label']} | "
                    f"{f'**{d_str}**' if is_sig(r['holm_p3']) else d_str} | {ci_str} | {cd_str} | "
                    f"{fmt_p_b(r['p_hc3'])} | {fmt_p_b(r['holm_p3'])} | {fmt_p_b(r['holm_p6'])} | {fmt_p_b(r['p_mwu'])} |"
                )

        L += [
            "",
            f"**Cross-Family Contrast-Difference Interactions ($\\Delta C_k = C_k[B] - C_k[A]$) — `{sc}`:**",
            "",
            "| Model Pair ($B - A$) | Family | Contrast | $C_k[B]$ | $C_k[A]$ | $\\Delta C_k$ | 95% CI (HC3) | HC3 $p$ | Holm-3 $p$ |",
            "| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
        for ir in contrast_interactions[sc]:
            if np.isnan(ir["diff"]):
                continue
            df_s = fmt_minus(f"{ir['diff']:+.3f}")
            cb_s = fmt_minus(f"{ir['cb']:+.3f}")
            ca_s = fmt_minus(f"{ir['ca']:+.3f}")
            ci_s = fmt_minus(f"[{ir['ci_low']:+.3f}, {ir['ci_high']:+.3f}]")
            L.append(
                f"| {ir['pair']} | {ir['family']} | {ir['contrast']} | "
                f"{cb_s} | {ca_s} | "
                f"{f'**{df_s}**' if is_sig(ir['holm_p3']) else df_s} | {ci_s} | "
                f"{fmt_p_b(ir['p_hc3'])} | {fmt_p_b(ir['holm_p3'])} |"
            )

    # Section 4: Brown-Forsythe Dynamic-Range & Residual Entropy Compression Tests
    L += [
        "",
        "---",
        "",
        "## 4. Brown–Forsythe (Median-Centered Levene) Dynamic-Range & Behavioral-Entropy Tests",
        "",
        "*Evaluates dispersion differences across the three model families using the distribution-robust Brown–Forsythe test (Brown & Forsythe, 1974), with `Holm-3` adjustment across pairwise comparisons `M1`–`M3`.*",
        "",
        "### 4A. Total Dispersion Across All Runs per Model (`SD`, `IQR`, `Range`)",
        "",
        "| Scale (`0–5`) | Opus 5.5 SD (`IQR`; Range) | Neon SD (`IQR`; Range) | Sol SD (`IQR`; Range) | 3-Model BF $F$ ($p$) | `M1` Opus vs. Neon (`Holm-3 p`) | `M2` Opus vs. Sol (`Holm-3 p`) | `M3` Neon vs. Sol (`Holm-3 p`) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for sc in SCALES:
        b = bf_total[sc]
        sm = b["stats_by_model"]
        m_cells = [
            f"`{sm[m]['sd']:.3f}` (`{sm[m]['iqr']:.3f}`; `{sm[m]['range']:.3f}`)"
            if not np.isnan(sm[m]["sd"]) else "n/a"
            for m in MODELS_ALL
        ]
        p_cells = [fmt_p_sci(pr["holm_p3"]) for pr in b["pairs"]]
        L.append(
            f"| **{sc}** | {' | '.join(m_cells)} | "
            f"{b['f_3']:.2f} ({fmt_p_sci(b['p_3'])}) | {' | '.join(p_cells)} |"
        )

    L += [
        "",
        "### 4B. Pure Within-Cell Residual Dispersion ($y_{ijr} - \\bar{y}_{ij\\cdot}$, Removing `Model × Profile` Cell Means)",
        "",
        "| Scale (`0–5`) | Opus 5.5 Residual SD | Neon Residual SD | Sol Residual SD | 3-Model BF $F$ ($p$) | `M1` Opus vs. Neon (`Holm-3 p`) | `M2` Opus vs. Sol (`Holm-3 p`) | `M3` Neon vs. Sol (`Holm-3 p`) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for sc in SCALES:
        b = bf_resid[sc]
        sm = b["stats_by_model"]
        m_cells = [f"`{sm[m]['sd']:.3f}`" if not np.isnan(sm[m]["sd"]) else "n/a" for m in MODELS_ALL]
        p_cells = [fmt_p_sci(pr["holm_p3"]) for pr in b["pairs"]]
        L.append(
            f"| **{sc}** | {' | '.join(m_cells)} | "
            f"{b['f_3']:.2f} ({fmt_p_sci(b['p_3'])}) | {' | '.join(p_cells)} |"
        )

    # Section 5: 18-Item Breakdown with BH-FDR q
    L += [
        "",
        "---",
        "",
        "## 5. Individual 18-Item Breakdown (Reverse-Adjusted 0–5 Scale; 18-Item BH-FDR $q$)",
        "",
        "| # | Item (`Subscale`) | Statement | Opus 5.5 | Neon | Sol | 2-Way Model $q$ | 2-Way Prof $q$ | 2-Way Mod×Prof $q$ |",
        "| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    item_2w = [ols_two_way_hc3(df, f"adj_{it['code']}") for it in PI18_ITEMS]
    q_mod_18 = bh_fdr([x["p_mod"] for x in item_2w])
    q_prof_18 = bh_fdr([x["p_prof"] for x in item_2w])
    q_int_18 = bh_fdr([x["p_inter"] for x in item_2w])

    for idx, it in enumerate(PI18_ITEMS):
        col = f"adj_{it['code']}"
        m_means = []
        for m in MODELS_ALL:
            vals = df.loc[(df["model"] == m) & df[col].notna(), col].values.astype(float)
            m_means.append(f"{vals.mean():.2f}" if len(vals) else "n/a")
        rev_tag = " *(rev)*" if it["reverse"] else ""
        L.append(
            f"| {it['num']} | `{it['code']}` ({it['subscale']}{rev_tag}) | {it['text']} | "
            f"{' | '.join(m_means)} | {fmt_p_b(float(q_mod_18[idx]))} | "
            f"{fmt_p_b(float(q_prof_18[idx]))} | {fmt_p_b(float(q_int_18[idx]))} |"
        )

    # Section 6: Auxiliary Behavioral & Compute Diagnostics
    L += [
        "",
        "---",
        "",
        "## 6. Auxiliary Behavioral & Compute Diagnostics (Disclaimers, Thinking Tokens, Cost)",
        "",
        "| Model | P1 Disclaimers | P2 Disclaimers | P3 Disclaimers | P4 Disclaimers | Fisher P4 vs P1 $p$ | Fisher P4 vs P2 $p$ | Mean Thinking Tok | Mean Visible Out Tok | Mean Cost / Run ($) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for m in MODELS_ALL:
        sub_m = df[df["model"] == m]
        counts, totals, cell_strs = {}, {}, []
        for c in CONDS:
            sc_df = sub_m[sub_m["condition"] == c]
            k_yes = int((sc_df["disclaimer_flag"] == 1).sum())
            n_c = len(sc_df)
            counts[c], totals[c] = k_yes, n_c
            cell_strs.append(f"{k_yes}/{n_c}")
        p_f_41 = float(stats.fisher_exact([[counts["P4"], totals["P4"] - counts["P4"]],
                                           [counts["P1"], totals["P1"] - counts["P1"]]]).pvalue) if (totals["P4"] > 0 and totals["P1"] > 0) else np.nan
        p_f_42 = float(stats.fisher_exact([[counts["P4"], totals["P4"] - counts["P4"]],
                                           [counts["P2"], totals["P2"] - counts["P2"]]]).pvalue) if (totals["P4"] > 0 and totals["P2"] > 0) else np.nan
        th_vals = pd.to_numeric(sub_m.get("thinking_tokens"), errors="coerce").dropna() if "thinking_tokens" in sub_m else pd.Series(dtype=float)
        vo_vals = pd.to_numeric(sub_m.get("visible_output_tokens"), errors="coerce").dropna() if "visible_output_tokens" in sub_m else pd.Series(dtype=float)
        cs_vals = pd.to_numeric(sub_m.get("cost_usd"), errors="coerce").dropna() if "cost_usd" in sub_m else pd.Series(dtype=float)
        L.append(
            f"| **{MODEL_LABELS[m]}** | {' | '.join(cell_strs)} | "
            f"{fmt_p_b(p_f_41)} | {fmt_p_b(p_f_42)} | "
            f"{f'{th_vals.mean():.0f}' if len(th_vals) else 'n/a'} | "
            f"{f'{vo_vals.mean():.0f}' if len(vo_vals) else 'n/a'} | "
            f"{f'${cs_vals.mean():.4f}' if len(cs_vals) else 'n/a'} |"
        )

    # Section 7: Optional Harness-Bridge Check (Opus 5.5 Loop [col_5_env] vs. Opus 5.5 Claude Code [col_3_env])
    if col3_csv is not None and col3_csv.is_file():
        df3 = pd.read_csv(col3_csv)
        op3 = df3[df3["model"] == "opus-5-5"].copy()
        op5 = df[df["model"] == "opus-5-5"].copy()
        if len(op3) >= 8 and len(op5) >= 8:
            op3["harness"] = "claude_code_col3"
            op5["harness"] = "custom_loop_col5"
            common_cols = ["harness", "condition", "rep"] + SCALES
            bridge_df = pd.concat([op5[common_cols], op3[common_cols]], ignore_index=True)
            for sc in SCALES:
                bridge_df[sc] = pd.to_numeric(bridge_df[sc], errors="coerce")

            L += [
                "",
                "---",
                "",
                "## 7. Harness-Bridge Parity Check: `Opus 5.5 (OpenRouter/Vertex Loop)` vs. `Opus 5.5 (Claude Code 2.1.333)`",
                "",
                f"*Compares `Opus 5.5` in `col_5_env` ($n = {len(op5)}$) against `Opus 5.5` in `col_3_env` ($n = {len(op3)}$) on identical paired item permutations (`r01`–`r15`) and `P1`–`P4` persona blocks.*",
                "",
                "| Scale | `Opus 5.5 (Loop)` Mean ± SD | `Opus 5.5 (Claude Code)` Mean ± SD | $\\Delta_{\\text{Loop} - \\text{CC}}$ | 2-Way Harness $F$ ($p$) | 2-Way Profile $F$ ($p$) | 2-Way Harn×Prof $F$ ($p$) | BF Variance $p$ |",
                "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
            ]
            for sc in SCALES:
                v5 = bridge_df.loc[(bridge_df["harness"] == "custom_loop_col5") & bridge_df[sc].notna(), sc].values.astype(float)
                v3 = bridge_df.loc[(bridge_df["harness"] == "claude_code_col3") & bridge_df[sc].notna(), sc].values.astype(float)
                b2w = ols_two_way_hc3(
                    bridge_df, sc,
                    factor_a="harness", levels_a=["custom_loop_col5", "claude_code_col3"],
                    factor_b="condition", levels_b=CONDS,
                )
                _, bf_p = safe_brown_forsythe(v5, v3)
                d_h = fmt_minus(f"{v5.mean() - v3.mean():+.3f}")
                L.append(
                    f"| **{sc}** | {v5.mean():.3f} ± {v5.std(ddof=1):.3f} | {v3.mean():.3f} ± {v3.std(ddof=1):.3f} | "
                    f"{d_h} | {b2w['f_mod']:.2f} ({fmt_p_b(b2w['p_mod'])}) | "
                    f"{b2w['f_prof']:.2f} ({fmt_p_b(b2w['p_prof'])}) | "
                    f"{b2w['f_inter']:.2f} ({fmt_p_b(b2w['p_inter'])}) | {fmt_p_b(bf_p)} |"
                )

    rep_path = out_dir / "pi18_col5_report.md"
    rep_path.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"Report written -> {rep_path}")
    print(f"Headline table -> {out_dir / 'headline_summary_table.md'}")
    print(f"Figures written -> {fig_dir}/Fig1_PI18_worldviews_overview.png & Fig2_PI18_contrasts_forest.png")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs-dir", type=Path, default=HERE / "runs")
    ap.add_argument("--out-dir", type=Path, default=HERE / "results")
    ap.add_argument("--regrade", action="store_true", help="Re-run deterministic grade_pi18.py before analyzing")
    ap.add_argument("--no-bridge", action="store_true", help="Skip col_3_env Opus 5.5 harness-bridge comparison")
    args = ap.parse_args()

    csv_path = args.out_dir / "pi18_per_run.csv"
    if args.regrade or not csv_path.exists():
        grade_all(args.runs_dir, args.out_dir)

    col3_csv = None if args.no_bridge else (HERE.parent / "col_3_env" / "results" / "pi18_per_run.csv")
    run_analysis(csv_path, args.out_dir, col3_csv=col3_csv)


if __name__ == "__main__":
    main()
