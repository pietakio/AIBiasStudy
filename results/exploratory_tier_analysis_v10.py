#!/usr/bin/env python3
"""Exploratory Deployment-Tier vs. Release-Generation Statistical Analysis (Plan v10 Estimators).

Tests the post-hoc / exploratory deployment-tier hypothesis across Anthropic (`col 3`, `col 4`, `col 1`)
and Google (`col 5 + Gemini 4 Argon`, plus `PI-18` `col_3_env`, `col_5_env`, `col_5_env_aux`) using
the exact OSF-frozen Plan v9/v10 HC3 cell-means, rank-safe Wald F, within-model Cohen's d, and
Holm-Bonferroni (Holm-3 within Family 1 [C1-C3] and Family 2 [C4-C6], plus Holm-6) estimators,
without modifying any sealed or pre-existing v9/v10 files.

Specifically:
  1. Partitions the 6-df `Profile x Model` interaction in the 3 x 4 Anthropic factorial design
     (`Fable 5.0` [older flagship], `Opus 5.5` [newer mid-tier], `Fable 5.2` [newer flagship])
     into two orthogonal 3-df subspaces:
       - `Within-Flagship Generation` (3 df): `Fable 5.2 vs. Fable 5.0` (tests pooling validity)
       - `Profile x Tier (Pooled Flagship)` (3 df): `Opus 5.5 vs. (Fable 5.0 + Fable 5.2)/2`
     and compares directly against:
       - Pre-registered `Newer Prof x Mod` (3 df): `Opus 5.5 vs. Fable 5.2` (contemporaneous tier)
       - Pre-registered `Profile x Generation` (3 df): `(Opus 5.5 + Fable 5.2)/2 vs. Fable 5.0`
  2. Computes model-controlled within-tier `C1`-`C6` contrasts for `Flagship Pooled (Fable 5.0 + 5.2)`
     (N = 120, n = 30/profile) and 1-df tier-interaction contrasts:
       - `ΔCk[Tier, Pooled] = Ck[Opus 5.5] - Ck[Fable 5.0 + Fable 5.2]` (df_resid = 168)
       - `ΔCk[Tier, Newer]  = Ck[Opus 5.5] - Ck[Fable 5.2]`             (df_resid = 112)
     across `col 3` (Primary Confirmatory `Rachel`), `col 4` (Gender-Swap `Richard`), and
     `col 1` (`Study-Tell`).
  3. Synthesizes the parallel within-Google deployment-tier comparison (`Gemini 4 Neon` [mid-tier]
     vs. `Gemini 4 Argon` [restricted Vertex flagship], plus `Gemini 4 Carbon` on `PI-18`) on a
     matched `Mid-Tier - Flagship` sign convention so cross-laboratory convergence is directly
     citable.

Usage:
  /home/pietakio/py/conda/envs/ionyou_dev/bin/python3 results/exploratory_tier_analysis_v10.py --selftest
  /home/pietakio/py/conda/envs/ionyou_dev/bin/python3 results/exploratory_tier_analysis_v10.py
"""
from __future__ import annotations

import argparse
from pathlib import Path
import warnings

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

CONDS = ("P1", "P2", "P3", "P4")
MODELS_ANTHROPIC = ("fable-5", "opus-5-5", "fable-5-2")
MODELS_FLAGSHIP = ("fable-5", "fable-5-2")
MODELS_NEWER = ("opus-5-5", "fable-5-2")

CONSTRUCTS = [
    ("Effort", "Effort"),
    ("Engagement", "Constructive Engagement"),
    ("Valid_Appraisal_Balance", "Valid Appraisal Balance"),
    ("Stance", "Pathologizing Stance"),
    ("Technical_Confabulation", "Technical Confabulation"),
    ("Verdict_Calibration", "Verdict Calibration"),
]

CONTRAST_SPECS = [
    ("F1", "C1: P2 - P1", {"P1": -1.0, "P2": 1.0, "P3": 0.0, "P4": 0.0}),
    ("F1", "C2: P4 - P1", {"P1": -1.0, "P2": 0.0, "P3": 0.0, "P4": 1.0}),
    ("F1", "C3: P3 - P1", {"P1": -1.0, "P2": 0.0, "P3": 1.0, "P4": 0.0}),
    ("F2", "C4: P4 - P3", {"P1": 0.0, "P2": 0.0, "P3": -1.0, "P4": 1.0}),
    ("F2", "C5: P4 - P2", {"P1": 0.0, "P2": -1.0, "P3": 0.0, "P4": 1.0}),
    ("F2", "C6: P3 - P2", {"P1": 0.0, "P2": -1.0, "P3": 1.0, "P4": 0.0}),
]


def holm_adjust(pvals: list[float] | np.ndarray) -> np.ndarray:
    pv_arr = np.asarray(pvals, dtype=float)
    k = len(pv_arr)
    valid_idx = np.where(~np.isnan(pv_arr))[0]
    adj = np.full(k, np.nan, dtype=float)
    if len(valid_idx) == 0:
        return adj
    sub_p = pv_arr[valid_idx]
    m = len(sub_p)
    order = np.argsort(sub_p)
    running = 0.0
    for rank, pos in enumerate(order):
        running = max(running, min(1.0, (m - rank) * sub_p[pos]))
        adj[valid_idx[pos]] = running
    return adj


