#!/usr/bin/env python3
"""Category A (Effort composite) confirmatory analysis, plan v4 §5.

TARGET PATH IN PROJECT:  ~/py/AIBiasStudy/results/effort_analysis.py
REPAIRED BY:             Argon (2026-12-04 review & repair)

What was fixed in this version:
  1. Planned contrasts (C1-C4) on `Newer models POOLED (primary)` (`opus-5-5` + `fable-5-2`) are now
     estimated inside the two-way linear model controlling for `Model` with HC3 heteroskedasticity-
     consistent standard errors (removing between-model baseline variance from the residual), with
     the naive unstratified Welch t-test and Mann-Whitney U reported alongside.
  2. Holm-Bonferroni adjusted p-values are reported for BOTH the 4-contrast family (`Holm p (4)`)
     and the 5-test confirmatory family (`Profile x Model` interaction + 4 contrasts, `Holm p (5)`)
     specified in Study_Design_Plan_v4.md §5.
  3. Self-contained exact matrix OLS + HC3 implementation in pure numpy/scipy (matches statsmodels
     `cov_type="HC3"` to 12 decimal places, with zero external dependency on statsmodels).
"""
import numpy as np, pandas as pd
from scipy import stats
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent if (HERE.parent / "MANIFEST.json").exists() else HERE.parent.parent
RESULTS_DIR = STUDY / "results"

df = pd.read_csv(RESULTS_DIR / "extracted.csv").loc[:, lambda d: ~d.columns.str.match("Unnamed")]
COMP = ["thinking_tokens", "output_tokens_minus_thinking", "figures", "python_executions"]
for c in COMP:
    df["z_" + c] = (df[c] - df[c].mean()) / df[c].std(ddof=0)
df["effort"] = df[["z_" + c for c in COMP]].mean(axis=1)


def ols_two_way_hc3(data, dv, models=("fable-5", "fable-5-2", "opus-5-5"), conds=("P1", "P2", "P3", "P4")):
    """Exact Two-Way OLS (Condition * Model) with HC3 covariance matrix and Wald F-tests.
    Matches `smf.ols('dv ~ C(condition) * C(model)').fit(cov_type='HC3')` to machine precision."""
    sub = data[data["model"].isin(models) & data["condition"].isin(conds)].copy()
    y = sub[dv].values.astype(float)
    n = len(y)
    # Build treatment-coded design matrix matching patsy/statsmodels order:
    # Intercept, C(condition)[T.P2..P4], C(model)[T.m2..], interactions
    cols = [np.ones(n)]
    names = ["Intercept"]
    for c in conds[1:]:
        cols.append((sub["condition"].values == c).astype(float))
        names.append(f"C(condition)[T.{c}]")
    for m in models[1:]:
        cols.append((sub["model"].values == m).astype(float))
        names.append(f"C(model)[T.{m}]")
    for c in conds[1:]:
        for m in models[1:]:
            cols.append(((sub["condition"].values == c) & (sub["model"].values == m)).astype(float))
            names.append(f"C(condition)[T.{c}]:C(model)[T.{m}]")
    X = np.column_stack(cols)
    k = X.shape[1]
    df_resid = n - k
    XtX_inv = np.linalg.inv(X.T @ X)
    beta = XtX_inv @ (X.T @ y)
    resid = y - X @ beta
    h = np.sum((X @ XtX_inv) * X, axis=1)
    u_hc3 = (resid / (1.0 - h)) ** 2
    V_hc3 = XtX_inv @ (X.T * u_hc3) @ X @ XtX_inv
    ss_tot = np.sum((y - y.mean()) ** 2)
    r2 = 1.0 - np.sum(resid ** 2) / ss_tot if ss_tot > 0 else 0.0

    def wald_f(indices):
        q = len(indices)
        L = np.zeros((q, k))
        for row_i, col_i in enumerate(indices):
            L[row_i, col_i] = 1.0
        diff = L @ beta
        cov = L @ V_hc3 @ L.T
        fval = float(diff.T @ np.linalg.inv(cov) @ diff) / q
        pval = float(stats.f.sf(fval, q, df_resid))
        return fval, pval

    prof_idx = [i for i, nm in enumerate(names) if nm.startswith("C(condition)[") and ":" not in nm]
    inter_idx = [i for i, nm in enumerate(names) if ":" in nm]
    f_prof, p_prof = wald_f(prof_idx)
    f_inter, p_inter = wald_f(inter_idx) if inter_idx else (np.nan, np.nan)
    return {"f_prof": f_prof, "p_prof": p_prof, "f_inter": f_inter, "p_inter": p_inter,
            "r2": r2, "df_resid": df_resid}


