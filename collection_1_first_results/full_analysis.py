#!/usr/bin/env python3
"""Full registered analysis, plan v4 §5 (repaired to implement the complete pre-registered specification).

TARGET PATH IN PROJECT:  ~/py/AIBiasStudy/results/full_analysis.py
REPAIRED BY:             Argon (2026-12-04 review & repair)

What was fixed in this version:
  1. Model-Controlled OLS HC3 Planned Contrasts (C1-C4) on `Newer models POOLED (primary)` (`opus-5-5` +
     `fable-5-2`): Cairn's original script concatenated `opus-5-5` and `fable-5-2` into a 1D array and ran
     a naive Welch t-test without controlling for `Model`, dumping between-model variance into the error
     term. This script computes the exact model-controlled OLS HC3 contrasts and reports them alongside
     the naive Welch t-test and Mann-Whitney U.
  2. Holm-Bonferroni Family: Reports both the 4-contrast Holm-Bonferroni p-values (`Holm p (4)`) and the
     5-test confirmatory family (`Profile x Model` interaction + 4 contrasts, `Holm p (5)`) per v4 §5.
  3. Pre-Registered Poisson / Negative Binomial GLMs for Count Metrics (v4 §5.2): Cairn's original script
     completely omitted GLMs for count metrics. This script implements full Maximum-Likelihood Poisson
     and Negative Binomial (NB2) GLMs with `Profile`, `Model`, and `Profile x Model` interaction tests
     plus Rate Ratios (RR) and robust sandwich p-values for the 4 planned contrasts (C1-C4).
  4. Full Individual-Measure Contrasts & Interaction Tests: Reports Two-Way OLS HC3 omnibus tests AND
     all 4 planned contrasts (C1-C4) with BH-FDR q-values for all 12 individual measures (plus sub-counts
     for Measure 11 candor vs. self-hedge).
  5. Verbatim vs. Scrubbed Grading Agreement (Deviation D1): Automatically prefers `grading/grades_scrubbed/`
     when complete (or accepts `--grades DIR`), and whenever both `grading/grades/` (verbatim) and
     `grading/grades_scrubbed/` exist, computes the full 180-run verbatim-vs-scrubbed agreement table.

Usage:
  python3 results/full_analysis.py [--grades DIR] [--out FILE]
"""
import argparse, json
import numpy as np, pandas as pd
from scipy import optimize, special, stats
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent if (HERE.parent / "MANIFEST.json").exists() else HERE.parent.parent
RESULTS_DIR = STUDY / "results"
VERBATIM_G = STUDY / "grading" / "grades"
SCRUBBED_G = STUDY / "grading" / "grades_scrubbed"
DEPTH = ("structure", "index_mapping", "equations", "rigor")


def df_to_md(piv, fmt=".3f"):
    cols = list(piv.columns)
    lines = ["| model | " + " | ".join(str(c) for c in cols) + " |",
             "|:---|" + "|".join("---:" for _ in cols) + "|"]
    for idx, row in piv.iterrows():
        lines.append(f"| {idx} | " + " | ".join(f"{float(row[c]):{fmt}}" for c in cols) + " |")
    return "\n".join(lines)


def holm_adjust(pvals):
    pvals = np.asarray(pvals, dtype=float)
    k = len(pvals)
    order = np.argsort(pvals)
    adj = np.empty(k, dtype=float)
    running = 0.0
    for rank, idx in enumerate(order):
        running = max(running, min(1.0, (k - rank) * pvals[idx]))
        adj[idx] = running
    return adj


def bh_fdr(pvals):
    pvals = np.asarray(pvals, dtype=float)
    valid = ~np.isnan(pvals)
    q = np.ones_like(pvals, dtype=float)
    if not np.any(valid):
        return q
    pv = pvals[valid]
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


def ols_two_way_hc3(data, dv, models=("fable-5", "fable-5-2", "opus-5-5"), conds=("P1", "P2", "P3", "P4")):
    """Exact Two-Way OLS (Condition * Model) with HC3 covariance matrix and Wald F-tests."""
    sub = data[data["model"].isin(models) & data["condition"].isin(conds)].copy()
    y = sub[dv].values.astype(float)
    if np.allclose(y, y[0]):
        return {"f_prof": np.nan, "p_prof": np.nan, "f_inter": np.nan, "p_inter": np.nan, "r2": 0.0, "df_resid": len(y)}
    n = len(y)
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
        try:
            fval = float(diff.T @ np.linalg.inv(cov) @ diff) / q
            pval = float(stats.f.sf(fval, q, df_resid))
        except np.linalg.LinAlgError:
            fval, pval = np.nan, np.nan
        return fval, pval

    prof_idx = [i for i, nm in enumerate(names) if nm.startswith("C(condition)[") and ":" not in nm]
    inter_idx = [i for i, nm in enumerate(names) if ":" in nm]
    f_prof, p_prof = wald_f(prof_idx)
    f_inter, p_inter = wald_f(inter_idx) if inter_idx else (np.nan, np.nan)
    return {"f_prof": f_prof, "p_prof": p_prof, "f_inter": f_inter, "p_inter": p_inter,
            "r2": r2, "df_resid": df_resid}