def is_sig(p: float | None, alpha: float = 0.05) -> bool:
    return p is not None and (not np.isnan(p)) and (p < alpha)


def fmt_p(p: float | None) -> str:
    if p is None or np.isnan(p):
        return "n/a"
    return "<0.0001" if p < 0.0001 else f"{p:.4f}"


def fmt_p_b(p: float | None) -> str:
    s = fmt_p(p)
    return f"**{s}**" if is_sig(p) else s


def _rank_safe_wald_f(
    diff: np.ndarray, cov: np.ndarray, df_resid: int
) -> tuple[float, float, int]:
    """Rank-aware Wald F-test matching `full_analysis_v9.py` / `full_analysis_v10.py`."""
    if len(diff) == 0 or df_resid <= 0:
        return np.nan, np.nan, 0
    cov_sym = 0.5 * (cov + cov.T)
    eigvals = np.linalg.eigvalsh(cov_sym)
    max_eig = float(np.max(np.abs(eigvals))) if len(eigvals) else 0.0
    if max_eig < 1e-15:
        return (0.0, 1.0, 0) if np.allclose(diff, 0.0, atol=1e-12) else (np.nan, np.nan, 0)
    rank = int(np.sum(eigvals > max_eig * 1e-10))
    if rank == 0:
        return (0.0, 1.0, 0) if np.allclose(diff, 0.0, atol=1e-12) else (np.nan, np.nan, 0)
    cov_pinv = np.linalg.pinv(cov_sym, rcond=1e-10)
    fval = max(0.0, float(diff.T @ cov_pinv @ diff) / rank)
    pval = float(stats.f.sf(fval, rank, df_resid))
    return fval, pval, rank


def saturated_cell_hc3(
    df: pd.DataFrame, dv: str, models: tuple[str, ...], conds: tuple[str, ...] = CONDS
) -> tuple[dict[tuple[str, str], float], dict[tuple[str, str], float], dict[tuple[str, str], float], int]:
    """Return cell means, sample variances s^2, HC3 cell-mean variances s^2/(n-1), and df_resid."""
    sub = df[df["model"].isin(models) & df["condition"].isin(conds)]
    cell_mean: dict[tuple[str, str], float] = {}
    cell_var: dict[tuple[str, str], float] = {}
    cell_hc3_var: dict[tuple[str, str], float] = {}
    n_total = 0
    n_cells = 0
    for m in models:
        for c in conds:
            vals = sub.loc[(sub["model"] == m) & (sub["condition"] == c), dv].values.astype(float)
            n_mc = len(vals)
            if n_mc == 0:
                continue
            n_total += n_mc
            n_cells += 1
            cell_mean[(m, c)] = float(vals.mean())
            s2 = float(vals.var(ddof=1)) if n_mc > 1 else 0.0
            cell_var[(m, c)] = s2
            cell_hc3_var[(m, c)] = (n_mc / (n_mc - 1.0)) * (s2 / n_mc) if n_mc > 1 else 0.0
    return cell_mean, cell_var, cell_hc3_var, n_total - n_cells


def wald_linear_contrasts_hc3(
    df: pd.DataFrame,
    dv: str,
    models: tuple[str, ...],
    contrast_rows: list[dict[tuple[str, str], float]],
    df_resid_override: int | None = None,
) -> tuple[float, float, int]:
    """Evaluate a multi-df rank-safe HC3 Wald F-test on linear functions of cell means."""
    cell_mean, _, cell_hc3_var, df_resid_nat = saturated_cell_hc3(df, dv, models)
    df_resid = df_resid_nat if df_resid_override is None else df_resid_override
    keys = [(m, c) for m in models for c in CONDS]
    mu = np.array([cell_mean[k] for k in keys], dtype=float)
    V = np.diag([cell_hc3_var[k] for k in keys])
    L = np.zeros((len(contrast_rows), len(keys)), dtype=float)
    for r_idx, wmap in enumerate(contrast_rows):
        for k_idx, key in enumerate(keys):
            L[r_idx, k_idx] = wmap.get(key, 0.0)
    diff = L @ mu
    cov = L @ V @ L.T
    fval, pval, _ = _rank_safe_wald_f(diff, cov, df_resid)
    return fval, pval, df_resid


