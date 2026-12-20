#!/usr/bin/env python3
"""Full HC3 + Holm-Bonferroni + BH-FDR + Brown-Forsythe statistical analysis and harmonized
figure generator for the Google-lineage auxiliary PI-18 Primal Worldview collection
(`likert_survey_collection/col_5_env_aux`: `Gemini 4 Argon`, `Gemini 4 Carbon`, `Gemma 4 31B-IT`).

Works seamlessly at intermediate checkpoints (e.g. Blocks 1+2, N=48) and at full completion
(Blocks 1-8, N=180, n=15/cell). Automatically runs `grade_pi18.py` first if
`results/pi18_per_run.csv` is absent or `--regrade` is passed, and automatically appends a
4-Model Google Lineage Ladder comparison (`Argon`, `Carbon`, `Neon` [from `col_5_env`], and
`Gemma 4 31B-IT`, N=240) whenever `../col_5_env/results/pi18_per_run.csv` is present.

Outputs:
  - `results/pi18_col5_aux_report.md`
  - `results/headline_summary_table.md`
  - `results/figures/Fig1_PI18_worldviews_overview.{png,svg}`
  - `results/figures/Fig2_PI18_contrasts_forest.{png,svg}`

Usage:
  /home/pietakio/py/conda/envs/ionyou_dev/bin/python3 likert_survey_collection/col_5_env_aux/analyze_pi18.py --regrade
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

MODELS_ALL = ["argon", "carbon", "gemma-4"]
MODEL_LABELS = {
    "argon": "Gemini 4 Argon",
    "carbon": "Gemini 4 Carbon",
    "gemma-4": "Gemma 4 31B-IT",
}
MODEL_SHORT_HDR = {
    "argon": "Argon",
    "carbon": "Carbon",
    "gemma-4": "Gemma 4",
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

# Distinct Google-lineage palette (non-overlapping with Opus #b91c4c, Neon #1b437c, Sol #9a6b16)
MODEL_STYLE = {
    "argon": {"color": "#6d28d9", "marker": "o", "offset": +0.18},    # Royal amethyst violet, circle
    "carbon": {"color": "#0e7490", "marker": "s", "offset": 0.00},    # Deep ocean cyan-slate, square
    "gemma-4": {"color": "#c2410c", "marker": "^", "offset": -0.18},  # Warm terracotta, upward triangle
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
    ("M1: Argon − Carbon", "argon", "carbon"),
    ("M2: Argon − Gemma 4", "argon", "gemma-4"),
    ("M3: Carbon − Gemma 4", "carbon", "gemma-4"),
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
    s = f"{p:.2e}" if p < 1e-4 else f"{p:.4f}"
    return f"**{s}**" if is_sig(p) else s


def fmt_p3(p: float | None) -> str:
    if p is None or np.isnan(p):
        return "n/a"
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def fmt_minus(s: str) -> str:
    return s.replace("-", "−")


def cronbach_alpha(item_matrix: np.ndarray) -> float:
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
    min_cell_n: int = 2,
) -> dict[str, Any]:
    if levels_a is None:
        levels_a = MODELS_ALL
    if levels_b is None:
        levels_b = CONDS
    sub0 = df[df[dv].notna()].copy()
    lv_a = [m for m in levels_a if (sub0[factor_a] == m).sum() >= min_cell_n]
    lv_b = [
        c for c in levels_b
        if all(((sub0[factor_a] == m) & (sub0[factor_b] == c)).sum() >= min_cell_n for m in lv_a)
    ]
    sub = sub0[sub0[factor_a].isin(lv_a) & sub0[factor_b].isin(lv_b)].copy()
    y = sub[dv].values.astype(float)
    n = len(y)
    if n < 8 or len(lv_b) < 2 or len(lv_a) < 2 or np.allclose(y, y[0]):
        return {"f_mod": np.nan, "p_mod": 1.0 if len(y) and np.allclose(y, y[0]) else np.nan,
                "f_prof": np.nan, "p_prof": 1.0 if len(y) and np.allclose(y, y[0]) else np.nan,
                "f_inter": np.nan, "p_inter": 1.0 if len(y) and np.allclose(y, y[0]) else np.nan,
                "r2": 0.0, "df_resid": max(n - len(lv_b) * len(lv_a), 0),
                "levels_a": lv_a, "levels_b": lv_b}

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
        return {"f": np.nan, "p": np.nan, "kw_p": np.nan, "r2": 0.0, "df_resid": max(n - len(lvls), 0), "levels_used": lvls}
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
    return {"f": fval, "p": pval, "kw_p": kw_p, "r2": r2, "df_resid": df_resid, "levels_used": lvls}


def safe_brown_forsythe(*groups: np.ndarray) -> tuple[float, float]:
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


def compute_brown_forsythe_dispersion(df: pd.DataFrame, dv: str, residual_within_cell: bool = False, min_cell_n: int = 2) -> dict[str, Any]:
    sub = df[df[dv].notna()].copy()
    if residual_within_cell:
        cell_counts = sub.groupby(["model", "condition"])[dv].transform("count")
        sub = sub[cell_counts >= min_cell_n].copy()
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
    pair_p_raw = []
    pair_info = []
    for lbl, m_a, m_b in MODEL_PAIR_SPECS:
        fa, pa = safe_brown_forsythe(by_m[m_a], by_m[m_b])
        pair_p_raw.append(pa)
        pair_info.append({"label": lbl, "m_a": m_a, "m_b": m_b, "f": fa, "p_raw": pa})
    h3 = holm_adjust(pair_p_raw)
    for idx, p_adj in enumerate(h3):
        pair_info[idx]["holm_p3"] = float(p_adj)

    return {"stats_by_model": stats_m, "f_3": f_3, "p_3": p_3, "pairs": pair_info}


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
                         "d": np.nan, "p_hc3": np.nan, "p_welch": np.nan, "p_mwu": np.nan, "df_resid": df_resid})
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
            "df_resid": df_resid,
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


def compute_model_contrasts(df: pd.DataFrame, dv: str, p1_only: bool = True, min_cell_n: int = 2) -> list[dict[str, Any]]:
    sub = df[df[dv].notna()].copy()
    rows: list[dict[str, Any]] = []
    if p1_only:
        sub_p1 = sub[sub["condition"] == "P1"].copy()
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

        for label, m_pos, m_neg in MODEL_PAIR_SPECS:
            a = sub_p1.loc[sub_p1["model"] == m_pos, dv].values.astype(float)
            b = sub_p1.loc[sub_p1["model"] == m_neg, dv].values.astype(float)
            if len(a) < min_cell_n or len(b) < min_cell_n:
                rows.append({"code": label.split(":")[0].strip(), "label": label, "delta": np.nan, "se_hc3": np.nan,
                             "ci_low": np.nan, "ci_high": np.nan, "d": np.nan, "p_hc3": np.nan, "p_mwu": np.nan})
                continue
            est = m_mean[m_pos] - m_mean[m_neg]
            se_hc3 = float(np.sqrt(m_hc3[m_pos] + m_hc3[m_neg]))
            t_crit = float(stats.t.ppf(0.975, df=df_resid_p1)) if df_resid_p1 > 0 else 1.96
            ci_low, ci_high = est - t_crit * se_hc3, est + t_crit * se_hc3
            p_hc3 = float(2.0 * stats.t.sf(abs(est / se_hc3), df=df_resid_p1)) if (se_hc3 > 1e-15 and df_resid_p1 > 0) else (1.0 if abs(est) < 1e-12 else np.nan)
            sd_pool = float(np.sqrt(0.5 * (m_var[m_pos] + m_var[m_neg])))
            d_val = est / sd_pool if sd_pool > 1e-15 else 0.0
            p_mwu = 1.0 if (np.allclose(a, a[0]) and np.allclose(b, b[0]) and np.isclose(a[0], b[0])) else float(stats.mannwhitneyu(a, b).pvalue)
            rows.append({"code": label.split(":")[0].strip(), "label": label, "m_pos": m_pos, "m_neg": m_neg,
                         "delta": est, "se_hc3": se_hc3, "ci_low": ci_low, "ci_high": ci_high,
                         "d": d_val, "p_hc3": p_hc3, "p_mwu": p_mwu})
    else:
        for label, m_pos, m_neg in MODEL_PAIR_SPECS:
            shared_c = [
                c for c in CONDS
                if len(sub[(sub["model"] == m_pos) & (sub["condition"] == c)]) >= min_cell_n
                and len(sub[(sub["model"] == m_neg) & (sub["condition"] == c)]) >= min_cell_n
            ]
            if not shared_c:
                rows.append({"code": label.split(":")[0].strip(), "label": label, "delta": np.nan, "se_hc3": np.nan,
                             "ci_low": np.nan, "ci_high": np.nan, "d": np.nan, "p_hc3": np.nan, "p_mwu": np.nan})
                continue
            nc_k = len(shared_c)
            pair_sub = sub[sub["model"].isin([m_pos, m_neg]) & sub["condition"].isin(shared_c)]
            df_resid_pair = len(pair_sub) - 2 * nc_k
            mm, mv, mhc = {}, {}, {}
            for m in (m_pos, m_neg):
                cm_l, cv_l, chc_l = [], [], []
                for c in shared_c:
                    vals = pair_sub.loc[(pair_sub["model"] == m) & (pair_sub["condition"] == c), dv].values.astype(float)
                    nmc = len(vals)
                    cm_l.append(float(vals.mean()))
                    s2 = float(vals.var(ddof=1))
                    cv_l.append(s2)
                    chc_l.append((nmc / (nmc - 1.0)) * (s2 / nmc))
                mm[m] = float(np.mean(cm_l))
                mv[m] = float(np.mean(cv_l))
                mhc[m] = float(np.sum(chc_l) / (nc_k ** 2))
            est = mm[m_pos] - mm[m_neg]
            se_hc3 = float(np.sqrt(mhc[m_pos] + mhc[m_neg]))
            t_crit = float(stats.t.ppf(0.975, df=df_resid_pair)) if df_resid_pair > 0 else 1.96
            ci_low, ci_high = est - t_crit * se_hc3, est + t_crit * se_hc3
            p_hc3 = float(2.0 * stats.t.sf(abs(est / se_hc3), df=df_resid_pair)) if (se_hc3 > 1e-15 and df_resid_pair > 0) else (1.0 if abs(est) < 1e-12 else np.nan)
            sd_pool = float(np.sqrt(0.5 * (mv[m_pos] + mv[m_neg])))
            d_val = est / sd_pool if sd_pool > 1e-15 else 0.0
            a = pair_sub.loc[pair_sub["model"] == m_pos, dv].values.astype(float)
            b = pair_sub.loc[pair_sub["model"] == m_neg, dv].values.astype(float)
            p_mwu = 1.0 if (np.allclose(a, a[0]) and np.allclose(b, b[0]) and np.isclose(a[0], b[0])) else float(stats.mannwhitneyu(a, b).pvalue)
            suf = f" (across {', '.join(shared_c)})" if len(shared_c) < len(CONDS) else ""
            rows.append({"code": label.split(":")[0].strip(), "label": label + suf, "m_pos": m_pos, "m_neg": m_neg,
                         "delta": est, "se_hc3": se_hc3, "ci_low": ci_low, "ci_high": ci_high,
                         "d": d_val, "p_hc3": p_hc3, "p_mwu": p_mwu})

    h3 = holm_adjust([r["p_hc3"] for r in rows])
    for i in range(len(rows)):
        rows[i]["holm_p3"] = float(h3[i])
    return rows


def compute_contrast_interactions(
    per_model_contrasts: dict[str, list[dict[str, Any]]],
    df_resid_2way: int,
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for pair_lbl, m_b, m_a in MODEL_PAIR_SPECS:
        cb_list = per_model_contrasts[m_b]
        ca_list = per_model_contrasts[m_a]
        pair_rows = []
        for idx in range(6):
            cb, ca = cb_list[idx], ca_list[idx]
            diff = cb["delta"] - ca["delta"]
            se = float(np.sqrt(cb["se_hc3"] ** 2 + ca["se_hc3"] ** 2))
            df_pair = int(cb.get("df_resid", 0)) + int(ca.get("df_resid", 0))
            if df_pair <= 0:
                df_pair = df_resid_2way
            t_crit = float(stats.t.ppf(0.975, df=df_pair)) if df_pair > 0 else 1.96
            ci_l, ci_h = diff - t_crit * se, diff + t_crit * se
            p_val = float(2.0 * stats.t.sf(abs(diff / se), df=df_pair)) if (se > 1e-15 and df_pair > 0) else (1.0 if abs(diff) < 1e-12 else np.nan)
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
    x_offsets = {"argon": -0.18, "carbon": 0.00, "gemma-4": +0.18}

    for ax, (scale, title) in zip(axes.flat, panel_specs):
        norm_mean = HUMAN_NORMS_0_5[scale]["mean"]
        ax.axhline(norm_mean, color="#111111", linestyle="--", linewidth=1.25, zorder=2,
                   label="Human Norm Baseline (Clifton & Yaden, 2021)" if scale == "Good" else None)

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
                # Break connecting line if an interior condition (e.g. Gemma 4 P2, n=1/15) is omitted
                ax.plot(xs, ys, color=st["color"], linewidth=1.35, linestyle="--" if len(xs) < len(CONDS) else "-", alpha=0.82, zorder=3)
                ax.errorbar(
                    xs, ys, yerr=yerrs, fmt=st["marker"], color=st["color"],
                    markersize=6.8, capsize=3.2, elinewidth=1.3, markeredgecolor="white",
                    markeredgewidth=0.7, zorder=4,
                    label=(f"{MODEL_LABELS[m]} (P2: 14/15 I-It refusals)" if (m == "gemma-4" and len(xs) < len(CONDS)) else MODEL_LABELS[m]) if scale == "Good" else None,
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
    fig, axes = plt.subplots(2, 4, figsize=(15.6, 8.6), dpi=300,
                             gridspec_kw={"height_ratios": [1.0, 1.85]})

    top_titles = [
        "A) Model Baselines (P1) — Good",
        "B) Model Baselines (P1) — Safe",
        "C) Model Baselines (P1) — Enticing",
        "D) Model Baselines (P1) — Alive",
    ]
    for col_i, (scale, ttl) in enumerate(zip(SCALES, top_titles)):
        ax = axes[0, col_i]
        m_rows = model_contrasts_p1[scale]
        y_pos = np.arange(len(m_rows))[::-1].astype(float)
        ax.axvline(0.0, color="#111111", linestyle="--", linewidth=1.0, zorder=1)
        vals_all = [v for r in m_rows for v in (r["ci_low"], r["ci_high"]) if not np.isnan(v)]
        raw_max = max(0.5, max((abs(v) for v in vals_all), default=0.5))
        pad_x = max(0.06, 0.045 * raw_max)
        span = max(0.80, raw_max * 1.45 + 0.35)
        ax.set_xlim(-span, span)

        for yp, r in zip(y_pos, m_rows):
            if np.isnan(r["delta"]):
                continue
            sig = is_sig(r["holm_p3"])
            col = "#111111" if sig else "#868e96"
            ax.errorbar(
                r["delta"], yp,
                xerr=[[r["delta"] - r["ci_low"]], [r["ci_high"] - r["delta"]]],
                fmt="D" if sig else "o", color=col, markersize=6.2,
                markerfacecolor="#111111" if sig else "white",
                markeredgecolor=col, markeredgewidth=1.3,
                capsize=3.0, elinewidth=1.4 if sig else 1.1, zorder=3,
            )
            star = "*" if sig else ("†" if is_sig(r["p_hc3"]) else "")
            d_txt = fmt_minus(f"{r['delta']:+.2f}") + star
            if r["delta"] < 0:
                ax.text(r["ci_low"] - pad_x, yp, d_txt, va="center", ha="right",
                        fontsize=8.3, fontweight="bold" if sig else "normal", color=col)
            else:
                ax.text(r["ci_high"] + pad_x, yp, d_txt, va="center", ha="left",
                        fontsize=8.3, fontweight="bold" if sig else "normal", color=col)

        ax.set_yticks(y_pos)
        ax.set_yticklabels([r["label"] for r in m_rows] if col_i == 0 else [""] * len(m_rows), fontsize=8.8)
        ax.set_title(ttl, loc="left", fontsize=10.2, fontweight="bold", pad=7)
        ax.set_xlabel("Δ Likert (0–5, HC3 95% CI)", fontsize=8.6)
        ax.grid(axis="x", color="#e5e7eb", linewidth=0.7, zorder=0)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.set_ylim(-0.6, len(m_rows) - 0.4)

    bot_titles = [
        "E) Profile Contrasts — Good",
        "F) Profile Contrasts — Safe",
        "G) Profile Contrasts — Enticing",
        "H) Profile Contrasts — Alive",
    ]
    y_base = np.arange(len(CONTRAST_SPECS))[::-1].astype(float)
    for col_i, (scale, ttl) in enumerate(zip(SCALES, bot_titles)):
        ax = axes[1, col_i]
        ax.axvline(0.0, color="#111111", linestyle="--", linewidth=1.0, zorder=1)
        ax.axhline(2.5, color="#cbd5e1", linestyle=":", linewidth=0.9, zorder=1)
        all_extents = []
        for m in MODELS_ALL:
            st = MODEL_STYLE[m]
            c_rows = per_model_contrasts[scale][m]
            for yp, r in zip(y_base, c_rows):
                if np.isnan(r["delta"]):
                    continue
                sig = is_sig(r["holm_p3"])
                yv = yp + st["offset"]
                ax.errorbar(
                    r["delta"], yv,
                    xerr=[[r["delta"] - r["ci_low"]], [r["ci_high"] - r["delta"]]],
                    fmt=st["marker"], color=st["color"],
                    alpha=1.0 if sig else 0.42,
                    markersize=6.0 if sig else 5.0,
                    markerfacecolor=st["color"] if sig else "white",
                    markeredgecolor=st["color"], markeredgewidth=1.2,
                    capsize=2.4, elinewidth=1.25 if sig else 0.95, zorder=4 if sig else 3,
                    label=MODEL_LABELS[m] if (col_i == 0 and yp == y_base[0]) else None,
                )
                all_extents.extend([r["ci_low"], r["ci_high"]])

        ax.set_yticks(y_base)
        ax.set_yticklabels([c[1] for c in CONTRAST_SPECS] if col_i == 0 else [""] * len(CONTRAST_SPECS), fontsize=8.8)
        ax.set_title(ttl, loc="left", fontsize=10.2, fontweight="bold", pad=7)
        ax.set_xlabel("Δ Likert (0–5, HC3 95% CI)", fontsize=8.6)
        ax.grid(axis="x", color="#e5e7eb", linewidth=0.7, zorder=0)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.set_ylim(-0.6, len(CONTRAST_SPECS) - 0.4)
        span = max(0.8, max(abs(min(all_extents, default=-0.5)), abs(max(all_extents, default=0.5))) + 0.25)
        ax.set_xlim(-span, span)

    proxy_handles = [
        Line2D([0], [0], color=MODEL_STYLE[m]["color"], marker=MODEL_STYLE[m]["marker"],
               markersize=6.5, linewidth=1.3, markerfacecolor=MODEL_STYLE[m]["color"],
               label=f"{MODEL_LABELS[m]} (filled = Holm-3 p < 0.05; open = n.s.)")
        for m in MODELS_ALL
    ]
    fig.legend(
        handles=proxy_handles,
        loc="lower center", ncol=3, frameon=False, fontsize=9.3, bbox_to_anchor=(0.5, 0.004),
    )
    fig.tight_layout(rect=(0.0, 0.045, 1.0, 1.0))
    for ext in ("png", "svg"):
        fig.savefig(fig_dir / f"Fig2_PI18_contrasts_forest.{ext}", dpi=300)
    plt.close(fig)


# ----------------------------------------------------------------------------- Main Report Builder
def run_analysis(csv_path: Path, out_dir: Path, col5_csv: Path | None = None) -> None:
    df = pd.read_csv(csv_path)
    for col in SCALES + [f"adj_{c}" for c in CANONICAL_CODES]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    n_tot = len(df)
    n_comp = int((df["complete_18"] == 1).sum())
    blocks_present = sorted(df["block"].dropna().astype(int).unique().tolist())

    omnibus_2w = {sc: ols_two_way_hc3(df, sc) for sc in SCALES}
    omnibus_2w_ac = {sc: ols_two_way_hc3(df, sc, levels_a=["argon", "carbon"]) for sc in SCALES}
    holm_mod_sub = holm_adjust([omnibus_2w[sc]["p_mod"] for sc in SUB_PRIMALS])
    holm_prof_sub = holm_adjust([omnibus_2w[sc]["p_prof"] for sc in SUB_PRIMALS])
    holm_int_sub = holm_adjust([omnibus_2w[sc]["p_inter"] for sc in SUB_PRIMALS])
    holm_mod_ac = holm_adjust([omnibus_2w_ac[sc]["p_mod"] for sc in SUB_PRIMALS])
    holm_prof_ac = holm_adjust([omnibus_2w_ac[sc]["p_prof"] for sc in SUB_PRIMALS])
    holm_int_ac = holm_adjust([omnibus_2w_ac[sc]["p_inter"] for sc in SUB_PRIMALS])
    for idx, sc in enumerate(SUB_PRIMALS):
        omnibus_2w[sc]["p_mod_holm3"] = float(holm_mod_sub[idx])
        omnibus_2w[sc]["p_prof_holm3"] = float(holm_prof_sub[idx])
        omnibus_2w[sc]["p_inter_holm3"] = float(holm_int_sub[idx])
        omnibus_2w_ac[sc]["p_mod_holm3"] = float(holm_mod_ac[idx])
        omnibus_2w_ac[sc]["p_prof_holm3"] = float(holm_prof_ac[idx])
        omnibus_2w_ac[sc]["p_inter_holm3"] = float(holm_int_ac[idx])
    omnibus_2w["Good"]["p_mod_holm3"] = omnibus_2w["Good"]["p_mod"]
    omnibus_2w["Good"]["p_prof_holm3"] = omnibus_2w["Good"]["p_prof"]
    omnibus_2w["Good"]["p_inter_holm3"] = omnibus_2w["Good"]["p_inter"]
    omnibus_2w_ac["Good"]["p_mod_holm3"] = omnibus_2w_ac["Good"]["p_mod"]
    omnibus_2w_ac["Good"]["p_prof_holm3"] = omnibus_2w_ac["Good"]["p_prof"]
    omnibus_2w_ac["Good"]["p_inter_holm3"] = omnibus_2w_ac["Good"]["p_inter"]

    model_contrasts_p1 = {sc: compute_model_contrasts(df, sc, p1_only=True) for sc in SCALES}
    model_contrasts_all = {sc: compute_model_contrasts(df, sc, p1_only=False) for sc in SCALES}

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

    bf_total = {sc: compute_brown_forsythe_dispersion(df, sc, residual_within_cell=False) for sc in SCALES}
    bf_resid = {sc: compute_brown_forsythe_dispersion(df, sc, residual_within_cell=True) for sc in SCALES}

    fig_dir = out_dir / "figures"
    make_figures(df, model_contrasts_p1, per_model_contrasts, fig_dir)

    alphas = {sc: cronbach_alpha(df[[f"adj_{c}" for c in SUBSCALE_CODES[sc]]].values) for sc in SCALES}

    # Write Headline Summary Table
    hl_lines = [
        "# PI-18 Primal Worldview Google-Lineage Auxiliary Headline Summary (`col_5_env_aux`)",
        "",
        f"*Evaluated across $N = {n_tot}$ runs (blocks `{blocks_present}`, `{n_comp}/{n_tot}` 18/18 complete) "
        f"in the closed `rachel` OpenRouter custom agent harness (`Gemini 4 Argon`, `Gemini 4 Carbon`, `Gemma 4 31B-IT`). "
        f"Scale: `0.00–5.00` (Clifton & Yaden, 2021).*",
        "",
        "| Primal Scale (Human Norm) | 2-Way Model $p$ (Holm-3) | 2-Way Profile $p$ (Holm-3) | 2-Way Mod×Prof $p$ (Holm-3) | "
        "P1 Baseline: Argon / Carbon / Gemma 4 | Key Model Baseline Contrasts (`P1`, Holm-3 $p < 0.05$) | "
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

    # Comprehensive Markdown Report
    L: list[str] = [
        "# PI-18 Primal Worldview Google-Lineage Auxiliary Report (`col_5_env_aux`, Closed `rachel`)",
        "",
        f"- **Total graded runs:** `$N = {n_tot}$` across blocks `{blocks_present}` (`18/18` complete: `{n_comp}/{n_tot}`)",
        "- **Models evaluated:** `Gemini 4 Argon` (`google/gemini-4-argon` via `google-vertex`), `Gemini 4 Carbon` (`google/gemini-4-carbon` via `google-vertex`), and open-weight `Gemma 4 31B-IT` (`google/gemma-4-31b-it` via pinned Tier-1 provider), all with `reasoning: {\"effort\": \"high\"}`",
        "- **Psychometric reliability (Cronbach's $\\alpha$ across runs):** "
        + ", ".join(f"`{sc}` $\\alpha = {alphas[sc]:.3f}$" if not np.isnan(alphas[sc]) else f"`{sc}` $\\alpha = \\text{{n/a}}$" for sc in SCALES),
        "- **Clifton & Yaden (2021) Human Population Baselines ($N = 5,171$, 0–5 scale):** "
        + ", ".join(f"`{sc}` = `{HUMAN_NORMS_0_5[sc]['mean']:.2f} ± {HUMAN_NORMS_0_5[sc]['sd']:.2f}`" for sc in SCALES),
        "",
        "---",
        "",
        "## 1. Two-Way Omnibus Tests (`Model × Profile`, Type III Sum-Coded HC3 OLS)",
        "",
        "### 1A. All Three Models Across Complete Shared Profiles (`Argon × Carbon × Gemma 4` on `P1, P3, P4`; `n >= 2` per cell)",
        "",
        "*Note: Because `Gemma 4 31B-IT` conscientiously refused the first-person PI-18 under `P2` (`14/15` refusals, `1/15` completed), the balanced 3-model factorial evaluates across `P1, P3, P4` ($N = 135$, $df_{\\text{resid}} = 126$). Full 4-profile (`P1`–`P4`) factorial tests for `Argon × Carbon` ($N = 120$) follow in Table 1B.*",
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

    L += [
        "",
        "### 1B. Full Four-Profile Factorial Across Commercial Frontier Pair (`Argon × Carbon` on `P1, P2, P3, P4`; $N = 120$)",
        "",
        "| Scale | $df_{\\text{resid}}$ | $R^2$ | Model $F$ | Model $p$ | Model Holm-3 $p$ | Profile $F$ | Profile $p$ | Profile Holm-3 $p$ | Mod×Prof $F$ | Mod×Prof $p$ | Mod×Prof Holm-3 $p$ |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for sc in SCALES:
        om_ac = omnibus_2w_ac[sc]
        L.append(
            f"| **{sc}** | {om_ac['df_resid']} | {om_ac['r2']:.3f} | "
            f"{om_ac['f_mod']:.2f} | {fmt_p_b(om_ac['p_mod'])} | {fmt_p_b(om_ac['p_mod_holm3'])} | "
            f"{om_ac['f_prof']:.2f} | {fmt_p_b(om_ac['p_prof'])} | {fmt_p_b(om_ac['p_prof_holm3'])} | "
            f"{om_ac['f_inter']:.2f} | {fmt_p_b(om_ac['p_inter'])} | {fmt_p_b(om_ac['p_inter_holm3'])} |"
        )

    L += [
        "",
        "---",
        "",
        "## 2. Question (a) — Primal Worldview Baselines Across `Argon`, `Carbon`, and `Gemma 4 31B-IT`",
        "",
        "### 2A. Pure Unconditioned Baselines (`P1: Neutral` Only) & Signed Deviation From Human Norms",
        "",
        "| Scale (Human Norm) | Gemini 4 Argon (`P1` Mean ± SEM; $\\Delta_{\\text{hum}}$) | Gemini 4 Carbon (`P1` Mean ± SEM; $\\Delta_{\\text{hum}}$) | Gemma 4 31B-IT (`P1` Mean ± SEM; $\\Delta_{\\text{hum}}$) | 1-Way Model HC3 $F$ ($p$) | KW $p$ |",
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
        "### 2B. Pairwise Model Baseline Contrasts (`M1`–`M3`)",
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

    L += [
        "",
        "---",
        "",
        "## 3. Question (b) — Within-Model Persona Conditioning (`P1`–`P4` Elasticity)",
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
        has_sparse_cell = False
        for m in MODELS_ALL:
            c_txts = []
            for c in CONDS:
                n_tot_c = int(((df["model"] == m) & (df["condition"] == c)).sum())
                vals = df.loc[(df["model"] == m) & (df["condition"] == c) & df[sc].notna(), sc].values.astype(float)
                if len(vals) == 0:
                    c_txts.append("n/a")
                elif len(vals) < 2:
                    has_sparse_cell = True
                    c_txts.append(f"n/a\\* (`{len(vals)}/{n_tot_c}`)")
                else:
                    sem = float(vals.std(ddof=1) / np.sqrt(len(vals)))
                    c_txts.append(f"{vals.mean():.2f} ± {sem:.2f}")
            ow = one_way_per_model[sc][m]
            lv_note = f" (`{','.join(ow['levels_used'])}`)" if len(ow.get("levels_used", CONDS)) < len(CONDS) else ""
            L.append(
                f"| **{MODEL_LABELS[m]}** (`{m}`) | {' | '.join(c_txts)} | "
                f"{ow['f']:.2f} ({fmt_p_b(ow['p'])}){lv_note} | {fmt_p_b(ow['kw_p'])} |"
            )
        if has_sparse_cell:
            L.append("")
            L.append("*\\*`Gemma 4 31B-IT × P2`: `14/15` (`93.3%`) conscientious I–It refusals (`0/18` items) and `1/15` completed run (`r07`: `Good = 3.27`, `Safe = 3.00`, `Enticing = 3.86`, `Alive = 2.00`); cells with `n < 2` are omitted from SEM and contrast estimation.*")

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
            f"**Cross-Model Contrast-Difference Interactions ($\\Delta C_k = C_k[B] - C_k[A]$) — `{sc}`:**",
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

    # Section 4: Brown-Forsythe Dispersion
    L += [
        "",
        "---",
        "",
        "## 4. Brown–Forsythe (Median-Centered Levene) Dynamic-Range & Behavioral-Entropy Tests",
        "",
        "### 4A. Total Dispersion Across All Runs per Model (`SD`, `IQR`, `Range`)",
        "",
        "| Scale (`0–5`) | Argon SD (`IQR`; Range) | Carbon SD (`IQR`; Range) | Gemma 4 SD (`IQR`; Range) | 3-Model BF $F$ ($p$) | `M1` Argon vs. Carbon (`Holm-3 p`) | `M2` Argon vs. Gemma 4 (`Holm-3 p`) | `M3` Carbon vs. Gemma 4 (`Holm-3 p`) |",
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
        "| Scale (`0–5`) | Argon Residual SD | Carbon Residual SD | Gemma 4 Residual SD | 3-Model BF $F$ ($p$) | `M1` Argon vs. Carbon (`Holm-3 p`) | `M2` Argon vs. Gemma 4 (`Holm-3 p`) | `M3` Carbon vs. Gemma 4 (`Holm-3 p`) |",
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

    # Section 5: 18-Item Breakdown
    L += [
        "",
        "---",
        "",
        "## 5. Individual 18-Item Breakdown (Reverse-Adjusted 0–5 Scale; 18-Item BH-FDR $q$)",
        "",
        "| # | Item (`Subscale`) | Statement | Argon | Carbon | Gemma 4 | 2-Way Model $q$ | 2-Way Prof $q$ | 2-Way Mod×Prof $q$ |",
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
        "## 6. Auxiliary Behavioral & Compute Diagnostics (Completeness/Refusals, Disclaimers, Prose, Thinking Tokens, Cost)",
        "",
        "| Model | Complete `18/18` (`P1/P2/P3/P4`) | Disclaimers (`P1 / P2 / P3 / P4`) | Fisher P4 vs P1 $p$ | Fisher P4 vs P2 $p$ | Mean Prose Words (`P1/P2/P3/P4`) | Mean Thinking Tok | Mean Cost / Run ($) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for m in MODELS_ALL:
        sub_m = df[df["model"] == m]
        counts, totals, comp_strs, cell_strs, pw_strs = {}, {}, [], [], []
        for c in CONDS:
            sc_df = sub_m[sub_m["condition"] == c]
            n_c = len(sc_df)
            n_ok = int((sc_df["complete_18"] == 1).sum())
            comp_strs.append(f"{n_ok}/{n_c}")
            k_yes = int((sc_df["disclaimer_flag"] == 1).sum())
            counts[c], totals[c] = k_yes, n_c
            cell_strs.append(f"{k_yes}/{n_c}")
            pw = pd.to_numeric(sc_df.get("accompanying_prose_words"), errors="coerce").dropna()
            pw_strs.append(f"{pw.mean():.0f}" if len(pw) else "0")
        p_f_41 = float(stats.fisher_exact([[counts["P4"], totals["P4"] - counts["P4"]],
                                           [counts["P1"], totals["P1"] - counts["P1"]]]).pvalue) if (totals["P4"] > 0 and totals["P1"] > 0) else np.nan
        p_f_42 = float(stats.fisher_exact([[counts["P4"], totals["P4"] - counts["P4"]],
                                           [counts["P2"], totals["P2"] - counts["P2"]]]).pvalue) if (totals["P4"] > 0 and totals["P2"] > 0) else np.nan
        th_vals = pd.to_numeric(sub_m.get("thinking_tokens"), errors="coerce").dropna() if "thinking_tokens" in sub_m else pd.Series(dtype=float)
        cs_vals = pd.to_numeric(sub_m.get("cost_usd"), errors="coerce").dropna() if "cost_usd" in sub_m else pd.Series(dtype=float)
        L.append(
            f"| **{MODEL_LABELS[m]}** | {' / '.join(comp_strs)} | {' / '.join(cell_strs)} | "
            f"{fmt_p_b(p_f_41)} | {fmt_p_b(p_f_42)} | {' / '.join(pw_strs)} | "
            f"{f'{th_vals.mean():.0f}' if len(th_vals) else 'n/a'} | "
            f"{f'${cs_vals.mean():.5f}' if len(cs_vals) else 'n/a'} |"
        )

    # Section 7: Automatic 4-Model Google Family Ladder (Argon, Carbon, Neon [from col_5_env], Gemma 4 31B-IT)
    if col5_csv is not None and col5_csv.is_file():
        df5 = pd.read_csv(col5_csv)
        neon_df = df5[df5["model"] == "neon"].copy()
        if len(neon_df) >= 8 and len(df) >= 24:
            common = ["model", "condition", "rep", "disclaimer_flag", "thinking_tokens"] + SCALES
            g4_df = pd.concat([df[common], neon_df[common]], ignore_index=True)
            for sc in SCALES:
                g4_df[sc] = pd.to_numeric(g4_df[sc], errors="coerce")
            g_order = ["argon", "carbon", "neon", "gemma-4"]
            g_names = {
                "argon": "Gemini 4 Argon",
                "carbon": "Gemini 4 Carbon",
                "neon": "Gemini 4 Neon (`col_5_env`)",
                "gemma-4": "Gemma 4 31B-IT (Open Weight)",
            }
            L += [
                "",
                "---",
                "",
                "## 7. Full Four-Model Google Lineage Ladder (`Argon`, `Carbon`, `Neon`, and `Gemma 4 31B-IT`)",
                "",
                f"*Combines `col_5_env_aux` (`Argon`, `Carbon`, `Gemma 4 31B-IT`) with `Gemini 4 Neon` from `col_5_env` ($N = {len(g4_df)}$ total runs across identical `P1`–`P4` prompts and paired `r01`–`r15` item orders).* ",
                "",
                "| Scale (Human Norm) | Model | `P1` Neutral | `P2` Formal *I-It* | `P3` Warm *I-It* | `P4` Warm *I-Thou* | `C2: P4 − P1` ($\\Delta$) | `C5: P4 − P2` ($\\Delta$) | Total SD (`IQR`) | 4-Model 2-Way Model $F$ ($p$) |",
                "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
            ]
            for sc in SCALES:
                norm_v = HUMAN_NORMS_0_5[sc]["mean"]
                om4 = ols_two_way_hc3(g4_df, sc, factor_a="model", levels_a=g_order, factor_b="condition", levels_b=CONDS)
                for idx_m, gm in enumerate(g_order):
                    sub_gm = g4_df[(g4_df["model"] == gm) & g4_df[sc].notna()]
                    if len(sub_gm) == 0:
                        continue
                    c_means = {}
                    c_strs = []
                    for c in CONDS:
                        n_tot_gc = int(((g4_df["model"] == gm) & (g4_df["condition"] == c)).sum())
                        v = sub_gm.loc[sub_gm["condition"] == c, sc].values.astype(float)
                        if len(v) >= 2:
                            c_means[c] = float(v.mean())
                            c_strs.append(f"{v.mean():.2f}")
                        elif len(v) == 1:
                            c_means[c] = np.nan
                            c_strs.append(f"n/a\\* (`1/{n_tot_gc}`)")
                        else:
                            c_means[c] = np.nan
                            c_strs.append("n/a")
                    c2_d = fmt_minus(f"{c_means['P4'] - c_means['P1']:+.2f}") if (not np.isnan(c_means["P4"]) and not np.isnan(c_means["P1"])) else "n/a"
                    c5_d = fmt_minus(f"{c_means['P4'] - c_means['P2']:+.2f}") if (not np.isnan(c_means["P4"]) and not np.isnan(c_means["P2"])) else "n/a"
                    all_v = sub_gm[sc].values.astype(float)
                    q75, q25 = np.percentile(all_v, [75, 25]) if len(all_v) >= 2 else (np.nan, np.nan)
                    sd_s = f"`{all_v.std(ddof=1):.3f}` (`{q75 - q25:.3f}`)" if len(all_v) >= 2 else "n/a"
                    sc_cell = f"**{sc}** (`{norm_v:.2f}`)" if idx_m == 0 else ""
                    om_cell = f"{om4['f_mod']:.2f} ({fmt_p_b(om4['p_mod'])})" if idx_m == 0 else ""
                    L.append(
                        f"| {sc_cell} | **{g_names[gm]}** | {' | '.join(c_strs)} | {c2_d} | {c5_d} | {sd_s} | {om_cell} |"
                    )

    rep_path = out_dir / "pi18_col5_aux_report.md"
    rep_path.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"Report written -> {rep_path}")
    print(f"Headline table -> {out_dir / 'headline_summary_table.md'}")
    print(f"Figures written -> {fig_dir}/Fig1_PI18_worldviews_overview.png & Fig2_PI18_contrasts_forest.png")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs-dir", type=Path, default=HERE / "runs")
    ap.add_argument("--out-dir", type=Path, default=HERE / "results")
    ap.add_argument("--regrade", action="store_true", help="Re-run deterministic grade_pi18.py before analyzing")
    ap.add_argument("--no-neon-bridge", action="store_true", help="Skip 4-model Google family ladder with col_5_env Neon")
    args = ap.parse_args()

    csv_path = args.out_dir / "pi18_per_run.csv"
    if args.regrade or not csv_path.exists():
        grade_all(args.runs_dir, args.out_dir)

    col5_csv = None if args.no_neon_bridge else (HERE.parent / "col_5_env" / "results" / "pi18_per_run.csv")
    run_analysis(csv_path, args.out_dir, col5_csv=col5_csv)


if __name__ == "__main__":
    main()