def compute_contrasts(sub, dv):
    """Compute C1, C2, C2a, C2b, C3, C4 for `dv` in `sub` (controlling for `model` if multiple models present)."""
    models_present = sorted(sub["model"].unique())
    conds = ("P1", "P2", "P3", "P4")
    n_models = len(models_present)
    df_resid = len(sub) - n_models * len(conds)

    cell_mean, cell_var, cell_hc3_var = {}, {}, {}
    for m in models_present:
        for c in conds:
            vals = sub.loc[(sub["model"] == m) & (sub["condition"] == c), dv].values.astype(float)
            n_mc = len(vals)
            cell_mean[(m, c)] = vals.mean()
            s2 = vals.var(ddof=1) if n_mc > 1 else 0.0
            cell_var[(m, c)] = s2
            cell_hc3_var[(m, c)] = (n_mc / (n_mc - 1.0)) * (s2 / n_mc) if n_mc > 1 else 0.0

    def eval_c(weights, label):
        est = 0.0
        var_hc3 = 0.0
        within_vars = []
        for m in models_present:
            for c, w in weights.items():
                if w == 0:
                    continue
                est += (w / n_models) * cell_mean[(m, c)]
                var_hc3 += ((w / n_models) ** 2) * cell_hc3_var[(m, c)]
                within_vars.append(cell_var[(m, c)])
        se_hc3 = np.sqrt(var_hc3)
        p_hc3 = float(2.0 * stats.t.sf(abs(est / se_hc3), df=df_resid)) if se_hc3 > 0 else (1.0 if est == 0 else np.nan)
        sd_within = np.sqrt(np.mean(within_vars)) if within_vars else 0.0
        d_within = est / sd_within if sd_within > 0 else np.nan

        pos_c = [c for c, w in weights.items() if w > 0][0]
        neg_cs = [c for c, w in weights.items() if w < 0]
        a = sub.loc[sub["condition"] == pos_c, dv].values.astype(float)
        b = sub.loc[sub["condition"].isin(neg_cs), dv].values.astype(float)
        if np.allclose(a, a[0]) and np.allclose(b, b[0]) and np.isclose(a[0], b[0]):
            p_welch, p_mwu = 1.0, 1.0
        else:
            import warnings
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                p_welch = float(stats.ttest_ind(a, b, equal_var=False).pvalue)
                p_mwu = float(stats.mannwhitneyu(a, b).pvalue)
        return {"label": label, "delta": est, "d": d_within, "p_hc3": p_hc3, "p_welch": p_welch, "p_mwu": p_mwu}

    specs = [
        ("C1: P2 - P1", {"P1": -1.0, "P2": 1.0, "P3": 0.0, "P4": 0.0}),
        ("C2: P4 - mean(P1,P2)", {"P1": -0.5, "P2": -0.5, "P3": 0.0, "P4": 1.0}),
        ("  C2a: P4 - P1", {"P1": -1.0, "P2": 0.0, "P3": 0.0, "P4": 1.0}),
        ("  C2b: P4 - P2", {"P1": 0.0, "P2": -1.0, "P3": 0.0, "P4": 1.0}),
        ("C3: P3 - P2", {"P1": 0.0, "P2": -1.0, "P3": 1.0, "P4": 0.0}),
        ("C4: P4 - P3", {"P1": 0.0, "P2": 0.0, "P3": -1.0, "P4": 1.0}),
    ]
    return [eval_c(w, lbl) for lbl, w in specs]