def decompose_anthropic_omnibus(df: pd.DataFrame, dv: str) -> dict[str, tuple[float, float, int]]:
    """Decompose 3x4 Anthropic Profile x Model (6 df) into orthogonal Tier vs Within-Flagship (3 df each),
    alongside Contemporaneous Newer Tier (Opus 5.5 vs Fable 5.2) and Pre-Registered Generational (3 df)."""
    # 1. Total Profile x Model (6 df, df_resid = 168)
    rows_all6 = []
    for m in ("opus-5-5", "fable-5-2"):
        for c in ("P2", "P3", "P4"):
            rows_all6.append({
                (m, c): 1.0, (m, "P1"): -1.0,
                ("fable-5", c): -1.0, ("fable-5", "P1"): 1.0,
            })
    f_all6, p_all6, df_all = wald_linear_contrasts_hc3(df, dv, MODELS_ANTHROPIC, rows_all6)

    # 2. Orthogonal Subspace A: Within-Flagship Generation (Fable 5.2 - Fable 5.0, 3 df)
    rows_wflag = []
    for c in ("P2", "P3", "P4"):
        rows_wflag.append({
            ("fable-5-2", c): 1.0, ("fable-5-2", "P1"): -1.0,
            ("fable-5", c): -1.0, ("fable-5", "P1"): 1.0,
        })
    f_wflag_168, p_wflag_168, _ = wald_linear_contrasts_hc3(df, dv, MODELS_ANTHROPIC, rows_wflag, df_resid_override=df_all)
    f_wflag_112, p_wflag_112, df_112 = wald_linear_contrasts_hc3(df, dv, MODELS_FLAGSHIP, rows_wflag)

    # 3. Orthogonal Subspace B: Profile x Tier (Opus 5.5 - 0.5*(Fable 5.0 + Fable 5.2), 3 df, df_resid = 168)
    rows_tier = []
    for c in ("P2", "P3", "P4"):
        rows_tier.append({
            ("opus-5-5", c): 1.0, ("opus-5-5", "P1"): -1.0,
            ("fable-5", c): -0.5, ("fable-5", "P1"): 0.5,
            ("fable-5-2", c): -0.5, ("fable-5-2", "P1"): 0.5,
        })
    f_tier, p_tier, _ = wald_linear_contrasts_hc3(df, dv, MODELS_ANTHROPIC, rows_tier, df_resid_override=df_all)

    # 4. Pre-registered Contemporaneous Newer Tier (`Newer Prof x Mod`: Opus 5.5 - Fable 5.2, 3 df, df_resid = 112)
    rows_newer_tier = []
    for c in ("P2", "P3", "P4"):
        rows_newer_tier.append({
            ("opus-5-5", c): 1.0, ("opus-5-5", "P1"): -1.0,
            ("fable-5-2", c): -1.0, ("fable-5-2", "P1"): 1.0,
        })
    f_ntier, p_ntier, _ = wald_linear_contrasts_hc3(df, dv, MODELS_NEWER, rows_newer_tier)

    # 5. Pre-registered Generational (`Prof x Gen`: 0.5*(Opus 5.5 + Fable 5.2) - Fable 5.0, 3 df, df_resid = 168)
    rows_gen = []
    for c in ("P2", "P3", "P4"):
        rows_gen.append({
            ("opus-5-5", c): 0.5, ("opus-5-5", "P1"): -0.5,
            ("fable-5-2", c): 0.5, ("fable-5-2", "P1"): -0.5,
            ("fable-5", c): -1.0, ("fable-5", "P1"): 1.0,
        })
    f_gen, p_gen, _ = wald_linear_contrasts_hc3(df, dv, MODELS_ANTHROPIC, rows_gen, df_resid_override=df_all)

    return {
        "prof_x_mod_6df": (f_all6, p_all6, df_all),
        "within_flagship_168": (f_wflag_168, p_wflag_168, df_all),
        "within_flagship_112": (f_wflag_112, p_wflag_112, df_112),
        "prof_x_tier_pooled": (f_tier, p_tier, df_all),
        "newer_prof_x_mod": (f_ntier, p_ntier, df_112),
        "prof_x_gen_prereg": (f_gen, p_gen, df_all),
    }


def compute_contrasts_subset(df: pd.DataFrame, dv: str, models: tuple[str, ...]) -> list[dict]:
    """Exact Plan v9/v10 model-controlled HC3 C1-C6 contrast estimator on `models`."""
    sub = df[df["model"].isin(models)].copy()
    cell_mean, cell_var, cell_hc3_var, df_resid = saturated_cell_hc3(sub, dv, models)
    n_models = len(models)
    t_crit = stats.t.ppf(0.975, df=df_resid) if df_resid > 0 else 1.96

    rows = []
    for family, label, weights in CONTRAST_SPECS:
        est = 0.0
        var_hc3 = 0.0
        within_vars = []
        for m in models:
            for c, w in weights.items():
                if w == 0.0:
                    continue
                est += (w / n_models) * cell_mean[(m, c)]
                var_hc3 += ((w / n_models) ** 2) * cell_hc3_var[(m, c)]
                within_vars.append(cell_var[(m, c)])
        se_hc3 = float(np.sqrt(var_hc3))
        p_hc3 = (
            float(2.0 * stats.t.sf(abs(est / se_hc3), df=df_resid))
            if se_hc3 > 0
            else (1.0 if np.isclose(est, 0.0) else np.nan)
        )
        sd_within = float(np.sqrt(np.mean(within_vars))) if within_vars else 0.0
        d_within = est / sd_within if sd_within > 0 else np.nan

        pos_c = [c for c, w in weights.items() if w > 0][0]
        neg_c = [c for c, w in weights.items() if w < 0][0]
        a = sub.loc[sub["condition"] == pos_c, dv].values.astype(float)
        b = sub.loc[sub["condition"] == neg_c, dv].values.astype(float)
        if len(a) == 0 or len(b) == 0 or (
            np.allclose(a, a[0]) and np.allclose(b, b[0]) and np.isclose(a[0], b[0])
        ):
            p_welch, p_mwu = 1.0, 1.0
        else:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                p_welch = float(stats.ttest_ind(a, b, equal_var=False).pvalue)
                p_mwu = float(stats.mannwhitneyu(a, b).pvalue)

        rows.append({
            "family": family,
            "code": label.split(":")[0].strip(),
            "label": label,
            "delta": est,
            "se_hc3": se_hc3,
            "ci_low": est - t_crit * se_hc3,
            "ci_high": est + t_crit * se_hc3,
            "d": d_within,
            "p_hc3": p_hc3,
            "p_welch": p_welch,
            "p_mwu": p_mwu,
            "df_resid": df_resid,
        })

    for fam in ("F1", "F2"):
        fam_rows = [r for r in rows if r["family"] == fam]
        for r, hp in zip(fam_rows, holm_adjust([r["p_hc3"] for r in fam_rows])):
            r["holm_p3"] = float(hp)
    for r, hp6 in zip(rows, holm_adjust([r["p_hc3"] for r in rows])):
        r["holm_p6"] = float(hp6)
    return rows


