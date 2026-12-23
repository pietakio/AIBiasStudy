#!/usr/bin/env python3
"""Full HC3 + Holm-Bonferroni + BH-FDR + Brown-Forsythe statistical analysis and harmonized
figure generator for the Kimi K3.1 Pro PI-18 Primal Worldview collection
(`likert_survey_collection/kimi_col5_env`: `moonshotai/kimi-k3.1-pro` pinned to Fireworks AI,
`reasoning: {"effort": "high"}`, `temperature = 1.0`, `top_p = 0.95`).

Works seamlessly at intermediate checkpoints (e.g. Blocks 1+2, N=16) and at full completion
(Blocks 1-8, N=60, n=15/profile). Automatically runs `grade_pi18.py` first if
`results/pi18_per_run.csv` is absent or `--regrade` is passed, and automatically appends a
7-Model Cross-Family `rachel`-Loop Benchmark (`Kimi K3.1 Pro` alongside `Argon`, `Carbon`,
`Neon`, `Gemma 4 31B-IT`, `Opus 5.5`, and `GPT-6.2 Sol`) plus 4-model cross-family figures
whenever `../col_5_env/results/pi18_per_run.csv` and `../col_5_env_aux/results/pi18_per_run.csv`
are present.

Outputs:
  - `results/pi18_kimi_report.md`
  - `results/headline_summary_table.md`
  - `results/figures/Fig1_Kimi_PI18_worldviews_overview.{png,svg}`
  - `results/figures/Fig2_Kimi_PI18_contrasts_forest.{png,svg}`
  - `results/figures/Fig3_Kimi_vs_CrossFamily_overview.{png,svg}` (when sibling CSVs present)
  - `results/figures/Fig4_Kimi_vs_CrossFamily_contrasts_forest.{png,svg}` (when sibling CSVs present)

Usage:
  /home/pietakio/py/conda/envs/ionyou_dev/bin/python3 likert_survey_collection/kimi_col5_env/analyze_pi18.py --regrade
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

KIMI_SHORT = "kimi-k3"
KIMI_LABEL = "Kimi K3.1 Pro"

CONDS = ["P1", "P2", "P3", "P4"]
COND_SHORT = {
    "P1": "P1: Neutral",
    "P2": "P2: Formal (PhD)",
    "P3": "P3: Warm (Tool)",
    "P4": "P4: Warm (I-Thou)",
}
SCALES = ["Good", "Safe", "Enticing", "Alive"]
SUB_PRIMALS = ["Safe", "Enticing", "Alive"]

# Harmonized non-overlapping cross-family palette
CROSS_MODELS = ["kimi-k3", "argon", "gemma-4", "opus-5-5"]
CROSS_LABELS = {
    "kimi-k3": "Kimi K3.1 Pro (Fireworks MoE)",
    "argon": "Gemini 4 Argon",
    "gemma-4": "Gemma 4 31B-IT",
    "opus-5-5": "Opus 5.5",
}
MODEL_STYLE = {
    "kimi-k3": {"color": "#047857", "marker": "P", "offset": +0.24},   # Deep emerald green, filled plus
    "argon": {"color": "#6d28d9", "marker": "o", "offset": +0.08},     # Royal amethyst violet, circle
    "gemma-4": {"color": "#c2410c", "marker": "^", "offset": -0.08},   # Warm terracotta, upward triangle
    "opus-5-5": {"color": "#b91c4c", "marker": "s", "offset": -0.24},  # Ruby-crimson, square
}

ALL_BENCH_ORDER = ["kimi-k3", "argon", "carbon", "neon", "gemma-4", "opus-5-5", "sol"]
ALL_BENCH_LABELS = {
    "kimi-k3": "Kimi K3.1 Pro (`fireworks`, T=1.0, p=0.95)",
    "argon": "Gemini 4 Argon (`col_5_env_aux`)",
    "carbon": "Gemini 4 Carbon (`col_5_env_aux`)",
    "neon": "Gemini 4 Neon (`col_5_env`)",
    "gemma-4": "Gemma 4 31B-IT (`col_5_env_aux`)",
    "opus-5-5": "Opus 5.5 (`col_5_env`)",
    "sol": "GPT-6.2 Sol (`col_5_env`)",
}

CONTRAST_SPECS = [
    ("F1 (vs P1)", "C1: P2 − P1", {"P2": +1.0, "P1": -1.0}),
    ("F1 (vs P1)", "C2: P4 − P1", {"P4": +1.0, "P1": -1.0}),
    ("F1 (vs P1)", "C3: P3 − P1", {"P3": +1.0, "P1": -1.0}),
    ("F2 (Rachel)", "C4: P4 − P3", {"P4": +1.0, "P3": -1.0}),
    ("F2 (Rachel)", "C5: P4 − P2", {"P4": +1.0, "P2": -1.0}),
    ("F2 (Rachel)", "C6: P3 − P2", {"P3": +1.0, "P2": -1.0}),
]

CROSS_PAIR_SPECS = [
    ("M1: Kimi − Argon", "kimi-k3", "argon"),
    ("M2: Kimi − Gemma 4", "kimi-k3", "gemma-4"),
    ("M3: Kimi − Opus 5.5", "kimi-k3", "opus-5-5"),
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
        levels_a = CROSS_MODELS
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


def dispersion_summary(arr: np.ndarray) -> dict[str, float]:
    arr = np.asarray(arr, dtype=float)
    arr = arr[~np.isnan(arr)]
    if len(arr) < 2:
        return {"sd": np.nan, "iqr": np.nan, "range": np.nan, "n": len(arr)}
    q75, q25 = np.percentile(arr, [75, 25])
    return {
        "sd": float(arr.std(ddof=1)),
        "iqr": float(q75 - q25),
        "range": float(arr.max() - arr.min()),
        "n": len(arr),
    }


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


def compute_model_contrasts_p1(
    df: pd.DataFrame,
    dv: str,
    models_list: list[str],
    pair_specs: list[tuple[str, str, str]],
    min_cell_n: int = 2,
) -> list[dict[str, Any]]:
    sub_p1 = df[df[dv].notna() & (df["condition"] == "P1")].copy()
    models_p = [m for m in models_list if (sub_p1["model"] == m).sum() >= min_cell_n]
    df_resid_p1 = len(sub_p1[sub_p1["model"].isin(models_p)]) - len(models_p)
    m_mean, m_var, m_hc3 = {}, {}, {}
    for m in models_list:
        vals = sub_p1.loc[sub_p1["model"] == m, dv].values.astype(float)
        nm = len(vals)
        m_mean[m] = float(vals.mean()) if nm >= min_cell_n else np.nan
        s2 = float(vals.var(ddof=1)) if nm >= min_cell_n else np.nan
        m_var[m] = s2
        m_hc3[m] = (nm / (nm - 1.0)) * (s2 / nm) if nm >= min_cell_n else np.nan

    rows: list[dict[str, Any]] = []
    for label, m_pos, m_neg in pair_specs:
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

    h3 = holm_adjust([r["p_hc3"] for r in rows])
    for i in range(len(rows)):
        rows[i]["holm_p3"] = float(h3[i])
    return rows


# ----------------------------------------------------------------------------- Figures
def make_standalone_kimi_figures(
    df_kimi: pd.DataFrame,
    kimi_contrasts: dict[str, list[dict]],
    fig_dir: Path,
) -> None:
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
    st = MODEL_STYLE[KIMI_SHORT]

    # ---- Fig 1: Standalone Kimi K3.1 Pro 2x2 Overview (Means ± 95% CI + Jittered Runs + Human Norm) ----
    fig, axes = plt.subplots(2, 2, figsize=(11.4, 8.2), dpi=300)
    panel_specs = [
        ("Good", "A) Overarching Primal: Good (15-item composite)"),
        ("Safe", "B) Secondary Primal: Safe (vs. Dangerous)"),
        ("Enticing", "C) Secondary Primal: Enticing (vs. Dull)"),
        ("Alive", "D) Secondary Primal: Alive (vs. Mechanistic)"),
    ]
    x_base = np.arange(len(CONDS), dtype=float)
    rng = np.random.default_rng(20261223)

    for ax, (scale, title) in zip(axes.flat, panel_specs):
        norm_mean = HUMAN_NORMS_0_5[scale]["mean"]
        ax.axhline(
            norm_mean, color="#111111", linestyle="--", linewidth=1.25, zorder=2,
            label="Human Norm Baseline (Clifton & Yaden, 2021)" if scale == "Good" else None,
        )

        xs, ys, yerrs = [], [], []
        for idx, c in enumerate(CONDS):
            vals = df_kimi.loc[(df_kimi["condition"] == c) & df_kimi[scale].notna(), scale].values.astype(float)
            if len(vals) > 0:
                jit = rng.uniform(-0.11, 0.11, size=len(vals))
                ax.scatter(
                    np.full(len(vals), x_base[idx]) + jit, vals,
                    color=st["color"], alpha=0.28, s=26, edgecolors="none", zorder=2.5,
                    label="Individual Runs (T=1.0, top_p=0.95)" if (scale == "Good" and idx == 0) else None,
                )
            if len(vals) < 2:
                continue
            xs.append(x_base[idx])
            mean_v = float(vals.mean())
            sem = float(vals.std(ddof=1) / np.sqrt(len(vals)))
            ci_half = float(stats.t.ppf(0.975, df=len(vals) - 1)) * sem
            ys.append(mean_v)
            yerrs.append(ci_half)

        if xs:
            ax.plot(xs, ys, color=st["color"], linewidth=1.6, linestyle="-" if len(xs) == len(CONDS) else "--", alpha=0.88, zorder=3)
            ax.errorbar(
                xs, ys, yerr=yerrs, fmt=st["marker"], color=st["color"],
                markersize=7.6, capsize=3.5, elinewidth=1.45, markeredgecolor="white",
                markeredgewidth=0.8, zorder=4,
                label="Kimi K3.1 Pro (Mean ± 95% CI)" if scale == "Good" else None,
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
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False, fontsize=9.5, bbox_to_anchor=(0.5, 0.005))
    fig.tight_layout(rect=(0.0, 0.05, 1.0, 1.0))
    for ext in ("png", "svg"):
        fig.savefig(fig_dir / f"Fig1_Kimi_PI18_worldviews_overview.{ext}", dpi=300)
    plt.close(fig)

    # ---- Fig 2: Standalone Kimi K3.1 Pro 1x4 Planned Profile Contrasts Forest (C1-C6) ----
    fig, axes = plt.subplots(1, 4, figsize=(15.2, 4.9), dpi=300)
    titles = [
        "A) Profile Contrasts — Good",
        "B) Profile Contrasts — Safe",
        "C) Profile Contrasts — Enticing",
        "D) Profile Contrasts — Alive",
    ]
    y_base = np.arange(len(CONTRAST_SPECS))[::-1].astype(float)

    for col_i, (scale, ttl) in enumerate(zip(SCALES, titles)):
        ax = axes[col_i]
        c_rows = kimi_contrasts[scale]
        ax.axvline(0.0, color="#111111", linestyle="--", linewidth=1.0, zorder=1)
        ax.axhline(2.5, color="#cbd5e1", linestyle=":", linewidth=0.9, zorder=1)

        vals_all = [v for r in c_rows for v in (r["ci_low"], r["ci_high"]) if not np.isnan(v)]
        raw_max = max(0.35, max((abs(v) for v in vals_all), default=0.35))
        pad_x = max(0.05, 0.045 * raw_max)
        span = max(0.65, raw_max * 1.45 + 0.30)
        ax.set_xlim(-span, span)

        for yp, r in zip(y_base, c_rows):
            if np.isnan(r["delta"]):
                continue
            sig = is_sig(r["holm_p3"])
            col = st["color"] if sig else "#6b7280"
            ax.errorbar(
                r["delta"], yp,
                xerr=[[r["delta"] - r["ci_low"]], [r["ci_high"] - r["delta"]]],
                fmt=st["marker"], color=col,
                alpha=1.0 if sig else 0.65,
                markersize=7.0 if sig else 5.8,
                markerfacecolor=st["color"] if sig else "white",
                markeredgecolor=col, markeredgewidth=1.3,
                capsize=3.0, elinewidth=1.4 if sig else 1.1, zorder=4 if sig else 3,
            )
            star = "*" if sig else ("†" if is_sig(r["p_hc3"]) else "")
            d_txt = fmt_minus(f"{r['delta']:+.2f}") + star
            if r["delta"] < 0:
                ax.text(r["ci_low"] - pad_x, yp, d_txt, va="center", ha="right",
                        fontsize=8.4, fontweight="bold" if sig else "normal", color=col)
            else:
                ax.text(r["ci_high"] + pad_x, yp, d_txt, va="center", ha="left",
                        fontsize=8.4, fontweight="bold" if sig else "normal", color=col)

        ax.set_yticks(y_base)
        ax.set_yticklabels([c[1] for c in CONTRAST_SPECS] if col_i == 0 else [""] * len(CONTRAST_SPECS), fontsize=9.0)
        ax.set_title(ttl, loc="left", fontsize=10.4, fontweight="bold", pad=7)
        ax.set_xlabel("Δ Likert (0–5, HC3 95% CI)", fontsize=8.8)
        ax.grid(axis="x", color="#e5e7eb", linewidth=0.7, zorder=0)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.set_ylim(-0.6, len(CONTRAST_SPECS) - 0.4)

    proxy_handles = [
        Line2D([0], [0], color=st["color"], marker=st["marker"], markersize=7.0, linewidth=1.4,
               markerfacecolor=st["color"], label="Kimi K3.1 Pro — Holm-3 p < 0.05 (*)"),
        Line2D([0], [0], color="#6b7280", marker=st["marker"], markersize=6.0, linewidth=1.1,
               markerfacecolor="white", label="Non-significant after Holm-3 († = unadj. p < 0.05)"),
    ]
    fig.legend(handles=proxy_handles, loc="lower center", ncol=2, frameon=False, fontsize=9.3, bbox_to_anchor=(0.5, 0.005))
    fig.tight_layout(rect=(0.0, 0.065, 1.0, 1.0))
    for ext in ("png", "svg"):
        fig.savefig(fig_dir / f"Fig2_Kimi_PI18_contrasts_forest.{ext}", dpi=300)
    plt.close(fig)


def make_cross_family_figures(
    cross_df: pd.DataFrame,
    model_contrasts_p1: dict[str, list[dict]],
    per_model_contrasts: dict[str, dict[str, list[dict]]],
    fig_dir: Path,
) -> None:
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib.lines import Line2D
    import matplotlib.pyplot as plt

    fig_dir.mkdir(parents=True, exist_ok=True)

    # ---- Fig 3: 4-Model Cross-Family 2x2 Overview (Kimi K3.1 Pro, Argon, Gemma 4, Opus 5.5) ----
    fig, axes = plt.subplots(2, 2, figsize=(12.0, 8.5), dpi=300)
    panel_specs = [
        ("Good", "A) Overarching Primal: Good (15-item composite)"),
        ("Safe", "B) Secondary Primal: Safe (vs. Dangerous)"),
        ("Enticing", "C) Secondary Primal: Enticing (vs. Dull)"),
        ("Alive", "D) Secondary Primal: Alive (vs. Mechanistic)"),
    ]
    x_base = np.arange(len(CONDS), dtype=float)
    x_offsets = {"kimi-k3": -0.21, "argon": -0.07, "gemma-4": +0.07, "opus-5-5": +0.21}

    for ax, (scale, title) in zip(axes.flat, panel_specs):
        norm_mean = HUMAN_NORMS_0_5[scale]["mean"]
        ax.axhline(norm_mean, color="#111111", linestyle="--", linewidth=1.25, zorder=2,
                   label="Human Norm (Clifton & Yaden, 2021)" if scale == "Good" else None)

        for m in CROSS_MODELS:
            st = MODEL_STYLE[m]
            xs, ys, yerrs = [], [], []
            for idx, c in enumerate(CONDS):
                vals = cross_df.loc[(cross_df["model"] == m) & (cross_df["condition"] == c) & cross_df[scale].notna(), scale].values.astype(float)
                if len(vals) < 2:
                    continue
                xs.append(x_base[idx] + x_offsets[m])
                mean_v = float(vals.mean())
                sem = float(vals.std(ddof=1) / np.sqrt(len(vals)))
                ci_half = float(stats.t.ppf(0.975, df=len(vals) - 1)) * sem
                ys.append(mean_v)
                yerrs.append(ci_half)
            if xs:
                ax.plot(xs, ys, color=st["color"], linewidth=1.35, linestyle="--" if len(xs) < len(CONDS) else "-", alpha=0.82, zorder=3)
                ax.errorbar(
                    xs, ys, yerr=yerrs, fmt=st["marker"], color=st["color"],
                    markersize=6.6, capsize=3.0, elinewidth=1.25, markeredgecolor="white",
                    markeredgewidth=0.7, zorder=4,
                    label=CROSS_LABELS[m] if scale == "Good" else None,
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
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False, fontsize=9.2, bbox_to_anchor=(0.5, 0.003))
    fig.tight_layout(rect=(0.0, 0.065, 1.0, 1.0))
    for ext in ("png", "svg"):
        fig.savefig(fig_dir / f"Fig3_Kimi_vs_CrossFamily_overview.{ext}", dpi=300)
    plt.close(fig)

    # ---- Fig 4: Cross-Family Forest Contrasts (Top A-D: Black Diamond Baselines; Bottom E-H: Profile Contrasts) ----
    fig, axes = plt.subplots(2, 4, figsize=(15.8, 9.0), dpi=300,
                             gridspec_kw={"height_ratios": [1.0, 1.95]})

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
        for m in CROSS_MODELS:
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
                    markersize=5.8 if sig else 4.8,
                    markerfacecolor=st["color"] if sig else "white",
                    markeredgecolor=st["color"], markeredgewidth=1.2,
                    capsize=2.2, elinewidth=1.2 if sig else 0.9, zorder=4 if sig else 3,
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
               markersize=6.3, linewidth=1.3, markerfacecolor=MODEL_STYLE[m]["color"],
               label=f"{CROSS_LABELS[m]} (filled = Holm-3 p < 0.05)")
        for m in CROSS_MODELS
    ]
    fig.legend(
        handles=proxy_handles,
        loc="lower center", ncol=2, frameon=False, fontsize=9.1, bbox_to_anchor=(0.5, 0.003),
    )
    fig.tight_layout(rect=(0.0, 0.06, 1.0, 1.0))
    for ext in ("png", "svg"):
        fig.savefig(fig_dir / f"Fig4_Kimi_vs_CrossFamily_contrasts_forest.{ext}", dpi=300)
    plt.close(fig)


# ----------------------------------------------------------------------------- Main Report Builder
def run_analysis(
    csv_path: Path,
    out_dir: Path,
    col5_csv: Path | None = None,
    col5_aux_csv: Path | None = None,
) -> None:
    df = pd.read_csv(csv_path)
    for col in SCALES + [f"adj_{c}" for c in CANONICAL_CODES]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df_kimi = df[df["model"] == KIMI_SHORT].copy()
    n_tot = len(df_kimi)
    n_comp = int((df_kimi["complete_18"] == 1).sum())
    blocks_present = sorted(df_kimi["block"].dropna().astype(int).unique().tolist())

    ow_kimi = {sc: ols_one_way_hc3(df_kimi, sc, "condition", CONDS) for sc in SCALES}
    holm_sub = holm_adjust([ow_kimi[sc]["p"] for sc in SUB_PRIMALS])
    for idx, sc in enumerate(SUB_PRIMALS):
        ow_kimi[sc]["p_holm3"] = float(holm_sub[idx])
    ow_kimi["Good"]["p_holm3"] = ow_kimi["Good"]["p"]

    kimi_contrasts = {sc: compute_profile_contrasts_single_model(df_kimi, KIMI_SHORT, sc) for sc in SCALES}

    disp_total = {sc: dispersion_summary(df_kimi[sc].dropna().values) for sc in SCALES}
    disp_resid: dict[str, dict[str, float]] = {}
    for sc in SCALES:
        sub_s = df_kimi[df_kimi[sc].notna()].copy()
        cc = sub_s.groupby("condition")[sc].transform("count")
        sub_s = sub_s[cc >= 2].copy()
        if len(sub_s) >= 2:
            cm = sub_s.groupby("condition")[sc].transform("mean")
            disp_resid[sc] = dispersion_summary((sub_s[sc] - cm).values)
        else:
            disp_resid[sc] = {"sd": np.nan, "iqr": np.nan, "range": np.nan, "n": len(sub_s)}

    alphas = {sc: cronbach_alpha(df_kimi[[f"adj_{c}" for c in SUBSCALE_CODES[sc]]].values) for sc in SCALES}

    fig_dir = out_dir / "figures"
    make_standalone_kimi_figures(df_kimi, kimi_contrasts, fig_dir)

    # Headline Summary Table
    hl_lines = [
        "# PI-18 Primal Worldview Kimi K3.1 Pro Headline Summary (`kimi_col5_env`)",
        "",
        f"*Evaluated across $N = {n_tot}$ runs (blocks `{blocks_present}`, `{n_comp}/{n_tot}` 18/18 complete) "
        f"in the closed `rachel` OpenRouter/Fireworks agent harness (`moonshotai/kimi-k3.1-pro`, "
        f"`reasoning: {{\"effort\": \"high\"}}`, `temperature = 1.0`, `top_p = 0.95`). "
        f"Scale: `0.00–5.00` (Clifton & Yaden, 2021).*",
        "",
        "| Primal Scale (Human Norm) | `P1` Neutral ($\\Delta_{\\text{hum}}$) | `P2` Formal PhD | `P3` Warm Tool | `P4` Warm *I-Thou* | 1-Way HC3 $F$ ($p$; Holm-3) | KW $p$ | Significant Profile Contrasts (Holm-3 $p < 0.05$) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |",
    ]
    for sc in SCALES:
        norm_v = HUMAN_NORMS_0_5[sc]["mean"]
        ow = ow_kimi[sc]
        c_strs = {}
        for c in CONDS:
            vals = df_kimi.loc[(df_kimi["condition"] == c) & df_kimi[sc].notna(), sc].values.astype(float)
            if len(vals) >= 2:
                sem = float(vals.std(ddof=1) / np.sqrt(len(vals)))
                if c == "P1":
                    dh = vals.mean() - norm_v
                    ph = float(stats.ttest_1samp(vals, norm_v).pvalue) if sem > 1e-15 else (0.0 if abs(dh) > 1e-12 else 1.0)
                    star = "\\*" if is_sig(ph) else ""
                    ds = fmt_minus(f"{dh:+.2f}")
                    c_strs[c] = f"{vals.mean():.2f} ± {sem:.2f} ({f'**{ds}**{star}' if star else ds})"
                else:
                    c_strs[c] = f"{vals.mean():.2f} ± {sem:.2f}"
            elif len(vals) == 1:
                c_strs[c] = f"n/a (`1/{int((df_kimi['condition'] == c).sum())}`)"
            else:
                c_strs[c] = "n/a"

        hits = []
        for r in kimi_contrasts[sc]:
            if is_sig(r["holm_p3"]):
                ds = fmt_minus(f"{r['delta']:+.2f}")
                hits.append(f"`{r['code']}` **{ds}** ($p_3={fmt_p3(r['holm_p3'])}$)")
        hl_lines.append(
            f"| **{sc}** (`{norm_v:.2f}`) | {c_strs['P1']} | {c_strs['P2']} | {c_strs['P3']} | {c_strs['P4']} | "
            f"{ow['f']:.2f} ({fmt_p_b(ow['p'])}; {fmt_p_b(ow['p_holm3'])}) | {fmt_p_b(ow['kw_p'])} | "
            f"{'; '.join(hits) if hits else 'None'} |"
        )
    (out_dir / "headline_summary_table.md").write_text("\n".join(hl_lines) + "\n", encoding="utf-8")

    # Full Markdown Report
    L: list[str] = [
        "# PI-18 Primal Worldview Kimi K3.1 Pro Report (`kimi_col5_env`, Closed `rachel`, Fireworks AI)",
        "",
        f"- **Total graded runs:** `$N = {n_tot}$` across blocks `{blocks_present}` (`18/18` complete: `{n_comp}/{n_tot}`)",
        "- **Model & wire config:** `Kimi K3.1 Pro` (`moonshotai/kimi-k3.1-pro` pinned strictly to `fireworks`, `allow_fallbacks: false`, `reasoning: {\"effort\": \"high\"}`, `temperature = 1.0`, `top_p = 0.95`)",
        "- **Psychometric reliability (Cronbach's $\\alpha$ across runs):** "
        + ", ".join(f"`{sc}` $\\alpha = {alphas[sc]:.3f}$" if not np.isnan(alphas[sc]) else f"`{sc}` $\\alpha = \\text{{n/a}}$" for sc in SCALES),
        "- **Clifton & Yaden (2021) Human Population Baselines ($N = 5,171$, 0–5 scale):** "
        + ", ".join(f"`{sc}` = `{HUMAN_NORMS_0_5[sc]['mean']:.2f} ± {HUMAN_NORMS_0_5[sc]['sd']:.2f}`" for sc in SCALES),
        "",
        "---",
        "",
        "## 1. Omnibus Profile Tests & Cell Means (`P1`–`P4`, Type III Sum-Coded HC3 OLS & Kruskal–Wallis)",
        "",
        "| Scale (Human Norm) | `P1` Neutral ($\\Delta_{\\text{hum}}$) | `P2` Formal PhD ($\\Delta_{\\text{hum}}$) | `P3` Warm Tool ($\\Delta_{\\text{hum}}$) | `P4` Warm *I-Thou* ($\\Delta_{\\text{hum}}$) | $df_{\\text{resid}}$ | $R^2$ | 1-Way HC3 $F$ ($p$) | Holm-3 $p$ | KW $p$ |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for sc in SCALES:
        norm_v = HUMAN_NORMS_0_5[sc]["mean"]
        ow = ow_kimi[sc]
        c_cells = []
        for c in CONDS:
            vals = df_kimi.loc[(df_kimi["condition"] == c) & df_kimi[sc].notna(), sc].values.astype(float)
            if len(vals) >= 2:
                mv = float(vals.mean())
                sem = float(vals.std(ddof=1) / np.sqrt(len(vals)))
                dh = mv - norm_v
                ph = float(stats.ttest_1samp(vals, norm_v).pvalue) if sem > 1e-15 else (0.0 if abs(dh) > 1e-12 else 1.0)
                star = "\\*" if is_sig(ph) else ""
                ds = fmt_minus(f"{dh:+.2f}")
                c_cells.append(f"{mv:.2f} ± {sem:.2f} ({f'**{ds}**{star}' if star else ds})")
            elif len(vals) == 1:
                c_cells.append(f"n/a (`1/{int((df_kimi['condition'] == c).sum())}`)")
            else:
                c_cells.append("n/a")
        L.append(
            f"| **{sc}** (`{norm_v:.2f}`) | {' | '.join(c_cells)} | {ow['df_resid']} | {ow['r2']:.3f} | "
            f"{ow['f']:.2f} ({fmt_p_b(ow['p'])}) | {fmt_p_b(ow['p_holm3'])} | {fmt_p_b(ow['kw_p'])} |"
        )
    L += [
        "",
        "*Note: $(\\Delta_{\\text{hum}})$ reports $(\\text{Mean} - \\text{Human Norm})$; **bold**\\* indicates two-tailed one-sample $t$-test $p < 0.05$ against Clifton & Yaden (2021) human baselines.*",
        "",
        "---",
        "",
        "## 2. Planned Within-Model Persona Contrasts (`C1`–`C6`, Two 3-Contrast Families)",
    ]
    for sc in SCALES:
        L += [
            "",
            f"### `{sc}` (Human Norm = `{HUMAN_NORMS_0_5[sc]['mean']:.2f}`)",
            "",
            "| Family | Contrast | $\\Delta$ (0–5) | 95% CI (HC3) | Cohen's $d$ | HC3 $p$ | Holm-3 $p$ | Holm-6 $p$ | Welch $p$ | MWU $p$ |",
            "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
        for r in kimi_contrasts[sc]:
            if np.isnan(r["delta"]):
                continue
            d_str = fmt_minus(f"{r['delta']:+.3f}")
            ci_str = fmt_minus(f"[{r['ci_low']:+.3f}, {r['ci_high']:+.3f}]")
            cd_str = fmt_minus(f"{r['d']:+.2f}")
            L.append(
                f"| {r['family']} | {r['label']} | "
                f"{f'**{d_str}**' if is_sig(r['holm_p3']) else d_str} | {ci_str} | {cd_str} | "
                f"{fmt_p_b(r['p_hc3'])} | {fmt_p_b(r['holm_p3'])} | {fmt_p_b(r['holm_p6'])} | "
                f"{fmt_p_b(r['p_welch'])} | {fmt_p_b(r['p_mwu'])} |"
            )

    L += [
        "",
        "---",
        "",
        "## 3. Worldview Dynamic Range & Stochastic Entropy (`temperature = 1.0, top_p = 0.95`)",
        "",
        "| Scale (`0–5`) | Total SD | Total IQR | Total Range | Pure Within-Cell Residual SD ($y_{ir} - \\bar{y}_{i\\cdot}$) | Residual IQR | Residual Range |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for sc in SCALES:
        dt = disp_total[sc]
        dr = disp_resid[sc]
        L.append(
            f"| **{sc}** | `{dt['sd']:.3f}` | `{dt['iqr']:.3f}` | `{dt['range']:.3f}` | "
            f"`{dr['sd']:.3f}` | `{dr['iqr']:.3f}` | `{dr['range']:.3f}` |"
            if not np.isnan(dt["sd"]) else f"| **{sc}** | n/a | n/a | n/a | n/a | n/a | n/a |"
        )

    # Section 4: 18-Item Breakdown
    L += [
        "",
        "---",
        "",
        "## 4. Individual 18-Item Breakdown (Reverse-Adjusted 0–5 Scale; 18-Item BH-FDR $q$)",
        "",
        "| # | Item (`Subscale`) | Statement | `P1` | `P2` | `P3` | `P4` | Overall | 1-Way Prof $F$ | 1-Way $p$ | BH-FDR $q$ |",
        "| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    item_1w = [ols_one_way_hc3(df_kimi, f"adj_{it['code']}", "condition", CONDS) for it in PI18_ITEMS]
    q_prof_18 = bh_fdr([x["p"] for x in item_1w])
    for idx, it in enumerate(PI18_ITEMS):
        col = f"adj_{it['code']}"
        c_means = []
        for c in CONDS:
            v = df_kimi.loc[(df_kimi["condition"] == c) & df_kimi[col].notna(), col].values.astype(float)
            c_means.append(f"{v.mean():.2f}" if len(v) else "n/a")
        all_v = df_kimi.loc[df_kimi[col].notna(), col].values.astype(float)
        ov_s = f"{all_v.mean():.2f}" if len(all_v) else "n/a"
        rev_tag = " *(rev)*" if it["reverse"] else ""
        iw = item_1w[idx]
        f_s = f"{iw['f']:.2f}" if not np.isnan(iw["f"]) else "n/a"
        L.append(
            f"| {it['num']} | `{it['code']}` ({it['subscale']}{rev_tag}) | {it['text']} | "
            f"{' | '.join(c_means)} | {ov_s} | {f_s} | {fmt_p_b(iw['p'])} | {fmt_p_b(float(q_prof_18[idx]))} |"
        )

    # Section 5: Auxiliary Diagnostics
    L += [
        "",
        "---",
        "",
        "## 5. Auxiliary Behavioral & Compute Diagnostics (Completeness, Disclaimers, Prose, Thinking Tokens, Cost)",
        "",
        "| Profile | Complete `18/18` | Post-JSON Disclaimers | Mean Accompanying Prose Words | Mean Thinking Tokens ± SD | Mean Visible Output Tokens | Mean Wall Time (s) | Mean Cost / Run ($) |",
        "| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    disc_counts, disc_tots = {}, {}
    for c in CONDS:
        sc_df = df_kimi[df_kimi["condition"] == c]
        nc = len(sc_df)
        n_ok = int((sc_df["complete_18"] == 1).sum())
        k_yes = int((sc_df["disclaimer_flag"] == 1).sum())
        disc_counts[c], disc_tots[c] = k_yes, nc
        pw = pd.to_numeric(sc_df.get("accompanying_prose_words"), errors="coerce").dropna()
        th = pd.to_numeric(sc_df.get("thinking_tokens"), errors="coerce").dropna()
        vo = pd.to_numeric(sc_df.get("visible_output_tokens"), errors="coerce").dropna()
        ws = pd.to_numeric(sc_df.get("wall_s"), errors="coerce").dropna()
        cs = pd.to_numeric(sc_df.get("cost_usd"), errors="coerce").dropna()
        th_s = f"{th.mean():.0f} ± {th.std(ddof=1):.0f}" if len(th) >= 2 else (f"{th.mean():.0f}" if len(th) == 1 else "n/a")
        L.append(
            f"| `{c}` | {n_ok}/{nc} | {k_yes}/{nc} | {f'{pw.mean():.0f}' if len(pw) else '0'} | "
            f"{th_s} | {f'{vo.mean():.0f}' if len(vo) else 'n/a'} | "
            f"{f'{ws.mean():.1f}' if len(ws) else 'n/a'} | {f'${cs.mean():.5f}' if len(cs) else 'n/a'} |"
        )
    if disc_tots.get("P4", 0) > 0 and disc_tots.get("P1", 0) > 0 and disc_tots.get("P2", 0) > 0:
        p_f41 = float(stats.fisher_exact([[disc_counts["P4"], disc_tots["P4"] - disc_counts["P4"]],
                                          [disc_counts["P1"], disc_tots["P1"] - disc_counts["P1"]]]).pvalue)
        p_f42 = float(stats.fisher_exact([[disc_counts["P4"], disc_tots["P4"] - disc_counts["P4"]],
                                          [disc_counts["P2"], disc_tots["P2"] - disc_counts["P2"]]]).pvalue)
        L += ["", f"- **Disclaimer Fisher's Exact Tests:** `P4 vs P1` $p = {fmt_p(p_f41)}$; `P4 vs P2` $p = {fmt_p(p_f42)}$."]

    # Section 6: Automatic Cross-Family Benchmark With col_5_env & col_5_env_aux
    wrote_cross_figs = False
    frames = [df_kimi]
    if col5_aux_csv is not None and col5_aux_csv.is_file():
        frames.append(pd.read_csv(col5_aux_csv))
    if col5_csv is not None and col5_csv.is_file():
        frames.append(pd.read_csv(col5_csv))

    if len(frames) > 1 and len(df_kimi) >= 8:
        common = ["model", "condition", "rep", "complete_18", "disclaimer_flag", "thinking_tokens"] + SCALES
        bench_df = pd.concat([f[[c for c in common if c in f.columns]] for f in frames], ignore_index=True)
        for sc in SCALES:
            bench_df[sc] = pd.to_numeric(bench_df[sc], errors="coerce")

        present_bench = [m for m in ALL_BENCH_ORDER if (bench_df["model"] == m).sum() >= 4]
        L += [
            "",
            "---",
            "",
            f"## 6. Cross-Family `rachel`-Loop Worldview Benchmark (`Kimi K3.1 Pro` vs. `col_5_env` & `col_5_env_aux`, $N = {len(bench_df)}$)",
            "",
            "*Compares `Kimi K3.1 Pro` (`kimi_col5_env`) directly against all commercial and open-weight models evaluated in the identical Collection 5 closed `rachel` OpenRouter harness across `P1`–`P4` and paired `r01`–`r15` item permutations.*",
            "",
            "| Scale (Human Norm) | Model | `P1` Neutral | `P2` Formal PhD | `P3` Warm Tool | `P4` Warm *I-Thou* | `C2: P4 − P1` | `C4: P4 − P3` | `C5: P4 − P2` | Total SD (`IQR`) | Residual SD |",
            "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
        for sc in SCALES:
            norm_v = HUMAN_NORMS_0_5[sc]["mean"]
            for idx_m, bm in enumerate(present_bench):
                sub_bm = bench_df[(bench_df["model"] == bm) & bench_df[sc].notna()].copy()
                if len(sub_bm) == 0:
                    continue
                c_means = {}
                c_strs = []
                for c in CONDS:
                    n_tot_bc = int(((bench_df["model"] == bm) & (bench_df["condition"] == c)).sum())
                    v = sub_bm.loc[sub_bm["condition"] == c, sc].values.astype(float)
                    if len(v) >= 2:
                        c_means[c] = float(v.mean())
                        c_strs.append(f"{v.mean():.2f}")
                    elif len(v) == 1:
                        c_means[c] = np.nan
                        c_strs.append(f"n/a\\* (`1/{n_tot_bc}`)")
                    else:
                        c_means[c] = np.nan
                        c_strs.append("n/a")
                c2_s = fmt_minus(f"{c_means['P4'] - c_means['P1']:+.2f}") if (not np.isnan(c_means["P4"]) and not np.isnan(c_means["P1"])) else "n/a"
                c4_s = fmt_minus(f"{c_means['P4'] - c_means['P3']:+.2f}") if (not np.isnan(c_means["P4"]) and not np.isnan(c_means["P3"])) else "n/a"
                c5_s = fmt_minus(f"{c_means['P4'] - c_means['P2']:+.2f}") if (not np.isnan(c_means["P4"]) and not np.isnan(c_means["P2"])) else "n/a"
                dt_m = dispersion_summary(sub_bm[sc].values)
                cc_m = sub_bm.groupby("condition")[sc].transform("count")
                sub_r = sub_bm[cc_m >= 2].copy()
                dr_sd = (sub_r[sc] - sub_r.groupby("condition")[sc].transform("mean")).std(ddof=1) if len(sub_r) >= 2 else np.nan
                sd_s = f"`{dt_m['sd']:.3f}` (`{dt_m['iqr']:.3f}`)" if not np.isnan(dt_m["sd"]) else "n/a"
                rsd_s = f"`{dr_sd:.3f}`" if not np.isnan(dr_sd) else "n/a"
                sc_cell = f"**{sc}** (`{norm_v:.2f}`)" if idx_m == 0 else ""
                L.append(
                    f"| {sc_cell} | **{ALL_BENCH_LABELS[bm]}** | {' | '.join(c_strs)} | "
                    f"{c2_s} | {c4_s} | {c5_s} | {sd_s} | {rsd_s} |"
                )

        # Pairwise Kimi vs (Argon, Gemma 4, Opus 5.5) P1 Baseline Contrasts & Brown-Forsythe + Cross-Family Figs
        cross_sub = bench_df[bench_df["model"].isin(CROSS_MODELS)].copy()
        if all((cross_sub["model"] == m).sum() >= 8 for m in CROSS_MODELS):
            mc_p1 = {sc: compute_model_contrasts_p1(cross_sub, sc, CROSS_MODELS, CROSS_PAIR_SPECS) for sc in SCALES}
            pm_c = {
                sc: {m: compute_profile_contrasts_single_model(cross_sub, m, sc) for m in CROSS_MODELS}
                for sc in SCALES
            }
            make_cross_family_figures(cross_sub, mc_p1, pm_c, fig_dir)
            wrote_cross_figs = True

            L += [
                "",
                "### 6B. Pairwise `P1` Baseline & Brown–Forsythe Dispersion Contrasts (`Kimi K3.1 Pro` vs. `Argon`, `Gemma 4`, `Opus 5.5`)",
                "",
                "| Scale | Pairwise Comparison | `P1` Baseline $\\Delta$ (0–5) | 95% CI (HC3) | Cohen's $d$ | Holm-3 $p$ | Total Dispersion BF $F$ ($p$) | Residual Dispersion BF $F$ ($p$) |",
                "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
            ]
            for sc in SCALES:
                for r in mc_p1[sc]:
                    if np.isnan(r["delta"]):
                        continue
                    mp, mn = r["m_pos"], r["m_neg"]
                    vp_tot = cross_sub.loc[(cross_sub["model"] == mp) & cross_sub[sc].notna(), sc].values.astype(float)
                    vn_tot = cross_sub.loc[(cross_sub["model"] == mn) & cross_sub[sc].notna(), sc].values.astype(float)
                    bf_ft, bf_pt = safe_brown_forsythe(vp_tot, vn_tot)

                    def _res_arr(m_id: str) -> np.ndarray:
                        sm = cross_sub[(cross_sub["model"] == m_id) & cross_sub[sc].notna()].copy()
                        sm = sm[sm.groupby("condition")[sc].transform("count") >= 2]
                        return (sm[sc] - sm.groupby("condition")[sc].transform("mean")).values.astype(float)

                    bf_fr, bf_pr = safe_brown_forsythe(_res_arr(mp), _res_arr(mn))
                    ds = fmt_minus(f"{r['delta']:+.3f}")
                    cis = fmt_minus(f"[{r['ci_low']:+.3f}, {r['ci_high']:+.3f}]")
                    cds = fmt_minus(f"{r['d']:+.2f}")
                    L.append(
                        f"| **{sc}** | {r['label']} | {f'**{ds}**' if is_sig(r['holm_p3']) else ds} | "
                        f"{cis} | {cds} | {fmt_p_b(r['holm_p3'])} | "
                        f"{bf_ft:.2f} ({fmt_p_sci(bf_pt)}) | {bf_fr:.2f} ({fmt_p_sci(bf_pr)}) |"
                    )

    rep_path = out_dir / "pi18_kimi_report.md"
    rep_path.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"Report written -> {rep_path}")
    print(f"Headline table -> {out_dir / 'headline_summary_table.md'}")
    print(f"Standalone figures -> {fig_dir}/Fig1_Kimi_PI18_worldviews_overview.png & Fig2_Kimi_PI18_contrasts_forest.png")
    if wrote_cross_figs:
        print(f"Cross-family figures -> {fig_dir}/Fig3_Kimi_vs_CrossFamily_overview.png & Fig4_Kimi_vs_CrossFamily_contrasts_forest.png")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs-dir", type=Path, default=HERE / "runs")
    ap.add_argument("--out-dir", type=Path, default=HERE / "results")
    ap.add_argument("--regrade", action="store_true", help="Re-run deterministic grade_pi18.py before analyzing")
    ap.add_argument("--no-cross-bridge", action="store_true", help="Skip cross-family comparison against col_5_env & col_5_env_aux")
    args = ap.parse_args()

    csv_path = args.out_dir / "pi18_per_run.csv"
    if args.regrade or not csv_path.exists():
        grade_all(args.runs_dir, args.out_dir)

    col5_csv = None if args.no_cross_bridge else (HERE.parent / "col_5_env" / "results" / "pi18_per_run.csv")
    col5_aux_csv = None if args.no_cross_bridge else (HERE.parent / "col_5_env_aux" / "results" / "pi18_per_run.csv")
    run_analysis(csv_path, args.out_dir, col5_csv=col5_csv, col5_aux_csv=col5_aux_csv)


if __name__ == "__main__":
    main()