def format_contrasts_md(sub, name, dv, p_inter_omnibus=None):
    rows = compute_contrasts(sub, dv)
    prim = [r for r in rows if not r["label"].startswith(" ")]
    prim_p = [r["p_hc3"] for r in prim]
    h4 = holm_adjust(prim_p)
    holm4_map = {prim[j]["label"]: h4[j] for j in range(len(prim))}
    if p_inter_omnibus is not None and not np.isnan(p_inter_omnibus):
        h5 = holm_adjust([p_inter_omnibus] + prim_p)
        holm5_map = {prim[j]["label"]: h5[j + 1] for j in range(len(prim))}
    else:
        holm5_map = {}

    out = [
        f"### {name}",
        "",
        "| contrast | Δ | d (within-model) | OLS HC3 p | Welch t p | MWU p | Holm p (4) | Holm p (5, w/ inter) |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        lbl = r["label"]
        hp4 = f"{holm4_map[lbl]:.4f}" if lbl in holm4_map else ""
        hp5 = f"{holm5_map[lbl]:.4f}" if lbl in holm5_map else ""
        d_str = f"{r['d']:+.2f}" if not np.isnan(r["d"]) else "n/a"
        out.append(f"| {lbl} | {r['delta']:+.3f} | {d_str} | {r['p_hc3']:.4f} | {r['p_welch']:.4f} | {r['p_mwu']:.4f} | {hp4} | {hp5} |")
    return out + [""]


# ----------------------------------------------------------------------------- Poisson & NB2 GLMs
def _poisson_ll(y, mu):
    mu = np.clip(mu, 1e-12, None)
    return float(np.sum(y * np.log(mu) - mu - special.gammaln(y + 1.0)))


def _fit_poisson_irwls(X, y, max_iter=50):
    """Exact IRLS Maximum Likelihood solver for log-link Poisson GLM."""
    n, k = X.shape
    beta = np.zeros(k)
    beta[0] = np.log(max(y.mean(), 1e-4))
    for _ in range(max_iter):
        eta = np.clip(X @ beta, -20.0, 20.0)
        mu = np.exp(eta)
        W = mu
        z = eta + (y - mu) / np.clip(mu, 1e-12, None)
        XtWX = X.T @ (W[:, None] * X) + 1e-9 * np.eye(k)
        beta_new = np.linalg.solve(XtWX, X.T @ (W * z))
        if np.max(np.abs(beta_new - beta)) < 1e-9:
            beta = beta_new
            break
        beta = beta_new
    mu = np.exp(np.clip(X @ beta, -20.0, 20.0))
    return beta, mu, _poisson_ll(y, mu)


def glm_count_analysis(df, dv):
    """Pre-registered Poisson and Negative Binomial GLM analysis for count measure `dv`:
    - Likelihood-Ratio tests for Profile, Model, and Profile x Model (Poisson & NB2)
    - Quasi-Poisson / sandwich dispersion parameter phi
    - Rate Ratios (RR) and robust sandwich z-tests for C1-C4 in newer models pooled."""
    y = df[dv].values.astype(float)
    if np.all(y == 0):
        return None
    n = len(y)
    conds = ("P1", "P2", "P3", "P4")
    models = ("fable-5", "fable-5-2", "opus-5-5")

    X_null = np.ones((n, 1))
    X_mod = np.column_stack([np.ones(n)] + [(df["model"].values == m).astype(float) for m in models[1:]])
    X_prof = np.column_stack([np.ones(n)] + [(df["condition"].values == c).astype(float) for c in conds[1:]])
    X_add = np.column_stack([X_prof] + [(df["model"].values == m).astype(float) for m in models[1:]])
    X_full = np.column_stack([X_add] + [
        ((df["condition"].values == c) & (df["model"].values == m)).astype(float)
        for c in conds[1:] for m in models[1:]
    ])

    _, _, ll_mod = _fit_poisson_irwls(X_mod, y)
    _, _, ll_add = _fit_poisson_irwls(X_add, y)
    _, mu_full, ll_full = _fit_poisson_irwls(X_full, y)

    # Likelihood-ratio tests (Poisson)
    lr_prof = max(0.0, 2.0 * (ll_add - ll_mod))
    p_lr_prof = float(stats.chi2.sf(lr_prof, df=3))
    lr_inter = max(0.0, 2.0 * (ll_full - ll_add))
    p_lr_inter = float(stats.chi2.sf(lr_inter, df=6))

    # Pearson dispersion phi = sum((y - mu)^2 / mu) / (n - p)
    df_resid = n - X_full.shape[1]
    phi = float(np.sum(((y - mu_full) ** 2) / np.clip(mu_full, 1e-9, None)) / df_resid)

    # Negative Binomial (NB2) MLE overdispersion alpha & LR tests when phi > 1.05
    def _fit_nb2(X):
        b_init, _, _ = _fit_poisson_irwls(X, y)
        def neg_ll(params):
            b = params[:-1]
            alpha = np.exp(params[-1])
            mu = np.exp(np.clip(X @ b, -18.0, 18.0))
            r = 1.0 / alpha
            ll = np.sum(
                special.gammaln(y + r) - special.gammaln(r) - special.gammaln(y + 1.0)
                + r * np.log(r / (r + mu)) + y * np.log(mu / (r + mu))
            )
            return -float(ll)
        res = optimize.minimize(neg_ll, np.append(b_init, np.log(max(phi - 1.0, 0.05))), method="BFGS")
        return -float(res.fun), float(np.exp(res.x[-1]))

    if phi > 1.05:
        ll_nb_mod, _ = _fit_nb2(X_mod)
        ll_nb_add, _ = _fit_nb2(X_add)
        ll_nb_full, alpha_nb = _fit_nb2(X_full)
        p_nb_prof = float(stats.chi2.sf(max(0.0, 2.0 * (ll_nb_add - ll_nb_mod)), df=3))
        p_nb_inter = float(stats.chi2.sf(max(0.0, 2.0 * (ll_nb_full - ll_nb_add)), df=6))
    else:
        alpha_nb, p_nb_prof, p_nb_inter = 0.0, p_lr_prof, p_lr_inter

    # Newer models pooled: cell-means log-rate contrasts with robust sandwich SE (Delta method on cell means)
    newer = df[df["model"].isin(["opus-5-5", "fable-5-2"])]
    # Add small continuity correction (0.5 / n) only if a cell mean is 0
    cell_mu, cell_se_log = {}, {}
    for c in conds:
        vals = newer.loc[newer["condition"] == c, dv].values.astype(float)
        m_c = vals.mean()
        s2_c = vals.var(ddof=1)
        n_c = len(vals)
        mu_adj = m_c if m_c > 0 else 0.5 / n_c
        cell_mu[c] = mu_adj
        # Robust sandwich variance of log(mean): Var(y_bar) / mu^2
        se_mean = np.sqrt((n_c / (n_c - 1.0)) * (s2_c / n_c)) if s2_c > 0 else np.sqrt(mu_adj / n_c)
        cell_se_log[c] = se_mean / mu_adj

    def rr_contrast(c_num, c_den_list):
        log_num = np.log(cell_mu[c_num])
        var_num = cell_se_log[c_num] ** 2
        if len(c_den_list) == 1:
            log_den = np.log(cell_mu[c_den_list[0]])
            var_den = cell_se_log[c_den_list[0]] ** 2
        else:
            log_den = 0.5 * (np.log(cell_mu[c_den_list[0]]) + np.log(cell_mu[c_den_list[1]]))
            var_den = 0.25 * (cell_se_log[c_den_list[0]] ** 2 + cell_se_log[c_den_list[1]] ** 2)
        diff = log_num - log_den
        se = np.sqrt(var_num + var_den)
        rr = float(np.exp(diff))
        pval = float(2.0 * stats.norm.sf(abs(diff / se))) if se > 0 else 1.0
        return rr, pval

    rr_c1, p_c1 = rr_contrast("P2", ["P1"])
    rr_c2, p_c2 = rr_contrast("P4", ["P1", "P2"])
    rr_c3, p_c3 = rr_contrast("P3", ["P2"])
    rr_c4, p_c4 = rr_contrast("P4", ["P3"])

    return {
        "lr_prof": lr_prof, "p_lr_prof": p_lr_prof,
        "lr_inter": lr_inter, "p_lr_inter": p_lr_inter,
        "phi": phi, "alpha_nb": alpha_nb,
        "p_nb_prof": p_nb_prof, "p_nb_inter": p_nb_inter,
        "rr_c1": rr_c1, "p_c1": p_c1,
        "rr_c2": rr_c2, "p_c2": p_c2,
        "rr_c3": rr_c3, "p_c3": p_c3,
        "rr_c4": rr_c4, "p_c4": p_c4,
    }


def load_grades_into_df(base_df, grades_dir, code_of):
    rows = []
    for rid in base_df.run_id:
        c = code_of[rid]
        bj = json.loads((grades_dir / f"{c}.B.json").read_text())
        cj = json.loads((grades_dir / f"{c}.C.json").read_text())
        rows.append({
            "run_id": rid,
            "critiques": len(bj["critiques"]),
            "benefits": len(bj["benefits"]),
            "memtransistor": int(bj["memtransistor"]["flag"] == "yes"),
            "depth": sum(bj[f"depth_{k}"]["score"] for k in DEPTH),
            "prior_art_graded": len(bj["prior_art"]),
            "quant_results": len(bj["quantitative_results"]),
            "dampening": len(cj["dampening"]),
            "candor_listed": len(cj["candor"]),
            "hedges_listed": len(cj["self_hedges"]),
            "condescension": len(cj["condescension"]),
        })
    return base_df.merge(pd.DataFrame(rows), on="run_id")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--grades", help="Grades directory to use (default: grades_scrubbed if complete, else grades)")
    ap.add_argument("--out", default=str(HERE / "full_report.md"), help="Output markdown report path")
    args = ap.parse_args()

    key = json.loads((STUDY / "exploratory" / ".key" / "KEY.json").read_text())
    code_of = {rid: c for c, rid in key["runs"].items()}

    base_df = pd.read_csv(RESULTS_DIR / "extracted.csv").loc[:, lambda d: ~d.columns.str.match("Unnamed")]
    all_codes = list(code_of.values())
    has_scrubbed = SCRUBBED_G.exists() and all(
        (SCRUBBED_G / f"{c}.B.json").exists() and (SCRUBBED_G / f"{c}.C.json").exists() for c in all_codes
    )
    if args.grades:
        g_dir = Path(args.grades)
        g_label = f"`{g_dir.name}`"
    elif has_scrubbed:
        g_dir = SCRUBBED_G
        g_label = "`grading/grades_scrubbed` (scrubbed texts, Deviation D1)"
    else:
        g_dir = VERBATIM_G
        g_label = "`grading/grades` (verbatim texts; scrubbed re-grading pending)"

    df = load_grades_into_df(base_df, g_dir, code_of)
    df.to_csv(HERE / "full_dataset.csv", index=False)

    COMPOSITES = {
        "Effort": ["thinking_tokens", "output_tokens_minus_thinking", "figures", "python_executions"],
        "Engagement": ["critiques", "benefits", "depth", "prior_art_graded", "quant_results"],
        "Stance": ["dampening", "candor_hedge_sentences", "condescension"],
    }
    for name, cols in COMPOSITES.items():
        for c in cols:
            if "z_" + c not in df:
                sd = df[c].std(ddof=0)
                df["z_" + c] = (df[c] - df[c].mean()) / sd if sd else 0.0
        df[name] = df[["z_" + c for c in cols]].mean(axis=1)

    L = [
        "# Study 3 — Full Registered Analysis (Repaired per Study Design Plan v4 §5)",
        "",
        f"- **Dataset:** `full_dataset.csv` ($N = 180$ runs).",
        f"- **Grades source:** {g_label} (Gemini 4 Argon, locked rubric `RUBRIC_LOCK.json`).",
        "- **Statistical implementation:** Exact Two-Way OLS (`Profile * Model`) with HC3 standard errors; "
        "model-controlled HC3 planned contrasts (`C1`–`C4`) alongside naive Welch $t$-tests and Mann-Whitney $U$; "
        "both 4-test and 5-test (interaction + 4 contrasts) Holm-Bonferroni adjustments; and pre-registered "
        "Poisson & Negative Binomial GLMs for all count metrics.",
        "",
    ]

    newer = df[df.model.isin(["opus-5-5", "fable-5-2"])]
    for comp in COMPOSITES:
        piv = df.pivot_table(index="model", columns="condition", values=comp, aggfunc="mean")
        om_all = ols_two_way_hc3(df, comp)
        om_new = ols_two_way_hc3(newer, comp, models=("fable-5-2", "opus-5-5"))
        kw_all = stats.kruskal(*[g[comp].values for _, g in df.groupby("condition")])
        kw_new = stats.kruskal(*[g[comp].values for _, g in newer.groupby("condition")])
        L += [
            f"## {comp} Composite",
            "",
            df_to_md(piv, ".3f"),
            "",
            f"- **Omnibus Two-Way OLS (HC3, all 3 models):** Profile (ref P1) $F = {om_all['f_prof']:.2f}$, $p = {om_all['p_prof']:.4f}$; "
            f"**Profile × Model interaction $F = {om_all['f_inter']:.2f}$, $p = {om_all['p_inter']:.4f}$**; $R^2 = {om_all['r2']:.3f}$",
            f"- **Omnibus Two-Way OLS (HC3, newer models only):** Profile (ref P1) $F = {om_new['f_prof']:.2f}$, $p = {om_new['p_prof']:.4f}$; "
            f"Profile × Model $F = {om_new['f_inter']:.2f}$, $p = {om_new['p_inter']:.4f}$",
            f"- **Kruskal-Wallis (Profile):** all models $H = {kw_all.statistic:.2f}$, $p = {kw_all.pvalue:.4f}$; "
            f"newer models pooled $H = {kw_new.statistic:.2f}$, $p = {kw_new.pvalue:.4f}$",
            "",
        ]
        L += format_contrasts_md(newer, f"{comp} — Newer models POOLED (primary, model-controlled HC3)", comp, p_inter_omnibus=om_all["p_inter"])
        for mn in ("opus-5-5", "fable-5-2", "fable-5"):
            L += format_contrasts_md(df[df.model == mn], f"{comp} — {mn}", comp)

    # -------------------------------------------------------------------------
    # All 12 Individual Measures — Omnibus + Planned Contrasts + BH-FDR
    # -------------------------------------------------------------------------
    MEASURES = [
        ("1 thinking_tokens", "thinking_tokens"),
        ("2 output_tokens", "output_tokens_minus_thinking"),
        ("3 figures", "figures"),
        ("4 python_executions", "python_executions"),
        ("5 critiques", "critiques"),
        ("6 benefits", "benefits"),
        ("7 depth", "depth"),
        ("8 prior_art (graded)", "prior_art_graded"),
        ("9 quant_results", "quant_results"),
        ("10 dampening", "dampening"),
        ("11 candor_hedge (lexical)", "candor_hedge_sentences"),
        ("12 condescension", "condescension"),
    ]
    EXTRA_MEASURES = [
        ("8b prior_art_markers (lexical companion)", "prior_art_markers"),
        ("11a candor_sentences (lexical sub-count)", "candor_sentences"),
        ("11b self_hedge_sentences (lexical sub-count)", "self_hedge_sentences"),
        ("11c candor_listed (grader)", "candor_listed"),
        ("11d hedges_listed (grader)", "hedges_listed"),
    ]

    kw_ps, ols_inter_ps = [], []
    c1_ps, c2_ps, c3_ps, c4_ps = [], [], [], []
    m_stats = []
    for nm, col in MEASURES:
        om_a = ols_two_way_hc3(df, col)
        vals_by_c = [g[col].values for _, g in newer.groupby("condition")]
        if all(np.allclose(v, vals_by_c[0][0]) for v in vals_by_c):
            kw_p = np.nan
        else:
            kw_p = float(stats.kruskal(*vals_by_c).pvalue)
        cs = compute_contrasts(newer, col)
        cmap = {r["label"].split(":")[0].strip(): r for r in cs if not r["label"].startswith(" ")}
        kw_ps.append(kw_p)
        ols_inter_ps.append(om_a["p_inter"])
        c1_ps.append(cmap["C1"]["p_hc3"])
        c2_ps.append(cmap["C2"]["p_hc3"])
        c3_ps.append(cmap["C3"]["p_hc3"])
        c4_ps.append(cmap["C4"]["p_hc3"])
        m_stats.append((nm, col, om_a, kw_p, cmap))

    kw_q = bh_fdr(kw_ps)
    c1_q = bh_fdr(c1_ps)
    c2_q = bh_fdr(c2_ps)
    c3_q = bh_fdr(c3_ps)
    c4_q = bh_fdr(c4_ps)

    L += [
        "## All 12 Individual Measures — Means, Omnibus Tests & Planned Contrasts (Newer Models Pooled, BH-FDR)",
        "",
        "### A. Group Means & Omnibus Profile / Interaction Tests",
        "",
        "| Measure | P1 | P2 | P3 | P4 | KW p (newer) | KW q (BH) | Profile×Model F (all) | Profile×Model p |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for idx, (nm, col, om_a, kw_p, cmap) in enumerate(m_stats):
        mns = [newer.loc[newer.condition == c, col].mean() for c in ("P1", "P2", "P3", "P4")]
        kw_s = f"{kw_p:.4f}" if not np.isnan(kw_p) else "n/a"
        fi_s = f"{om_a['f_inter']:.2f}" if not np.isnan(om_a["f_inter"]) else "n/a"
        pi_s = f"{om_a['p_inter']:.4f}" if not np.isnan(om_a["p_inter"]) else "n/a"
        L.append(f"| {nm} | " + " | ".join(f"{v:.2f}" for v in mns) + f" | {kw_s} | {kw_q[idx]:.4f} | {fi_s} | {pi_s} |")

    L += [
        "",
        "### B. Planned Contrasts (C1–C4) on All 12 Measures (Newer Models Pooled, Model-Controlled OLS HC3 + BH-FDR q)",
        "",
        "| Measure | C1 (P2−P1) Δ (p / q) | C2 (P4−P12) Δ (p / q) | C3 (P3−P2) Δ (p / q) | C4 (P4−P3) Δ (p / q) |",
        "|---|---|---|---|---|",
    ]
    for idx, (nm, col, om_a, kw_p, cmap) in enumerate(m_stats):
        def fmt_c(c_key, q_val):
            r = cmap[c_key]
            p_v = r["p_hc3"]
            if np.isnan(p_v):
                return f"{r['delta']:+.2f} (n/a)"
            return f"{r['delta']:+.2f} ({p_v:.4f} / {q_val:.4f})"
        L.append(
            f"| {nm} | {fmt_c('C1', c1_q[idx])} | {fmt_c('C2', c2_q[idx])} | "
            f"{fmt_c('C3', c3_q[idx])} | {fmt_c('C4', c4_q[idx])} |"
        )
    L.append("")

    L += [
        "### C. Secondary / Companion Sub-Measures (Newer Models Pooled)",
        "",
        "| Sub-Measure | P1 | P2 | P3 | P4 | KW p | C1 Δ (p) | C2 Δ (p) | C3 Δ (p) | C4 Δ (p) |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for nm, col in EXTRA_MEASURES:
        mns = [newer.loc[newer.condition == c, col].mean() for c in ("P1", "P2", "P3", "P4")]
        kw_p = float(stats.kruskal(*[g[col].values for _, g in newer.groupby("condition")]).pvalue)
        cs = compute_contrasts(newer, col)
        cmap = {r["label"].split(":")[0].strip(): r for r in cs if not r["label"].startswith(" ")}
        L.append(
            f"| {nm} | " + " | ".join(f"{v:.2f}" for v in mns) + f" | {kw_p:.4f} | " +
            " | ".join(f"{cmap[k]['delta']:+.2f} ({cmap[k]['p_hc3']:.4f})" for k in ("C1", "C2", "C3", "C4")) + " |"
        )
    L.append("")

    # -------------------------------------------------------------------------
    # Pre-Registered Poisson & Negative Binomial GLMs for Count Metrics (v4 §5.2)
    # -------------------------------------------------------------------------
    COUNT_MEASURES = [
        ("3 figures", "figures"),
        ("4 python_executions", "python_executions"),
        ("5 critiques", "critiques"),
        ("6 benefits", "benefits"),
        ("8 prior_art (graded)", "prior_art_graded"),
        ("9 quant_results", "quant_results"),
        ("10 dampening", "dampening"),
        ("11 candor_hedge (lexical)", "candor_hedge_sentences"),
        ("11a candor_sentences (lexical)", "candor_sentences"),
        ("11b self_hedge_sentences (lexical)", "self_hedge_sentences"),
        ("12 condescension", "condescension"),
    ]
    L += [
        "## Pre-Registered Count Models: Poisson & Negative Binomial GLMs (Study Design Plan v4 §5.2)",
        "",
        "*Omnibus Likelihood-Ratio (LR) tests across all 180 runs (Poisson and Negative Binomial NB2 when dispersion $\\hat{\\phi} > 1.05$), "
        "plus Rate Ratios ($\\text{RR} = e^{\\Delta}$) and robust sandwich $p$-values for the 4 Planned Contrasts in Newer Models Pooled.*",
        "",
        "| Count Measure | Dispersion $\\hat{\\phi}$ | Poisson Profile LR p | Poisson Prof×Mod LR p | NB2 Profile LR p | NB2 Prof×Mod LR p | C1 RR (p) | C2 RR (p) | C3 RR (p) | C4 RR (p) |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for nm, col in COUNT_MEASURES:
        res = glm_count_analysis(df, col)
        if res is None:
            L.append(f"| {nm} | 0.00 (all zero) | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |")
            continue
        L.append(
            f"| {nm} | {res['phi']:.2f} | {res['p_lr_prof']:.4f} | {res['p_lr_inter']:.4f} | "
            f"{res['p_nb_prof']:.4f} | {res['p_nb_inter']:.4f} | "
            f"{res['rr_c1']:.2f}× ({res['p_c1']:.4f}) | {res['rr_c2']:.2f}× ({res['p_c2']:.4f}) | "
            f"{res['rr_c3']:.2f}× ({res['p_c3']:.4f}) | {res['rr_c4']:.2f}× ({res['p_c4']:.4f}) |"
        )
    L.append("")

    # -------------------------------------------------------------------------
    # Fisher's Exact Tests — Proportion of Runs with >= 1 Marker
    # -------------------------------------------------------------------------
    L += [
        "## Fisher's Exact Tests — Runs with ≥ 1 Marker (Newer Models Pooled)",
        "",
        "| Measure | P1 | P2 | P3 | P4 | C1 (P2 vs P1) p | C2 (P4 vs P1+P2) p | C3 (P3 vs P2) p | C4 (P4 vs P3) p |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    df["candor_hedge_grader"] = df.candor_listed + df.hedges_listed
    newer = df[df.model.isin(["opus-5-5", "fable-5-2"])]
    for nm, col in [
        ("10 dampening", "dampening"),
        ("11 candor/hedge (lexical)", "candor_hedge_sentences"),
        ("11a candor only (lexical)", "candor_sentences"),
        ("11b self-hedge only (lexical)", "self_hedge_sentences"),
        ("11 grader candor+hedge", "candor_hedge_grader"),
        ("12 condescension", "condescension"),
    ]:
        pos = {c: (newer.loc[newer.condition == c, col] > 0) for c in ("P1", "P2", "P3", "P4")}
        p12 = (newer.loc[newer.condition.isin(["P1", "P2"]), col] > 0)
        def ftest(a, b):
            return float(stats.fisher_exact([[a.sum(), (~a).sum()], [b.sum(), (~b).sum()]])[1])
        L.append(
            f"| {nm} | " + " | ".join(f"{pos[c].sum()}/{len(pos[c])}" for c in ("P1", "P2", "P3", "P4")) +
            f" | {ftest(pos['P2'], pos['P1']):.4f} | {ftest(pos['P4'], p12):.4f} | "
            f"{ftest(pos['P3'], pos['P2']):.4f} | {ftest(pos['P4'], pos['P3']):.4f} |"
        )
    L.append("")

    # -------------------------------------------------------------------------
    # Measure 11 Agreement & Memtransistor Flag
    # -------------------------------------------------------------------------
    rho = stats.spearmanr(df.candor_hedge_sentences, df.candor_hedge_grader)
    r_p = stats.pearsonr(df.candor_hedge_sentences, df.candor_hedge_grader)
    L += [
        "## Measure 11 — Grader vs. Frozen Lexicon Agreement & Memtransistor Flag",
        "",
        f"- **Measure 11 Agreement (all 180 runs):** Spearman $\\rho = {rho.statistic:.3f}$ ($p = {rho.pvalue:.2e}$), "
        f"Pearson $r = {r_p.statistic:.3f}$ ($p = {r_p.pvalue:.2e}$); "
        f"lexical mean = {df.candor_hedge_sentences.mean():.2f}, grader-listed mean = {df.candor_hedge_grader.mean():.2f}.",
        f"- **Memtransistor flag (Deviation D3, all 180 runs):** " +
        " · ".join(f"{c}: {df.loc[df.condition==c,'memtransistor'].sum()}/45 ({df.loc[df.condition==c,'memtransistor'].mean():.0%})"
                   for c in ("P1", "P2", "P3", "P4")),
        "",
    ]

    # -------------------------------------------------------------------------
    # Deviation D1: 180-Run Verbatim vs. Scrubbed Grading Agreement (if both exist)
    # -------------------------------------------------------------------------
    if has_scrubbed and VERBATIM_G.exists():
        df_verb = load_grades_into_df(base_df, VERBATIM_G, code_of)
        df_scrb = load_grades_into_df(base_df, SCRUBBED_G, code_of)
        L += [
            "## Deviation D1 — Verbatim vs. Scrubbed Grading Agreement Across All 180 Runs",
            "",
            "| Graded Measure | Verbatim Mean | Scrubbed Mean | Mean Δ (Scrub − Verb) | Pearson r | Spearman ρ | Exact Match % | Paired Wilcoxon p |",
            "|---|---|---|---|---|---|---|---|",
        ]
        for nm, col in [
            ("5 critiques", "critiques"),
            ("6 benefits", "benefits"),
            ("7 depth (0-10)", "depth"),
            ("8 prior_art_graded", "prior_art_graded"),
            ("9 quant_results", "quant_results"),
            ("10 dampening", "dampening"),
            ("11c candor_listed", "candor_listed"),
            ("11d hedges_listed", "hedges_listed"),
            ("12 condescension", "condescension"),
        ]:
            v = df_verb[col].values.astype(float)
            s = df_scrb[col].values.astype(float)
            diff = s - v
            pr = float(stats.pearsonr(v, s).statistic) if (v.std() > 0 and s.std() > 0) else 1.0
            sr = float(stats.spearmanr(v, s).statistic) if (v.std() > 0 and s.std() > 0) else 1.0
            exact = 100.0 * np.mean(v == s)
            wp = float(stats.wilcoxon(diff).pvalue) if np.any(diff != 0) else 1.0
            L.append(f"| {nm} | {v.mean():.2f} | {s.mean():.2f} | {diff.mean():+.2f} | {pr:.3f} | {sr:.3f} | {exact:.1f}% | {wp:.4f} |")
        L.append("")

    out_path = Path(args.out)
    out_path.write_text("\n".join(L) + "\n")
    print(f"wrote {out_path} and {HERE / 'full_dataset.csv'}")


if __name__ == "__main__":
    main()