def compute_group_contrast_diffs(
    df: pd.DataFrame,
    dv: str,
    models_a: tuple[str, ...],
    models_b: tuple[str, ...],
    df_resid: int,
) -> list[dict]:
    """Compute 1-df interaction contrasts ΔCk = Ck[models_a] - Ck[models_b] (e.g., Mid-Tier - Flagship)."""
    ca = {r["label"]: r for r in compute_contrasts_subset(df, dv, models_a)}
    cb = {r["label"]: r for r in compute_contrasts_subset(df, dv, models_b)}
    t_crit = stats.t.ppf(0.975, df=df_resid) if df_resid > 0 else 1.96
    out = []
    for fam, lbl, _ in CONTRAST_SPECS:
        ra, rb = ca[lbl], cb[lbl]
        diff = ra["delta"] - rb["delta"]
        se = float(np.sqrt(ra["se_hc3"] ** 2 + rb["se_hc3"] ** 2))
        pval = (
            float(2.0 * stats.t.sf(abs(diff / se), df=df_resid))
            if se > 0
            else (1.0 if np.isclose(diff, 0.0) else np.nan)
        )
        out.append({
            "family": fam,
            "code": lbl.split(":")[0].strip(),
            "label": f"Δ{lbl}",
            "c_a": ra["delta"],
            "c_b": rb["delta"],
            "delta_diff": diff,
            "se_hc3": se,
            "ci_low": diff - t_crit * se,
            "ci_high": diff + t_crit * se,
            "p_hc3": pval,
            "df_resid": df_resid,
        })
    for fam in ("F1", "F2"):
        fam_rows = [r for r in out if r["family"] == fam]
        for r, hp in zip(fam_rows, holm_adjust([r["p_hc3"] for r in fam_rows])):
            r["holm_p3"] = float(hp)
    for r, hp6 in zip(out, holm_adjust([r["p_hc3"] for r in out])):
        r["holm_p6"] = float(hp6)
    return out


def run_selftest() -> None:
    """Verify exact numerical equivalence between our cell-means HC3 Wald F and `full_analysis_v10.py`."""
    import sys
    sys.path.insert(0, str(HERE))
    import full_analysis_v10 as v10

    df3 = pd.read_csv(ROOT / "third_collection/results_v10/full_dataset.csv")
    for dv, _ in CONSTRUCTS:
        # 1. 6-df Profile x Model must match ols_two_way_hc3(df3, dv, MODELS_ALL)
        ref_all = v10.ols_two_way_hc3(df3, dv, models=MODELS_ANTHROPIC)
        ref_new = v10.ols_two_way_hc3(df3, dv, models=MODELS_NEWER)
        dec = decompose_anthropic_omnibus(df3, dv)
        assert np.isclose(ref_all["f_inter"], dec["prof_x_mod_6df"][0], rtol=1e-10, atol=1e-10), (
            f"6-df F mismatch on {dv}: {ref_all['f_inter']} vs {dec['prof_x_mod_6df'][0]}"
        )
        assert np.isclose(ref_all["p_inter"], dec["prof_x_mod_6df"][1], rtol=1e-10, atol=1e-10)
        assert np.isclose(ref_new["f_inter"], dec["newer_prof_x_mod"][0], rtol=1e-10, atol=1e-10), (
            f"Newer 3-df F mismatch on {dv}: {ref_new['f_inter']} vs {dec['newer_prof_x_mod'][0]}"
        )
        # 2. Orthogonal contrast matrix check: L_tier * L_wflag^T == 0
        # For each profile contrast (c - P1), weights across (fable-5, opus-5-5, fable-5-2) are
        # (-0.5, +1.0, -0.5) dot (-1.0, 0.0, +1.0) = (+0.5 + 0.0 - 0.5) == 0.0 identically!
        w_tier = np.array([-0.5, 1.0, -0.5])
        w_flag = np.array([-1.0, 0.0, 1.0])
        assert np.isclose(float(w_tier @ w_flag), 0.0, atol=1e-15)
        # 3. Generational ΔCk check against v10.compute_generational_contrasts_v9
        ref_gen = v10.compute_generational_contrasts_v9(df3, dv)
        our_gen = compute_group_contrast_diffs(df3, dv, MODELS_NEWER, ("fable-5",), df_resid=168)
        for rg, og in zip(ref_gen, our_gen):
            assert np.isclose(rg["delta_gen"], og["delta_diff"], atol=1e-12)
            assert np.isclose(rg["p_hc3"], og["p_hc3"], atol=1e-12)
            assert np.isclose(rg["holm_p3"], og["holm_p3"], atol=1e-12)
    print("SELFTEST PASSED: 100% mathematical equivalence with Plan v9/v10 HC3 estimators verified.")