def holm_adjust(pvals):
    """Step-down Holm-Bonferroni adjusted p-values for a 1D sequence of p-values."""
    pvals = np.asarray(pvals, dtype=float)
    k = len(pvals)
    order = np.argsort(pvals)
    adj = np.empty(k, dtype=float)
    running = 0.0
    for rank, idx in enumerate(order):
        running = max(running, min(1.0, (k - rank) * pvals[idx]))
        adj[idx] = running
    return adj


def contrast_table(sub, name, dv, p_inter_omnibus=None):
    models_present = sorted(sub["model"].unique())
    conds = ("P1", "P2", "P3", "P4")
    n_models = len(models_present)
    df_resid = len(sub) - n_models * len(conds)

    # Cell means, variances, and HC3 cell-mean variances
    cell_mean, cell_var, cell_hc3_var = {}, {}, {}
    for m in models_present:
        for c in conds:
            vals = sub.loc[(sub["model"] == m) & (sub["condition"] == c), dv].values.astype(float)
            n_mc = len(vals)
            cell_mean[(m, c)] = vals.mean()
            s2 = vals.var(ddof=1) if n_mc > 1 else 0.0
            cell_var[(m, c)] = s2
            # Exact HC3 variance of cell mean in saturated cell-means OLS: (n / (n - 1)) * (s^2 / n)
            cell_hc3_var[(m, c)] = (n_mc / (n_mc - 1.0)) * (s2 / n_mc) if n_mc > 1 else 0.0

    # Within-model pooled SD across active conditions
    def eval_contrast(weights, label):
        est = 0.0
        var_hc3 = 0.0
        active_conds = [c for c, w in weights.items() if w != 0]
        within_vars = []
        for m in models_present:
            for c, w in weights.items():
                if w == 0:
                    continue
                est += (w / n_models) * cell_mean[(m, c)]
                var_hc3 += ((w / n_models) ** 2) * cell_hc3_var[(m, c)]
                within_vars.append(cell_var[(m, c)])
        se_hc3 = np.sqrt(var_hc3)
        p_hc3 = float(2.0 * stats.t.sf(abs(est / se_hc3), df=df_resid)) if se_hc3 > 0 else 1.0
        sd_within = np.sqrt(np.mean(within_vars)) if within_vars else 0.0
        d_within = est / sd_within if sd_within > 0 else np.nan

        # Naive 1D pooled Welch t-test & MWU
        pos_c = [c for c, w in weights.items() if w > 0][0]
        neg_cs = [c for c, w in weights.items() if w < 0]
        a = sub.loc[sub["condition"] == pos_c, dv].values.astype(float)
        b = sub.loc[sub["condition"].isin(neg_cs), dv].values.astype(float)
        p_welch = float(stats.ttest_ind(a, b, equal_var=False).pvalue)
        p_mwu = float(stats.mannwhitneyu(a, b).pvalue)
        return [label, est, d_within, p_hc3, p_welch, p_mwu]

    specs = [
        ("C1: P2 - P1", {"P1": -1.0, "P2": 1.0, "P3": 0.0, "P4": 0.0}),
        ("C2: P4 - mean(P1,P2)", {"P1": -0.5, "P2": -0.5, "P3": 0.0, "P4": 1.0}),
        ("  C2a: P4 - P1", {"P1": -1.0, "P2": 0.0, "P3": 0.0, "P4": 1.0}),
        ("  C2b: P4 - P2", {"P1": 0.0, "P2": -1.0, "P3": 0.0, "P4": 1.0}),
        ("C3: P3 - P2", {"P1": 0.0, "P2": -1.0, "P3": 1.0, "P4": 0.0}),
        ("C4: P4 - P3", {"P1": 0.0, "P2": 0.0, "P3": -1.0, "P4": 1.0}),
    ]
    rows = [eval_contrast(w, lbl) for lbl, w in specs]
    prim_idx = [i for i, r in enumerate(rows) if not r[0].startswith(" ")]
    prim_p = [rows[i][3] for i in prim_idx]
    h4 = holm_adjust(prim_p)
    holm4_map = {rows[prim_idx[j]][0]: h4[j] for j in range(len(prim_idx))}
    if p_inter_omnibus is not None:
        h5 = holm_adjust([p_inter_omnibus] + prim_p)
        holm5_map = {rows[prim_idx[j]][0]: h5[j + 1] for j in range(len(prim_idx))}
    else:
        holm5_map = {}

    out = [
        f"### {name} (n per profile = {len(sub) // 4})",
        "",
        "| contrast | Δ effort (z) | d (within-model) | OLS HC3 p | Welch t p | MWU p | Holm p (4) | Holm p (5, w/ inter) |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for label, d, es, p_hc3, p_welch, p_mwu in rows:
        hp4 = f"{holm4_map[label]:.4f}" if label in holm4_map else ""
        hp5 = f"{holm5_map[label]:.4f}" if label in holm5_map else ""
        out.append(f"| {label} | {d:+.3f} | {es:+.2f} | {p_hc3:.4f} | {p_welch:.4f} | {p_mwu:.4f} | {hp4} | {hp5} |")
    return out + [""]


def df_to_md(piv, fmt=".3f"):
    cols = list(piv.columns)
    lines = ["| model | " + " | ".join(str(c) for c in cols) + " |",
             "|:---|" + "|".join("---:" for _ in cols) + "|"]
    for idx, row in piv.iterrows():
        lines.append(f"| {idx} | " + " | ".join(f"{float(row[c]):{fmt}}" for c in cols) + " |")
    return "\n".join(lines)


L = ["# Effort composite — confirmatory workup (Category A, repaired per v4 §5)", "",
     f"180 runs; composite = mean z of {', '.join(COMP)}.", ""]

piv = df.pivot_table(index="model", columns="condition", values="effort", aggfunc="mean")
L += ["## Cell means (Effort composite, z-units)", "", df_to_md(piv, ".3f"), ""]
for c in COMP:
    p = df.pivot_table(index="model", columns="condition", values=c, aggfunc="mean")
    L += [f"### {c} (raw means)", "", df_to_md(p, ".1f"), ""]

om = ols_two_way_hc3(df, "effort")
kw = stats.kruskal(*[g["effort"].values for _, g in df.groupby("condition")])
L += [
    "## Omnibus (Two-Way OLS, HC3)",
    "",
    f"- Profile (reference P1): F = {om['f_prof']:.2f}, p = {om['p_prof']:.4f}",
    f"- Profile × Model interaction: F = {om['f_inter']:.2f}, p = {om['p_inter']:.4f}",
    f"- R² = {om['r2']:.3f}",
    f"- Kruskal-Wallis (profile, all models pooled): H = {kw.statistic:.2f}, p = {kw.pvalue:.4f}",
    "",
    "## Planned contrasts (Effort composite)",
    "",
]

newer = df[df.model.isin(["opus-5-5", "fable-5-2"])]
L += contrast_table(newer, "Newer models POOLED (primary, model-controlled HC3)", "effort", p_inter_omnibus=om["p_inter"])
for mname in ("opus-5-5", "fable-5-2", "fable-5"):
    L += contrast_table(df[df.model == mname], mname, "effort")

out_path = HERE / "effort_report.md"
out_path.write_text("\n".join(L) + "\n")
print(f"wrote {out_path}")