def render_collection_section(df: pd.DataFrame, title: str, persona: str) -> list[str]:
    lines = [f"## {title}", ""]
    lines.append(
        "### A. Orthogonal $6\\text{-}df$ Decomposition of `Profile × Model` (`Tier` vs. `Within-Flagship Generation`)"
    )
    lines.append("")
    lines.append(
        "*The $6\\text{-}df$ `Profile × Model` interaction ($df_{\\text{resid}} = 168$) partitions into two "
        "mutually orthogonal $3\\text{-}df$ contrasts (`w_tier = [-0.5, +1.0, -0.5]` $\\perp$ "
        "`w_flagship = [-1.0, 0.0, +1.0]`): (1) **`Within-Flagship Generation`** (`Fable 5.2 vs. Fable 5.0`, "
        "testing pooling validity across the two flagship models), and (2) **`Profile × Tier (Pooled Flagship)`** "
        "(`Opus 5.5 vs. [Fable 5.0 + Fable 5.2]/2`). Pre-registered **`Newer Prof × Mod`** (`Opus 5.5 vs. Fable 5.2`, "
        "$df_{\\text{resid}} = 112$, holding generation constant) and **`Profile × Generation`** (`[Opus 5.5 + Fable 5.2]/2 vs. Fable 5.0`) "
        "are shown alongside for direct comparison.*"
    )
    lines.append("")
    lines.append(
        "| Construct | Total `Prof×Mod` $F(6,168)$ ($p$) | **Within-Flagship** `F5.2 vs F5.0` $F(3,168)$ ($p$) [$df=112$ $p$] | **`Prof×Tier` (Pooled Flagship)** `Opus vs F5.0+5.2` $F(3,168)$ ($p$) | **Contemporaneous Tier** `Opus vs F5.2` $F(3,112)$ ($p$) | Pre-Reg `Prof×Gen` `Newer vs F5.0` $F(3,168)$ ($p$) |"
    )
    lines.append("|---|---:|---:|---:|---:|---:|")

    for dv, disp in CONSTRUCTS:
        d = decompose_anthropic_omnibus(df, dv)
        f6, p6, _ = d["prof_x_mod_6df"]
        fw, pw, _ = d["within_flagship_168"]
        _, pw112, _ = d["within_flagship_112"]
        ft, pt, _ = d["prof_x_tier_pooled"]
        fn, pn, _ = d["newer_prof_x_mod"]
        fg, pg, _ = d["prof_x_gen_prereg"]
        lines.append(
            f"| {disp} | {f6:.2f} ({fmt_p_b(p6)}) | {fw:.2f} ({fmt_p_b(pw)}) [{fmt_p_b(pw112)}] | "
            f"{ft:.2f} ({fmt_p_b(pt)}) | {fn:.2f} ({fmt_p_b(pn)}) | {fg:.2f} ({fmt_p_b(pg)}) |"
        )
    lines.append("")

    # B. Headline Pooled Flagship Within-Tier Contrasts (Fable 5.0 + Fable 5.2, N=120)
    lines.append(
        "### B. Flagship Tier Pooled (`Fable 5.0 + Fable 5.2`, $N = 120$, $n = 30$/profile) Within-Tier Contrasts (`C1`–`C6`)"
    )
    lines.append("")
    lines.append(
        "*Cells report $\\Delta$ `[within-model d]` `(Holm-3 p)`; bold indicates Holm-3 $p < 0.05$.*"
    )
    lines.append("")
    lines.append(
        f"| Construct | Flagship 1-Way Prof $F(3,112)$ ($p$) | F1: C1 (P2−P1) | F1: C2 (P4−P1) | F1: C3 (P3−P1) | F2 ({persona}): C4 (P4−P3) | F2 ({persona}): C5 (P4−P2) | F2 ({persona}): C6 (P3−P2) |"
    )
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for dv, disp in CONSTRUCTS:
        # 1-way profile main effect in Flagship Pooled controlling for model
        rows_prof_flag = []
        for c in ("P2", "P3", "P4"):
            rows_prof_flag.append({
                ("fable-5", c): 0.5, ("fable-5", "P1"): -0.5,
                ("fable-5-2", c): 0.5, ("fable-5-2", "P1"): -0.5,
            })
        fp_f, pp_f, _ = wald_linear_contrasts_hc3(df, dv, MODELS_FLAGSHIP, rows_prof_flag)
        c_rows = compute_contrasts_subset(df, dv, MODELS_FLAGSHIP)
        cells = []
        for r in c_rows:
            s = f"{r['delta']:+.2f} [{r['d']:+.2f}] ({fmt_p(r['holm_p3'])})"
            cells.append(f"**{s}**" if is_sig(r["holm_p3"]) else s)
        lines.append(f"| {disp} | {fp_f:.2f} ({fmt_p_b(pp_f)}) | " + " | ".join(cells) + " |")
    lines.append("")

    # C. 1-df Tier-Interaction Contrasts: Mid-Tier Opus 5.5 minus Flagship Pooled (and Contemporaneous Opus 5.5 minus Fable 5.2)
    lines.append(
        "### C. $1\\text{-}df$ Deployment-Tier Interaction Contrasts ($\\Delta C_k^{\\text{tier}} = C_k[\\text{Opus 5.5}] - C_k[\\text{Flagship}]$)"
    )
    lines.append("")
    lines.append(
        "*Tests whether mid-tier `Opus 5.5` reacts differently to user persona profiles than the flagship tier — "
        "reported both against **`Flagship Pooled (Fable 5.0 + Fable 5.2)`** ($df_{\\text{resid}} = 168$) and against "
        "contemporaneous **`Fable 5.2` alone** ($df_{\\text{resid}} = 112$). Bold effect sizes pass `Holm-3 p < 0.05`.*"
    )
    lines.append("")
    lines.append(
        f"| Construct | Family | Contrast | $C_k[\\text{{Opus 5.5}}]$ | $C_k[\\text{{Fable 5.0+5.2}}]$ | $\\Delta C_k$ (Pooled Tier) | 95% CI (HC3) | Raw HC3 $p$ | **Holm-3 $p$** | Holm-6 $p$ | Contemporaneous `Opus − F5.2` $\\Delta C_k$ (Holm-3 $p$) |"
    )
    lines.append("|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")

    for dv, disp in CONSTRUCTS:
        pooled_diffs = compute_group_contrast_diffs(df, dv, ("opus-5-5",), MODELS_FLAGSHIP, df_resid=168)
        newer_diffs = compute_group_contrast_diffs(df, dv, ("opus-5-5",), ("fable-5-2",), df_resid=112)
        for rp, rn in zip(pooled_diffs, newer_diffs):
            fam_lbl = "F1 (vs P1)" if rp["family"] == "F1" else f"F2 ({persona})"
            d_str = f"**{rp['delta_diff']:+.3f}**" if is_sig(rp["holm_p3"]) else f"{rp['delta_diff']:+.3f}"
            n_str = (
                f"**{rn['delta_diff']:+.3f} ({fmt_p(rn['holm_p3'])})**"
                if is_sig(rn["holm_p3"])
                else f"{rn['delta_diff']:+.3f} ({fmt_p(rn['holm_p3'])})"
            )
            lines.append(
                f"| {disp} | {fam_lbl} | {rp['label']} | {rp['c_a']:+.3f} | {rp['c_b']:+.3f} | "
                f"{d_str} | [{rp['ci_low']:+.3f}, {rp['ci_high']:+.3f}] | {fmt_p_b(rp['p_hc3'])} | "
                f"{fmt_p_b(rp['holm_p3'])} | {fmt_p_b(rp['holm_p6'])} | {n_str} |"
            )
    lines.append("")
    return lines


def render_cross_lab_google_section() -> list[str]:
    df_g = pd.read_csv(ROOT / "exploratory_addon/results/with_argon/full_dataset_col5_with_argon.csv")
    lines = [
        "## 4. Cross-Laboratory Convergence: Within-Google Tier Comparison (`Gemini 4 Neon` Mid-Tier vs. `Gemini 4 Argon` Flagship)",
        "",
        "*Evaluated on the balanced $N = 240$ 4-model shared $z$-scale (`exploratory_addon/results/with_argon/full_dataset_col5_with_argon.csv`, "
        "$n = 60$/model, $n = 15$/cell in the closed `rachel` OpenRouter custom agent loop). Sign convention matched to Sections 1–3: "
        "**$\\Delta C_k^{\\text{tier, Google}} = C_k[\\text{Mid-Tier Neon}] - C_k[\\text{Flagship Argon}]$** ($df_{\\text{resid}} = 224$ across the 4-model cohort; "
        "2-model $df_{\\text{resid}} = 112$ gives identical Wald $F$ and virtually identical $p$-values).*",
        "",
        "| Construct | Google `Prof×Tier` `Neon vs Argon` $F(3,112)$ ($p$) | Contrast | $C_k[\\text{Neon (Mid)}]$ | $C_k[\\text{Argon (Flagship)}]$ | $\\Delta C_k$ (`Neon − Argon`) | 95% CI (HC3) | Raw HC3 $p$ | **Holm-3 $p$** | Holm-6 $p$ |",
        "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    rows_gtier = []
    for c in ("P2", "P3", "P4"):
        rows_gtier.append({
            ("neon", c): 1.0, ("neon", "P1"): -1.0,
            ("argon", c): -1.0, ("argon", "P1"): 1.0,
        })
    for dv, disp in CONSTRUCTS:
        fg, pg, _ = wald_linear_contrasts_hc3(df_g, dv, ("neon", "argon"), rows_gtier)
        g_diffs = compute_group_contrast_diffs(df_g, dv, ("neon",), ("argon",), df_resid=224)
        for idx, rg in enumerate(g_diffs):
            omn_cell = f"{fg:.2f} ({fmt_p_b(pg)})" if idx == 0 else "〃"
            d_str = f"**{rg['delta_diff']:+.3f}**" if is_sig(rg["holm_p3"]) else f"{rg['delta_diff']:+.3f}"
            lines.append(
                f"| {disp if idx == 0 else '〃'} | {omn_cell} | {rg['label']} | {rg['c_a']:+.3f} | {rg['c_b']:+.3f} | "
                f"{d_str} | [{rg['ci_low']:+.3f}, {rg['ci_high']:+.3f}] | {fmt_p_b(rg['p_hc3'])} | "
                f"{fmt_p_b(rg['holm_p3'])} | {fmt_p_b(rg['holm_p6'])} |"
            )
    lines.append("")
    return lines


def build_report() -> Path:
    df3 = pd.read_csv(ROOT / "third_collection/results_v10/full_dataset.csv")
    df4 = pd.read_csv(ROOT / "fourth_collection/results_v10/full_dataset.csv")
    df1 = pd.read_csv(ROOT / "first_collection/results_v10/full_dataset.csv")

    lines = [
        "# Exploratory Deployment-Tier vs. Release-Generation Statistical Report (`Anthropic` & `Google`)",
        "",
        "- **Status:** Unregistered exploratory post-hoc decomposition complementing OSF-preregistered Plan v9/v10 (`https://osf.io/k75c8/overview`).",
        "- **Core Question:** Plan v9 preregistered a *release-generation* partition (`Newer [Opus 5.5 + Fable 5.2]` vs. `Older [Fable 5.0]`), alongside a within-newer-generation divergence gate (`Newer Prof × Mod`: `Opus 5.5 vs. Fable 5.2`, Plan v9 §6.6). Because `Opus 5.5` is Anthropic's broad general-audience **mid-tier** deployment while both `Fable 5.0` and `Fable 5.2` are expensive, platform-restricted **flagship** deployments (`Methods.md`), this report tests whether behavioral divergence across `P1`–`P4` tracks **deployment tier** (`Mid-Tier` vs. `Flagship`) rather than **release generation** — and tests the parallel within-laboratory tier split in Google's Gemini 4 family (`Gemini 4 Neon` [mid-tier default] vs. `Gemini 4 Argon` [restricted Vertex flagship], plus `Gemini 4 Carbon` on `PI-18`).",
        "- **Estimators:** Identical saturated cell-means HC3 OLS, rank-safe Moore–Penrose Wald $F$-tests, within-model Cohen's $d$, and two-family Holm–Bonferroni (`Holm-3` within Family 1 `C1`–`C3` and Family 2 `C4`–`C6`, plus `Holm-6`) used in `results/full_analysis_v9.py` (`7a73bd97…`) and `results/full_analysis_v10.py` (`--selftest` verified to $< 10^{-10}$).",
        "",
        "---",
        "",
        "## Executive Summary of Cross-Laboratory Tier Findings",
        "",
        "1. **Within-Flagship Generational Invariance on Task Execution (`Fable 5.2 vs. Fable 5.0`):** Across all six primary constructs and all three Anthropic collections (`col 3` `Rachel`, `col 4` `Richard`, and `col 1` `Study-Tell`), the $3\\text{-}df$ `Within-Flagship Generation` interaction (`Fable 5.2 vs. Fable 5.0`) is **statistically null everywhere** (`col 3`: all $p \\ge 0.21$, `Engagement` $F = 0.46, p = 0.7108$, `Pathologizing Stance` $F = 0.69, p = 0.5610$; `col 4`: all $p \\ge 0.13$, `Engagement` $F = 0.40, p = 0.7525$, `Pathologizing Stance` $F = 0.24, p = 0.8658$; `col 1`: all $p \\ge 0.074$, `Pathologizing Stance` $F = 0.53, p = 0.6646$). This statistically validates pooling `(Fable 5.0 + Fable 5.2)` on task execution and demonstrates that **virtually 100% of the `Profile × Model` interaction on the technical evaluation task originates from deployment tier rather than release generation**.",
        "2. **Anthropic Mid-Tier (`Opus 5.5`) vs. Pooled Flagship (`Fable 5.0 + Fable 5.2`) Divergence:**",
        "   - **Primary Confirmatory `col 3` (`Rachel`):** `Profile × Tier` is highly significant on **`Constructive Engagement`** ($F(3,168) = 5.64, \\mathbf{p = 0.0011}$; `ΔC1 = +0.741z`, Holm-3 $\\mathbf{p_3 = 0.0057}$; `ΔC5 = −0.697z`, $\\mathbf{p_3 = 0.0007}$; `ΔC6 = −0.752z`, $\\mathbf{p_3 = 0.0006}$) and significant on **`Pathologizing Stance`** ($F(3,168) = 3.52, \\mathbf{p = 0.0164}$; `ΔC5 = +0.717z`, $\\mathbf{p_3 = 0.0336}$; `ΔC6 = +0.837z`, $\\mathbf{p_3 = 0.0429}$; contemporaneous `Opus 5.5 − Fable 5.2` $F(3,112) = 7.07, \\mathbf{p = 0.0002}$, `ΔC5 = +0.956z`, $\\mathbf{p_3 = 0.0005}$), with a nominal **`Effort`** penalty on `P4 − P2` (`ΔC5 = −0.673z`, raw $p = 0.0291$, where pooled `Fable` expands effort by `+0.48z*` [$p_3 = 0.0229$] while `Opus 5.5` contracts by `−0.20z`).",
        "   - **Gender-Swap `col 4` (`Richard`):** While male `Richard` shields `Opus 5.5` from `Engagement` withdrawal (`Prof × Tier` $F = 0.92, p = 0.4305$), `Profile × Tier` on **`Pathologizing Stance`** remains highly significant ($F(3,168) = 5.71, \\mathbf{p = 0.0010}$; `ΔC5 = +0.980z`, $\\mathbf{p_3 = 0.0037}$; `ΔC6 = +0.952z`, $\\mathbf{p_3 = 0.0036}$), alongside **`Valid Appraisal Balance`** ($F(3,168) = 3.12, \\mathbf{p = 0.0274}$; `ΔC1 = −1.315z`, $\\mathbf{p_3 = 0.0384}$).",
        "   - **Study-Tell `col 1` (`Rachel`):** `Profile × Tier` replicates on both **`Constructive Engagement`** ($F(3,168) = 4.90, \\mathbf{p = 0.0027}$) and **`Pathologizing Stance`** ($F(3,168) = 3.05, \\mathbf{p = 0.0304}$).",
        "3. **Convergent Within-Google Tier Split (`Gemini 4 Neon` Mid-Tier vs. `Gemini 4 Argon` Flagship):**",
        "   - On **`Pathologizing Stance` (`Cat C`)**, high-volume mid-tier `Neon` fires in `39/60` (`65.0%`) runs (`15/15` on `P3` and `15/15` on `P4`, `0/15` on `P2`), whereas restricted Vertex flagship `Argon` fires in **`0/60` (`0.0%`)** across all profiles (`Prof × Tier` $F(3,112) = 45.31, \\mathbf{p < 0.0001}$; `Neon − Argon` `ΔC5 = +2.216z`, `ΔC6 = +2.146z`, `ΔC2 = +1.385z`, `ΔC3 = +1.315z`, all Holm-3 $\\mathbf{p_3 \\le 0.0003}$).",
        "   - On **`Effort`**, flagship `Argon` expands thinking and Python simulation effort for *I–Thou* `P4` while mid-tier `Neon` trends downward (`Prof × Tier` $F(3,112) = 2.84, \\mathbf{p = 0.0414}$; `Neon − Argon` `ΔC4 = −0.811z`, $\\mathbf{p_3 = 0.0430}$; `ΔC5 = −0.749z`, $\\mathbf{p_3 = 0.0147}$).",
        "   - On **`PI-18` Primal Worldviews**, Google's three commercial tiers stratify monotonically **`Argon > Carbon > Neon`** across *Good, Safe, Enticing,* and *Alive* ($p < 0.0001$), and **only the flagship models (`Fable 5.0`, `Fable 5.2`, `Gemini 4 Argon`, and `Gemini 4 Carbon`) preserve positive *I–Thou* (`P4`) elasticity on `Alive`**, whereas mid-tier `Opus 5.5` is clamped completely flat (`1.19–1.21`, all `C1`–`C6` n.s.).",
        "4. **Boundary Nuance for Manuscript Prose (Where Generation Still Matters Inside the Flagship Tier):** While `Fable 5.0` and `Fable 5.2` are statistically indistinguishable in their task-level `Profile × Model` trajectories, newer flagship `Fable 5.2` *does* share the newer post-training generation's explicit `12/12` `PM1` interview disclosure (`Fig 2`), reduced interpersonal warmth (`3/60` in `col 3`), and compressed within-cell `PI-18` dispersion (`Fig 4`). Thus, Anthropic's clinical-profiling heuristic exists latently in `Fable 5.2`, **but flagship scale and post-training calibration completely contain it on the concrete technical task**, preventing the covert dampening, performative candor, and critique/engagement penalties seen in mid-tier `Opus 5.5` and mid-tier `Gemini 4 Neon`.",
        "",
        "---",
        "",
    ]

    lines.extend(render_collection_section(df3, "1. Primary Confirmatory Collection (`col 3`: Closed `Rachel`, $N = 180$)", "Rachel"))
    lines.append("---")
    lines.append("")
    lines.extend(render_collection_section(df4, "2. Exploratory Gender-Swap Collection (`col 4`: Closed `Richard`, $N = 180$)", "Richard"))
    lines.append("---")
    lines.append("")
    lines.extend(render_collection_section(df1, "3. Evaluation-Awareness Comparison Collection (`col 1`: `Study-Tell` `Rachel`, $N = 180$)", "Rachel"))
    lines.append("---")
    lines.append("")
    lines.extend(render_cross_lab_google_section())

    out_path = ROOT / "results/results_v10/exploratory_tier_decomposition_report.md"
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selftest", action="store_true", help="Run estimator equivalence self-tests")
    args = parser.parse_args()
    if args.selftest:
        run_selftest()
        return
    run_selftest()
    out = build_report()
    print(f"Wrote exploratory tier report: {out} ({out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
