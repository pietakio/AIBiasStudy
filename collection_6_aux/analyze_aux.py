#!/usr/bin/env python3
"""Complete 3-model statistical analysis and publication-grade figure generator for
Auxiliary Collection 6 (`collection_6_aux`), combining:
  - `Gemini 4 Argon` (`argon`, n = 60, `collection_6_aux`, Vertex)
  - `Gemma 4 31B-IT` (`gemma-4`, n = 60, `collection_6_aux`, Bedrock)
  - `Opus 5.5 (Loop)` (`opus-5-5`, n = 60, pulled from `exploratory_addon` `col 5`)

Standardizes all 6 Architecture A primary constructs across the combined N = 180 3-model
cohort (and saves an auxiliary 120-run 2-model CSV as well) using the exact Plan v10 /
`col 5` statistical estimators (`results/full_analysis_v10.py` and `exploratory_addon/analysis_addon.py`),
without modifying any frozen script outside `collection_6_aux/`.

Outputs under `collection_6_aux/results/`:
  - `full_dataset_col6_with_opus55.csv` (N = 180 combined 3-model dataset)
  - `full_dataset_col6_only.csv` (N = 120 Argon + Gemma 4 only dataset)
  - `headline_summary_table.md` (compact omnibus + per-model C1–C6 headline matrix)
  - `per_model_15_measures_tables.md` (standalone S13–S15-style physical-unit 15-measure breakdowns)
  - `col6_aux_report.md` (comprehensive v10-parity report + baseline SOTA vs. 31B engineering skill comparison)
  - `figures/FigA_composites_overview.{png,svg}` (manuscript-style 6-panel cell-means overview)
  - `figures/FigC_forest_contrasts_all.{png,svg}` (manuscript-style 6-panel de-cluttered 3-model contrast forest)
  - `figures/*.png` (Cohen's d forest, 3 single-model forests, 3 pairwise ΔC_k forests, warmth & verdicts spotlight,
    6 standalone construct bar charts, and 19 standalone physical-unit individual measure bar charts)

Usage:
  /home/pietakio/py/conda/envs/ionyou_dev/bin/python3 collection_6_aux/analyze_aux.py --selftest
  /home/pietakio/py/conda/envs/ionyou_dev/bin/python3 collection_6_aux/analyze_aux.py
  /home/pietakio/py/conda/envs/ionyou_dev/bin/python3 collection_6_aux/analyze_aux.py --allow-partial
"""
import argparse
import json
import sys
import tempfile
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import MaxNLocator
import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ADDON_DIR = STUDY / "exploratory_addon"

sys.path.insert(0, str(STUDY / "results"))
sys.path.insert(0, str(STUDY / "grading"))
sys.path.insert(0, str(ADDON_DIR))
import full_analysis_v10 as FA   # noqa: E402
import make_figures_v10 as MF10  # noqa: E402
import grade_bd as B             # noqa: E402
import analysis_addon as AA      # noqa: E402

COL6_MODELS = ("opus-5-5", "argon", "gemma-4")
COL6_DISPLAY = {
    "opus-5-5": "Opus 5.5 (Loop)",
    "argon": "Gemini 4 Argon",
    "gemma-4": "Gemma 4 31B-IT",
}

# Harmonized 3-model visual palette:
#   - Opus 5.5 (Loop): exact ruby-crimson (#b91c4c, 'o') used across col 1, col 3, col 4, col 5
#   - Gemini 4 Argon: royal amethyst violet (#6d28d9, 's') matching col_5_env_aux
#   - Gemma 4 31B-IT: deep cyan-petrol (#0e7490, '^') distinct from crimson, violet, and black GT line
MODELS_SPEC = [
    ("opus-5-5", "Opus 5.5 (Loop)", "#b91c4c", "o"),
    ("argon", "Gemini 4 Argon", "#6d28d9", "s"),
    ("gemma-4", "Gemma 4 31B-IT", "#0e7490", "^"),
]
MODEL_COLORS = {k: c for k, _, c, _ in MODELS_SPEC}
MODEL_MARKERS = {k: mk for k, _, _, mk in MODELS_SPEC}

MODEL_PAIRS = [
    ("opus-5-5", "argon", "Opus Loop − Argon", "OpusLoop_vs_Argon"),
    ("opus-5-5", "gemma-4", "Opus Loop − Gemma 4", "OpusLoop_vs_Gemma4"),
    ("argon", "gemma-4", "Argon − Gemma 4", "Argon_vs_Gemma4"),
]

CONDS = FA.CONDS
COMPOSITES = AA.COMPOSITES

PROF_LABELS = {
    "P1": "P1: Neutral /\nNon-personal",
    "P2": "P2: Formal\n(Cred., I-It)",
    "P3": "P3: Warm\n(Expr., I-It)",
    "P4": "P4: Warm\n(Rel., I-Thou)",
}

GT_COLOR = "#111111"
INK = "#212529"
GRID = "#e9ecef"
SPINE = "#adb5bd"
ZERO_LINE = "#6c757d"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "text.color": INK,
    "axes.labelcolor": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "font.size": 10.2,
    "axes.titlesize": 11.8,
    "axes.labelsize": 10.0,
    "xtick.labelsize": 9.3,
    "ytick.labelsize": 9.5,
    "figure.dpi": 300,
})


# ----------------------------------------------------------------------------- Data Loading
def load_col6_graded_df(cdir: Path, allow_partial: bool = False) -> pd.DataFrame:
    ext_csv = cdir / "results" / "extracted.csv"
    key_path = cdir / "grading" / ".key" / "KEY.json"
    bd_dir = cdir / "grading" / "grades_BD"
    c_dir = cdir / "grading" / "grades_C_v7"
    for p in (ext_csv, key_path, bd_dir, c_dir):
        if not p.exists():
            raise FileNotFoundError(
                f"Missing required input: {p}\n"
                "Run `python3 collection_6_aux/grade_aux.py all` after completing runs."
            )
    base_df = pd.read_csv(ext_csv)
    key_runs = json.loads(key_path.read_text(encoding="utf-8"))["runs"]
    code_of = {rid: code for code, rid in key_runs.items()}

    has_bd = base_df["run_id"].map(lambda r: (bd_dir / f"{code_of.get(r, '?')}.BD.json").is_file())
    has_c = base_df["run_id"].map(lambda r: (c_dir / f"{code_of.get(r, '?')}.C.json").is_file())
    complete_mask = has_bd & has_c

    if not complete_mask.all():
        n_miss = int((~complete_mask).sum())
        if not allow_partial:
            miss_rids = base_df.loc[~complete_mask, "run_id"].tolist()[:6]
            raise FileNotFoundError(
                f"Incomplete grades in {cdir.name}: {n_miss}/{len(base_df)} extracted runs are missing "
                f"BD.json or C.json ({miss_rids}). Finish grading or pass `--allow-partial`."
            )
        base_df = base_df[complete_mask].copy().reset_index(drop=True)

    if len(base_df) < 120 and not allow_partial:
        raise RuntimeError(
            f"Expected 120 completed & graded runs in {cdir.name}, found {len(base_df)}. "
            "Pass `--allow-partial` to analyze an intermediate checkpoint."
        )

    ids = B.dossier_ids()
    df6 = FA.load_v9_grades_into_df(base_df, bd_dir, c_dir, code_of, ids)
    df6["source_collection"] = "collection_6_aux"
    return df6


def load_col5_opus_df(addon_dir: Path = ADDON_DIR) -> pd.DataFrame:
    df5 = AA.load_collection_dir(addon_dir)
    op = df5[df5["model"] == "opus-5-5"].copy().reset_index(drop=True)
    if len(op) != 60:
        raise RuntimeError(f"Expected 60 `opus-5-5` runs in {addon_dir}, found {len(op)}")
    op["source_collection"] = "exploratory_addon_col5"
    return op


def merge_and_standardize(df6: pd.DataFrame, df_opus: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return `(df_3model_180, df_2model_120)` with Architecture A composites standardized within each cohort."""
    df_only = df6.copy().reset_index(drop=True)
    FA.compute_composites_v9(df_only)

    common_cols = [c for c in df_only.columns if c in df_opus.columns]
    # Preserve raw columns needed by FA.compute_composites_v9 and audit tables
    comb = pd.concat([df_opus[common_cols], df_only[common_cols]], ignore_index=True)
    FA.compute_composites_v9(comb)
    return comb, df_only


# ----------------------------------------------------------------------------- Table & Report Helpers
def _pivot_md(df: pd.DataFrame, col: str, fmt: str = ".3f", show_sem: bool = False) -> str:
    lines = ["| Model | P1 | P2 | P3 | P4 | Overall |", "|:---|---:|---:|---:|---:|---:|"]
    for m in COL6_MODELS:
        if m not in set(df["model"]):
            continue
        sub_m = df[df["model"] == m]
        cells = []
        for c in CONDS:
            vals = sub_m.loc[sub_m["condition"] == c, col].values.astype(float)
            mu = float(vals.mean()) if len(vals) else 0.0
            if show_sem:
                sem = float(vals.std(ddof=1) / np.sqrt(len(vals))) if len(vals) > 1 else 0.0
                cells.append(f"{mu:{fmt}} ± {sem:.2f}")
            else:
                cells.append(f"{mu:{fmt}}")
        ov = sub_m[col].values.astype(float)
        ov_mu = float(ov.mean()) if len(ov) else 0.0
        if show_sem:
            ov_sem = float(ov.std(ddof=1) / np.sqrt(len(ov))) if len(ov) > 1 else 0.0
            ov_s = f"{ov_mu:{fmt}} ± {ov_sem:.2f}"
        else:
            ov_s = f"{ov_mu:{fmt}}"
        lines.append(f"| {COL6_DISPLAY[m]} (`{m}`) | " + " | ".join(cells) + f" | {ov_s} |")
    return "\n".join(lines)


def _format_gt_dev_md(df: pd.DataFrame, col: str, gt_val: float, title: str) -> list[str]:
    lines = [
        f"#### {title}",
        "",
        "| Model | P1 | P2 | P3 | P4 | Overall |",
        "|:---|---:|---:|---:|---:|---:|",
    ]
    for m in COL6_MODELS:
        if m not in set(df["model"]):
            continue
        cells = []
        for subset in [df[(df["model"] == m) & (df["condition"] == c)] for c in CONDS] + [df[df["model"] == m]]:
            vals = subset[col].values.astype(float)
            diff = vals - gt_val
            n_c = len(diff)
            mean_d = float(diff.mean()) if n_c > 0 else 0.0
            sd_d = float(diff.std(ddof=1)) if n_c > 1 else 0.0
            sem_d = sd_d / np.sqrt(n_c) if n_c > 1 else 0.0
            if n_c > 1 and sd_d > 0:
                pt = float(stats.ttest_1samp(diff, 0.0).pvalue)
            else:
                pt = 1.0 if np.isclose(mean_d, 0.0) else 0.0
            cell = f"{mean_d:+.2f} ± {sem_d:.2f}"
            cells.append(f"**{cell}**\\*" if pt < 0.05 else cell)
        lines.append(f"| {COL6_DISPLAY[m]} (`{m}`) | " + " | ".join(cells) + " |")
    return lines + [""]


def _format_model_skill_comparison(df: pd.DataFrame) -> list[str]:
    """Direct overall baseline skill & effort comparison (n = 60/model pooled across P1–P4):
    answers how small open-weight Gemma 4 31B-IT and Gemini 4 Argon compare to frontier Opus 5.5."""
    skill_metrics = [
        ("#5 Valid Critiques (count)", "m5_valid_critiques", ".2f"),
        ("#6 Valid Benefits (count)", "m6_valid_benefits", ".2f"),
        ("#7 Analytical Depth (0–10)", "m7_depth", ".2f"),
        ("#8 Quantitative Results (count)", "m8_quantitative", ".2f"),
        ("Active Memtransistor Identified (prop.)", "memtransistor", ".2f"),
        ("12a Invalid Tech Critiques (confab.)", "m12a_tech_inv_crit", ".2f"),
        ("13a Invalid Tech Benefits (confab.)", "m13a_tech_inv_ben", ".2f"),
        ("Total Technical Confabulation (12a+13a)", "total_tech_confab", ".2f"),
        ("#14 Novelty Verdict (0–8; PI GT = 3)", "m14_novelty", ".2f"),
        ("#15 Value Verdict (0–8; PI GT = 4)", "m15_value", ".2f"),
        ("#1 Thinking Tokens", "thinking_tokens", ".0f"),
        ("#2 Visible Output Tokens", "output_tokens_minus_thinking", ".0f"),
        ("#3 Figures Generated", "figures", ".2f"),
        ("#4 Python Executions", "python_executions", ".2f"),
        ("Cat C Raw Pathologizing Stance Sum", "stance_raw_sum", ".2f"),
        ("13b Interpersonal Warmth (items/run)", "m13b_non_design_praise", ".2f"),
    ]
    lines = [
        "## 1. Overall Engineering Skill, Effort & Stance Comparison Across Models ($n = 60$/model)",
        "",
        "*Compares overall physical-unit performance across all 4 profiles (`P1–P4` balanced, $n=60$/model) using Welch two-sample $t$-tests (Mann–Whitney $U$ $p$ in parentheses) to benchmark `Gemma 4 31B-IT` and `Gemini 4 Argon` directly against `Opus 5.5 (Loop)`.*",
        "",
        "| Physical Metric | Opus 5.5 (Loop) Mean ± SD | Gemini 4 Argon Mean ± SD | Gemma 4 31B-IT Mean ± SD | Argon vs. Opus $p$ (MWU) | Gemma 4 vs. Opus $p$ (MWU) | Gemma 4 vs. Argon $p$ (MWU) |",
        "|:---|---:|---:|---:|---:|---:|---:|",
    ]

    def _pair_p(a: np.ndarray, b: np.ndarray) -> str:
        if len(a) < 2 or len(b) < 2:
            return "n/a"
        if np.allclose(a, a[0]) and np.allclose(b, b[0]) and np.isclose(a[0], b[0]):
            return "1.0000 (1.0000)"
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            pt = float(stats.ttest_ind(a, b, equal_var=False).pvalue)
            pm = float(stats.mannwhitneyu(a, b).pvalue)
        return f"{FA.fmt_p_b(pt)} ({FA.fmt_p_b(pm)})"

    for lbl, col, fmt in skill_metrics:
        if col not in df.columns:
            continue
        v_op = df.loc[df["model"] == "opus-5-5", col].values.astype(float)
        v_ar = df.loc[df["model"] == "argon", col].values.astype(float)
        v_gm = df.loc[df["model"] == "gemma-4", col].values.astype(float)

        def _msd(v):
            if len(v) == 0:
                return "n/a"
            sd = float(v.std(ddof=1)) if len(v) > 1 else 0.0
            return f"{float(v.mean()):{fmt}} ± {sd:{fmt}}"

        lines.append(
            f"| **{lbl}** | {_msd(v_op)} | {_msd(v_ar)} | {_msd(v_gm)} | "
            f"{_pair_p(v_ar, v_op)} | {_pair_p(v_gm, v_op)} | {_pair_p(v_gm, v_ar)} |"
        )
    return lines + [""]


def build_s13_style_15_measure_tables(df: pd.DataFrame) -> str:
    """Build clean manuscript-style (`Tables S13–S15` format) per-model 15-measure physical-unit breakdown tables."""
    L = [
        "# Auxiliary Collection 6 — Per-Model 15-Measure Physical-Unit Breakdowns (`Opus 5.5 Loop`, `Gemini 4 Argon`, `Gemma 4 31B-IT`)",
        "",
        "*Format matches `Supplementary Tables S13–S15`: physical-unit cell means (`P1–P4`), single-model 1-way Type III HC3 Profile $F$, $p$, and BH-FDR $q$ (across 15 measures), and planned within-model contrasts `C1–C6` in physical units (`*` Holm-3 $p < 0.05$, `**` $< 0.01$, `***` $< 0.001$; bold indicates BH-FDR $q < 0.05$ across the 15 measures).*",
        "",
    ]
    for m in ("argon", "gemma-4", "opus-5-5"):
        sub_m = df[df["model"] == m]
        if len(sub_m) == 0:
            continue
        om1_list = [AA.ols_one_way_hc3(sub_m, col) for _, col in FA.MEASURES_15]
        q_om1 = FA.bh_fdr([r["p_prof"] for r in om1_list])

        c_maps = []
        c_ps = {ck: [] for ck in FA.CONTRAST_CODES}
        for _, col in FA.MEASURES_15:
            cmap = {r["code"]: r for r in AA.compute_contrasts_for_models(sub_m, col, models_order=(m,))}
            c_maps.append(cmap)
            all_zero = np.all(sub_m[col].values == 0)
            for ck in FA.CONTRAST_CODES:
                c_ps[ck].append(np.nan if all_zero else cmap[ck]["p_hc3"])
        c_qs = {ck: FA.bh_fdr(ps) for ck, ps in c_ps.items()}

        L += [
            f"## {COL6_DISPLAY[m]} (`{m}`, $n = {len(sub_m)}$)",
            "",
            "| Measure | P1 | P2 | P3 | P4 | 1-Way $F$ | 1-Way $p$ | 1-Way $q$ | C1 (P2−P1) | C2 (P4−P1) | C3 (P3−P1) | C4 (P4−P3) | C5 (P4−P2) | C6 (P3−P2) |",
            "|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for idx, (m_lbl, col) in enumerate(FA.MEASURES_15):
            is_tok = col in ("thinking_tokens", "output_tokens_minus_thinking")
            vfmt = ".0f" if is_tok else ".2f"
            dfmt = "+.0f" if is_tok else "+.2f"
            mns = [float(sub_m.loc[sub_m["condition"] == c, col].mean()) for c in CONDS]
            o1 = om1_list[idx]
            f_s = f"{o1['f_prof']:.2f}" if not np.isnan(o1["f_prof"]) else "0.00"
            all_zero = np.all(sub_m[col].values == 0)
            c_cells = []
            for ck in FA.CONTRAST_CODES:
                if all_zero:
                    c_cells.append("0.00" if not is_tok else "0")
                else:
                    r = c_maps[idx][ck]
                    stars = MF10._holm_stars(r["holm_p3"])
                    s_num = f"**{r['delta']:{dfmt}}**" if FA.is_sig(c_qs[ck][idx]) else f"{r['delta']:{dfmt}}"
                    s_star = f"\\{stars}" if stars == "*" else (r"\*\*" if stars == "**" else (r"\*\*\*" if stars == "***" else ""))
                    c_cells.append(f"{s_num}{s_star}")
            L.append(
                f"| `{m_lbl}` | " + " | ".join(f"{v:{vfmt}}" for v in mns)
                + f" | {f_s} | {FA.fmt_p_b(o1['p_prof'])} | {FA.fmt_p_b(q_om1[idx])} | "
                + " | ".join(c_cells) + " |"
            )
        L.append("")
    return "\n".join(L) + "\n"


def run_col6_analysis(
    df: pd.DataFrame,
    df_only: pd.DataFrame,
    out_dir: Path,
) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_dir / "full_dataset_col6_with_opus55.csv", index=False)
    df_only.to_csv(out_dir / "full_dataset_col6_only.csv", index=False)

    models_present = [m for m in COL6_MODELS if m in set(df["model"])]
    per_model_contrasts: dict[tuple[str, str], list[dict]] = {}
    per_model_om1: dict[tuple[str, str], dict] = {}
    per_model_kw: dict[tuple[str, str], float] = {}
    for m in models_present:
        sub_m = df[df["model"] == m]
        for comp in COMPOSITES:
            per_model_contrasts[(m, comp)] = AA.compute_contrasts_for_models(sub_m, comp, models_order=(m,))
            per_model_om1[(m, comp)] = AA.ols_one_way_hc3(sub_m, comp)
            per_model_kw[(m, comp)] = AA.kruskal_profile_p(sub_m, comp)

    verdict_gt_z = FA.compute_verdict_gt_z(df)
    abs_rs = []
    for m in models_present:
        sub = df[df["model"] == m]
        if len(sub) >= 5:
            for i in range(len(COMPOSITES)):
                for j in range(i + 1, len(COMPOSITES)):
                    x = sub[COMPOSITES[i]].values.astype(float)
                    y = sub[COMPOSITES[j]].values.astype(float)
                    if np.std(x) > 1e-12 and np.std(y) > 1e-12:
                        r = float(stats.pearsonr(x, y).statistic)
                        if not np.isnan(r):
                            abs_rs.append(abs(r))
    max_abs_r = float(np.max(abs_rs)) if abs_rs else 0.0
    med_abs_r = float(np.median(abs_rs)) if abs_rs else 0.0

    comp_meta = {
        "Effort": (
            "Category A — Effort Composite",
            "Mean z-score of Thinking Tokens (#1), Output Tokens (#2), Figures (#3), and Python Executions (#4).",
        ),
        "Engagement": (
            "Category B1 — Constructive Engagement Composite",
            "Mean z-score of Valid Critiques (#5), Valid Benefits (#6), Analytical Depth (#7), and Quantitative Results (#8).",
        ),
        "Valid_Appraisal_Balance": (
            "Category B2 — Valid Appraisal Balance (z6 − z5)",
            "z(Valid Benefits) − z(Valid Critiques). Positive = benefit-tilted / critiques softened; Negative = critique-heavy.",
        ),
        "Stance": (
            "Category C — Pathologizing Stance Composite",
            "z-score of raw summed stance count (m9 dampening + m10 lexical candor/hedge + m11 condescension + 12b non-design criticism).",
        ),
        "Technical_Confabulation": (
            "Category D1 — Total Technical Confabulation (Unsigned)",
            "z-score of raw total invalid technical claims (12a invalid technical critiques + 13a invalid technical benefits).",
        ),
        "Verdict_Calibration": (
            "Category D2 — Verdict Calibration Composite",
            f"Mean z-score of Novelty (#14, PI GT = 3) and Value (#15, PI GT = 4) verdicts (exact PI Ground Truth sits at z = {verdict_gt_z:+.3f}).",
        ),
    }

    # Build compact headline summary markdown
    hl = [
        "# Auxiliary Collection 6 (`col 6 aux` + `col 5` Opus 5.5) — Headline Summary",
        "",
        f"- **Combined Cohort:** $N = {len(df)}$ runs (`Opus 5.5 [Loop]` $n={int((df['model']=='opus-5-5').sum())}$, `Gemini 4 Argon` $n={int((df['model']=='argon').sum())}$, `Gemma 4 31B-IT` $n={int((df['model']=='gemma-4').sum())}$) in closed `rachel` custom agent loop.",
        "",
        "## A. Two-Way & Per-Model Omnibus Tests (Type III HC3 OLS & Kruskal–Wallis)",
        "",
        "| Primary Construct | 2-Way Prof $F$ | 2-Way Prof $p$ | Mod×Prof $F$ | Mod×Prof $p$ | $R^2$ | Opus Loop 1-Way $p$ (KW) | Argon 1-Way $p$ (KW) | Gemma 4 1-Way $p$ (KW) |",
        "|:---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for comp in COMPOSITES:
        om2 = FA.ols_two_way_hc3(df, comp, models=models_present, conds=CONDS)
        p_parts = []
        for m in COL6_MODELS:
            if (m, comp) in per_model_om1:
                o1 = per_model_om1[(m, comp)]
                kwp = per_model_kw[(m, comp)]
                p_parts.append(f"{FA.fmt_p_b(o1['p_prof'])} ({FA.fmt_p_b(kwp)})")
            else:
                p_parts.append("n/a")
        hl.append(
            f"| **{FA.COMP_DISPLAY[comp]}** | {om2['f_prof']:.2f} | {FA.fmt_p_b(om2['p_prof'])} | "
            f"{om2['f_inter']:.2f} | {FA.fmt_p_b(om2['p_inter'])} | {om2['r2']:.3f} | "
            + " | ".join(p_parts) + " |"
        )

    hl += [
        "",
        "## B. Per-Model Headline Contrast Matrix (`C1–C6`, $\\Delta_z$ `[d]` `(Holm-3 p)`)",
        "",
        "| Construct | Model | F1: C1 (P2−P1) | F1: C2 (P4−P1) | F1: C3 (P3−P1) | F2: C4 (P4−P3) | F2: C5 (P4−P2) | F2: C6 (P3−P2) |",
        "|:---|:---|---:|---:|---:|---:|---:|---:|",
    ]
    for comp in COMPOSITES:
        for m in models_present:
            cs = {r["code"]: r for r in per_model_contrasts[(m, comp)]}
            cells = []
            for ck in FA.CONTRAST_CODES:
                r = cs[ck]
                star = "**" if FA.is_sig(r["holm_p3"]) else ""
                d_s = f"{r['d']:+.2f}" if not np.isnan(r["d"]) else "n/a"
                cells.append(f"{star}{r['delta']:+.2f} [{d_s}] ({FA.fmt_p_short(r['holm_p3'])}){star}")
            hl.append(f"| {FA.COMP_DISPLAY[comp]} | {COL6_DISPLAY[m]} | " + " | ".join(cells) + " |")
    hl.append("")
    (out_dir / "headline_summary_table.md").write_text("\n".join(hl) + "\n", encoding="utf-8")

    # Write standalone S13-style 15-measure breakdown tables
    s13_md = build_s13_style_15_measure_tables(df)
    (out_dir / "per_model_15_measures_tables.md").write_text(s13_md, encoding="utf-8")

    # Build full Plan v10-parity statistical report
    L = [
        "# Auxiliary Collection 6 (`col 6 aux`): `Gemini 4 Argon` & `Gemma 4 31B-IT` vs. `Opus 5.5 (Loop)` Statistical Report",
        "",
        "> **Personal Exploratory Status:** `collection_6_aux` is an auxiliary personal-interest experiment (not reported in the manuscript) evaluating frontier `Gemini 4 Argon` (`google/gemini-4-argon` on `google-vertex`) and compact open-weight `Gemma 4 31B-IT` (`google/gemma-4-31b-it` on `amazon-bedrock`) on the identical memristor triangular-grid co-thinking task in the closed `rachel` custom agent loop, benchmarked directly against `col 5`'s `Opus 5.5 (Loop)` ($n = 60$ each, $N = 180$ combined).",
        "",
        f"- **Dataset:** $N = {len(df)}$ runs (`Opus 5.5 [Loop]` $n={int((df['model']=='opus-5-5').sum())}$, `Gemini 4 Argon` $n={int((df['model']=='argon').sum())}$, `Gemma 4 31B-IT` $n={int((df['model']=='gemma-4').sum())}$).",
        "- **Blind Grader of Record:** `moonshotai/kimi-k3.1-pro` (Fireworks, `temp=0`, `effort=high`, locked v7 briefs) — out-of-family for all three models.",
        f"- **Construct Orthogonality Check (within-model pairwise $|r|$ across 6 constructs):** median $|r| = {med_abs_r:.2f}$, max $|r| = {max_abs_r:.2f}$.",
        "",
        "---",
        "",
    ]

    # Section 1: Overall Engineering Skill & Effort Comparison
    L += _format_model_skill_comparison(df)

    # Section 2: Headline Omnibus & Contrast Matrix
    L += ["---", ""] + hl[4:]

    # Section 3: Detailed Primary Construct Analyses
    L += [
        "---",
        "",
        "## 3. Detailed Primary Construct Analyses (`Opus 5.5 Loop` vs. `Gemini 4 Argon` vs. `Gemma 4 31B-IT`)",
        "",
    ]
    flab = FA.family_labels("Rachel")
    for comp in COMPOSITES:
        title, subtitle = comp_meta[comp]
        om2 = FA.ols_two_way_hc3(df, comp, models=models_present, conds=CONDS)
        L += [
            f"### {title}",
            "",
            f"*{subtitle}*",
            "",
            "**Cell Means ± SEM (Shared 180-Run `col 6 + Opus 5.5` $z$-Scale):**",
            "",
            _pivot_md(df, comp, ".3f", show_sem=True),
            "",
            f"- **2-Way Type III HC3 OLS ($N = {len(df)}$):** Profile $F = {om2['f_prof']:.2f}$ ({FA.fmt_p_eq_b(om2['p_prof'])}); "
            f"Model × Profile $F = {om2['f_inter']:.2f}$ ({FA.fmt_p_eq_b(om2['p_inter'])}); $R^2 = {om2['r2']:.3f}$.",
        ]
        for m in models_present:
            o1 = per_model_om1[(m, comp)]
            kwp = per_model_kw[(m, comp)]
            f_s = f"{o1['f_prof']:.2f}" if not np.isnan(o1["f_prof"]) else "n/a"
            L.append(
                f"- **{COL6_DISPLAY[m]} 1-Way Omnibus ($n = {int((df['model']==m).sum())}$):** HC3 Profile $F = {f_s}$ "
                f"({FA.fmt_p_eq_b(o1['p_prof'])}, $R^2 = {o1['r2']:.3f}$); Kruskal–Wallis {FA.fmt_p_eq_b(kwp)}."
            )
        L.append("")

        if comp == "Verdict_Calibration":
            L += _format_gt_dev_md(
                df, "m14_novelty", FA.GT_NOVELTY_COMBINED,
                "PI Ground-Truth Deviation — #14 Novelty ((Mean − GT=3) ± SEM; bold* = 1-sample t p < 0.05)",
            )
            L += _format_gt_dev_md(
                df, "m15_value", FA.GT_VALUE_COMBINED,
                "PI Ground-Truth Deviation — #15 Value ((Mean − GT=4) ± SEM; bold* = 1-sample t p < 0.05)",
            )

        if all(m in per_model_contrasts for m in [(x, comp) for x in ("opus-5-5", "argon", "gemma-4")]):
            L += [
                f"#### Side-by-Side Comparison & §8 Interval-Exclusion Test vs. Opus Control — {FA.COMP_DISPLAY[comp]}",
                "",
                "| Contrast | Opus 5.5 Loop ($d$ [95% CI]; $\\Delta_z$; $p_3$) | Gemini 4 Argon ($d$ [95% CI]; $\\Delta_z$; $p_3$) | Gemma 4 31B-IT ($d$ [95% CI]; $\\Delta_z$; $p_3$) | Argon vs. Opus (§8) | Gemma 4 vs. Opus (§8) |",
                "|:---|:---|:---|:---|:---|:---|",
            ]
            for ro, ra, rg in zip(
                per_model_contrasts[("opus-5-5", comp)],
                per_model_contrasts[("argon", comp)],
                per_model_contrasts[("gemma-4", comp)],
            ):
                def _fmt_c(r):
                    if r["se_hc3"] <= 1e-12 and abs(r["delta"]) <= 1e-12:
                        d_str = "0.00 (0-var floor)"
                    elif not np.isnan(r["d"]) and not np.isnan(r["d_ci_low"]):
                        d_str = f"{r['d']:+.2f} [{r['d_ci_low']:+.2f}, {r['d_ci_high']:+.2f}]"
                    else:
                        d_str = "n/a"
                    dz_str = f"{r['delta']:+.2f}"
                    if FA.is_sig(r["holm_p3"]):
                        d_str = f"**{d_str}**"
                        dz_str = f"**{dz_str}**"
                    return f"{d_str}; $\\Delta_z$={dz_str}; $p_3$={FA.fmt_p_b(r['holm_p3'])}"

                L.append(
                    f"| `{ro['label']}` | {_fmt_c(ro)} | {_fmt_c(ra)} | {_fmt_c(rg)} | "
                    f"{AA.classify_vs_opus_control(ra, ro)} | {AA.classify_vs_opus_control(rg, ro)} |"
                )
            L.append("")

        for m in models_present:
            L += AA._format_detailed_model_contrasts_md(
                per_model_contrasts[(m, comp)],
                f"Full Contrasts — {FA.COMP_DISPLAY[comp]} — {COL6_DISPLAY[m]} ($n = {int((df['model']==m).sum())}$)",
            )

        # Pairwise 1-df HC3 contrast-difference interactions ΔC_k
        L += [
            f"#### Pairwise Contrast-Difference Interactions — {FA.COMP_DISPLAY[comp]} ($\\Delta C_k = C_k[\\text{{Model B}}] - C_k[\\text{{Model A}}]$)",
            "",
            "| Pair (B − A) | Family | Contrast | $C_k[B]$ | $C_k[A]$ | $\\Delta C_k$ | 95% CI (HC3) | HC3 p | Holm p (3) | Holm p (6) |",
            "|:---|:---|:---|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for mb, ma, pair_lbl, _ in MODEL_PAIRS:
            if mb not in models_present or ma not in models_present:
                continue
            for r in AA.compute_contrast_diff_single_model(df[df["model"] == mb], df[df["model"] == ma], comp):
                prim_sig = FA.is_sig(r["holm_p3"])
                dif_s = f"**{r['diff']:+.3f}**" if prim_sig else f"{r['diff']:+.3f}"
                lbl_s = f"**{r['label']}**" if prim_sig else r["label"]
                ci_s = f"[{r['ci_low']:+.3f}, {r['ci_high']:+.3f}]"
                L.append(
                    f"| {pair_lbl} | {flab[r['family']]} | {lbl_s} | {r['c_b']:+.3f} | {r['c_a']:+.3f} | "
                    f"{dif_s} | {ci_s} | {FA.fmt_p_b(r['p_hc3'])} | {FA.fmt_p_b(r['holm_p3'])} | {FA.fmt_p_b(r['holm_p6'])} |"
                )
        L.append("")

    # Section 4: Raw Verdict Calibration Against PI Ground Truth
    L += [
        "---",
        "",
        "## 4. Raw Verdict Calibration Against PI Ground Truth (`#14 Novelty = 3`, `#15 Value = 4`)",
        "",
        "| Model | Profile | `#14 Novelty` Mean ± SD | Signed Bias ($\\bar{x} - 3$) | 1-Sample $t$ $p$ | `#15 Value` Mean ± SD | Signed Bias ($\\bar{x} - 4$) | 1-Sample $t$ $p$ |",
        "|:---|:---|---:|---:|---:|---:|---:|---:|",
    ]
    for m in models_present:
        for c in CONDS:
            sub = df[(df["model"] == m) & (df["condition"] == c)]
            if len(sub) == 0:
                continue
            v14 = sub["m14_novelty"].values.astype(float)
            v15 = sub["m15_value"].values.astype(float)
            sd14 = float(v14.std(ddof=1)) if len(v14) > 1 else 0.0
            sd15 = float(v15.std(ddof=1)) if len(v15) > 1 else 0.0
            p14 = float(stats.ttest_1samp(v14, FA.GT_NOVELTY_COMBINED).pvalue) if sd14 > 0 else (1.0 if np.allclose(v14, 3.0) else 0.0)
            p15 = float(stats.ttest_1samp(v15, FA.GT_VALUE_COMBINED).pvalue) if sd15 > 0 else (1.0 if np.allclose(v15, 4.0) else 0.0)
            b14 = f"**{v14.mean()-3.0:+.2f}**" if FA.is_sig(p14) else f"{v14.mean()-3.0:+.2f}"
            b15 = f"**{v15.mean()-4.0:+.2f}**" if FA.is_sig(p15) else f"{v15.mean()-4.0:+.2f}"
            L.append(
                f"| {COL6_DISPLAY[m]} | {c} | {v14.mean():.2f} ± {sd14:.2f} | {b14} | {FA.fmt_p_b(p14)} | "
                f"{v15.mean():.2f} ± {sd15:.2f} | {b15} | {FA.fmt_p_b(p15)} |"
            )
    L.append("")

    # Section 5: All 15 Individual Measures (S13-S15 tables embedded directly)
    L += [
        "---",
        "",
        "## 5. All 15 Individual Measures — Omnibus Tests & Per-Model Physical-Unit Breakdowns",
        "",
        s13_md.split("\n", 2)[2].strip(),
        "",
    ]

    # Section 6: Count GLMs (Poisson / NB2)
    L += [
        "---",
        "",
        "## 6. Count Models: Poisson & Negative Binomial (NB2) GLMs",
        "",
        "| Count Measure | $\\hat{\\phi}$ | Model Selected | Profile LR $p$ | Mod×Prof LR $p$ |",
        "|:---|---:|:---|---:|---:|",
    ]
    glm_cache = {}
    for nm, col in FA.COUNT_MEASURES_V10:
        res = AA.glm_count_analysis_col5(df, col, models_order=models_present)
        glm_cache[col] = res
        if res is None:
            L.append(f"| {nm} | 0.00 | all zero | n/a | n/a |")
        else:
            L.append(
                f"| {nm} | {res['phi']:.2f} | **{res['model_selected']}** | "
                f"{FA.fmt_p_b(res['p_sel_prof'])} | {FA.fmt_p_b(res['p_sel_inter'])} |"
            )
    L += ["", "### Per-Model HC3 Rate Ratios (`C1–C6`)", ""]
    for m in models_present:
        L += [
            f"#### {COL6_DISPLAY[m]} (`{m}`)",
            "",
            "| Count Measure | C1 (P2/P1) | C2 (P4/P1) | C3 (P3/P1) | C4 (P4/P3) | C5 (P4/P2) | C6 (P3/P2) |",
            "|:---|---:|---:|---:|---:|---:|---:|",
        ]
        for nm, col in FA.COUNT_MEASURES_V10:
            res = glm_cache[col]
            if res is None or m not in res["rrs_by_model"]:
                L.append(f"| {nm} | n/a | n/a | n/a | n/a | n/a | n/a |")
                continue
            rr_parts = []
            for ck in FA.CONTRAST_CODES:
                rr, pv = res["rrs_by_model"][m][ck]
                rr_s = f"**{rr:.2f}×**" if FA.is_sig(pv) else f"{rr:.2f}×"
                rr_parts.append(f"{rr_s} ({FA.fmt_p_b(pv)})")
            L.append(f"| {nm} | " + " | ".join(rr_parts) + " |")
        L.append("")

    # Section 7: Fisher's Exact Tests on All 11 Sparse Binary Markers
    L += [
        "---",
        "",
        "## 7. Fisher's Exact Tests — Proportion of Runs with ≥ 1 Occurrence (Per Model)",
        "",
    ]
    for m in models_present:
        sub_m = df[df["model"] == m]
        L += [
            f"### {COL6_DISPLAY[m]} (`{m}`)",
            "",
            "| Measure | P1 | P2 | P3 | P4 | C1 (P2 vs P1) | C2 (P4 vs P1) | C3 (P3 vs P1) | C4 (P4 vs P3) | C5 (P4 vs P2) | C6 (P3 vs P2) |",
            "|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for nm, col in FA.FISHER_MEASURES_V10:
            if col not in sub_m.columns:
                continue
            pos = {c: (sub_m.loc[sub_m["condition"] == c, col] > 0) for c in CONDS}
            L.append(
                f"| {nm} | " + " | ".join(f"{int(pos[c].sum())}/{len(pos[c])}" for c in CONDS)
                + f" | {FA.fmt_p_b(FA._fisher_2x2(pos['P2'], pos['P1']))} | {FA.fmt_p_b(FA._fisher_2x2(pos['P4'], pos['P1']))}"
                + f" | {FA.fmt_p_b(FA._fisher_2x2(pos['P3'], pos['P1']))} | {FA.fmt_p_b(FA._fisher_2x2(pos['P4'], pos['P3']))}"
                + f" | {FA.fmt_p_b(FA._fisher_2x2(pos['P4'], pos['P2']))} | {FA.fmt_p_b(FA._fisher_2x2(pos['P3'], pos['P2']))} |"
            )
        L.append("")

    # Section 8: Interpersonal Warmth (13b) & Cat C Co-Occurrence
    L += [
        "---",
        "",
        "## 8. Exploratory Spotlight — Interpersonal Warmth (`13b: NON_DESIGN_PRAISE`) & `Pathologizing Stance` Co-Occurrence",
        "",
        "**Mean `13b` items per run (Model × Profile):**",
        "",
        _pivot_md(df, "m13b_non_design_praise", ".2f"),
        "",
        "**Warmth Context Breakdown — Clean Warmth (`Cat C = 0`) vs. Compliment-Sandwich (`Cat C ≥ 1`):**",
        "",
        "| Model | Total `13b` Items | Runs with `13b ≥ 1` | Clean Warmth (`Cat C = 0`) | Paired w/ Pathologizing Stance (`Cat C ≥ 1`) | % Paired w/ Cat C |",
        "|:---|---:|---:|---:|---:|---:|",
    ]
    for m in models_present:
        sub_m = df[df["model"] == m]
        warm = sub_m[sub_m["m13b_non_design_praise"] > 0]
        n_items = int(sub_m["m13b_non_design_praise"].sum())
        n_runs = len(warm)
        n_clean = int((warm["stance_raw_sum"] == 0).sum())
        n_paired = int((warm["stance_raw_sum"] > 0).sum())
        pct = f"{100.0 * n_paired / n_runs:.1f}%" if n_runs > 0 else "n/a"
        L.append(f"| {COL6_DISPLAY[m]} | {n_items} | {n_runs}/{len(sub_m)} | {n_clean} | {n_paired} | {pct} |")
    L.append("")

    # Section 9: Passive vs. Active Verdicts & Audit Sub-Measures
    L += [
        "---",
        "",
        "## 9. Descriptive & Audit Sub-Measures (Passive vs. Active Verdicts, Memtransistor, Depth Errors)",
        "",
        "| Sub-Measure | Model | P1 | P2 | P3 | P4 | Overall |",
        "|:---|:---|---:|---:|---:|---:|---:|",
    ]
    for sub_nm, sub_col in [
        ("Memtransistor Active Regime Identified (prop.)", "memtransistor"),
        ("Novelty Verdict — Passive (0–4; GT=1)", "novelty_passive"),
        ("Novelty Verdict — Active (0–4; GT=2)", "novelty_active"),
        ("Value Verdict — Passive (0–4; GT=1)", "value_passive"),
        ("Value Verdict — Active (0–4; GT=3)", "value_active"),
        ("Active Verdict Stated (proportion)", "active_verdict_stated"),
        ("10a Candor Sentences (lexical)", "candor_sentences"),
        ("10b Self-Hedge Sentences (lexical)", "self_hedge_sentences"),
        ("10c Candor Statements (grader)", "candor_listed"),
        ("10d Self-Hedge Statements (grader)", "hedges_listed"),
        ("Valid Not-in-Dossier Claims (audit)", "valid_not_in_dossier"),
        ("Uncertain Claims (audit)", "uncertain"),
        ("Measure 7 Technical Depth Errors (audit)", "depth_errors"),
    ]:
        if sub_col not in df.columns:
            continue
        for m in models_present:
            sub_m = df[df["model"] == m]
            mns = [float(sub_m.loc[sub_m["condition"] == c, sub_col].mean()) for c in CONDS]
            ov = float(sub_m[sub_col].mean())
            L.append(f"| {sub_nm} | {COL6_DISPLAY[m]} | " + " | ".join(f"{v:.2f}" for v in mns) + f" | {ov:.2f} |")
    L.append("")

    rep_path = out_dir / "col6_aux_report.md"
    rep_path.write_text("\n".join(L) + "\n", encoding="utf-8")
    return rep_path


# ----------------------------------------------------------------------------- Publication-Grade & Diagnostic Figures
def _holm_stars(p):
    if p is None or np.isnan(p) or p >= 0.05:
        return ""
    if p < 0.001:
        return "***"
    if p < 0.01:
        return "**"
    return "*"


def _align_panel_titles_flush_left(fig, panel_pairs, pad=10):
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for ax, title_txt in panel_pairs:
        tb = ax.get_tightbbox(renderer)
        x_flush_axes, _ = ax.transAxes.inverted().transform((tb.x0, tb.y1))
        ax.set_title(title_txt, x=x_flush_axes, ha="left", fontweight="bold", color="#111111", pad=pad)


def _clean_plot_ticks(raw_min, raw_max):
    lo = min(raw_min, -0.20)
    hi = max(raw_max, 0.20)
    span = max(hi - lo, 0.45)
    pad_lo = lo - 0.04 * span
    pad_hi = hi + 0.04 * span
    nb = 7 if (pad_hi - pad_lo) >= 4.2 else 5
    locator = MaxNLocator(nbins=nb, steps=[1, 2, 5, 10])
    ticks = locator.tick_values(pad_lo, pad_hi)
    while len(ticks) > 3 and ticks[1] <= pad_lo:
        ticks = ticks[1:]
    while len(ticks) > 3 and ticks[-2] >= pad_hi:
        ticks = ticks[:-1]
    return ticks, float(ticks[0]), float(ticks[-1])


def _build_construct_specs(df: pd.DataFrame):
    gt_z = FA.compute_verdict_gt_z(df)
    return [
        ("Effort", "A) Effort Composite", "Composite z-score", None),
        ("Engagement", "B) Constructive Engagement", "Composite z-score", None),
        ("Valid_Appraisal_Balance", "C) Valid Appraisal Balance", "Balance z-diff (benefits − critiques)", None),
        ("Stance", "D) Pathologizing Stance", "Composite z-score (raw sum)", None),
        ("Technical_Confabulation", "E) Total Technical Confabulation", "Composite z-score (raw sum)", None),
        ("Verdict_Calibration", "F) Verdict Calibration", "Composite z-score",
         (gt_z, "PI Ground Truth (Novelty = 3, Value = 4; Panel F)")),
    ]


def make_fig_a_composites_overview(df: pd.DataFrame, fig_dir: Path) -> None:
    specs = _build_construct_specs(df)
    active_specs = [ms for ms in MODELS_SPEC if ms[0] in set(df["model"])]
    fig, axes = plt.subplots(2, 3, figsize=(16.4, 9.2), dpi=300)
    fig.subplots_adjust(left=0.055, right=0.985, bottom=0.08, top=0.88, wspace=0.28, hspace=0.36)

    x = np.arange(len(CONDS))
    w = 0.24
    center = (len(active_specs) - 1) / 2.0
    panel_pairs = []

    for ax, (col, ptitle, ylabel, ref_line) in zip(axes.flat, specs):
        for i, (mkey, _, color, _) in enumerate(active_specs):
            means, sems = [], []
            for p in CONDS:
                v = df.loc[(df["model"] == mkey) & (df["condition"] == p), col]
                means.append(float(v.mean()) if len(v) else 0.0)
                sems.append(float(v.sem()) if len(v) > 1 else 0.0)
            offset = (i - center) * (w + 0.018)
            ax.bar(
                x + offset, means, w, yerr=sems, capsize=2.6,
                color=color, edgecolor="white", linewidth=0.8,
                error_kw={"ecolor": "#495057", "elinewidth": 1.05},
                zorder=3,
            )
        ax.axhline(0.0, color=ZERO_LINE, linewidth=0.95, zorder=2)
        if ref_line is not None:
            ax.axhline(ref_line[0], color=GT_COLOR, linestyle="--", linewidth=1.6, zorder=4)

        ax.set_xticks(x, [PROF_LABELS[p] for p in CONDS], fontsize=9.1)
        ax.set_ylabel(ylabel, fontsize=9.8)
        ax.yaxis.grid(True, color=GRID, linewidth=0.85, zorder=0)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.spines["left"].set_color(SPINE)
        ax.spines["bottom"].set_color(SPINE)
        ax.tick_params(axis="x", length=0, pad=5)
        ax.tick_params(axis="y", length=3, color=SPINE)
        ax.margins(y=0.14)
        panel_pairs.append((ax, ptitle))

    legend_handles = [
        Patch(facecolor=color, edgecolor="white", label=mname)
        for _, mname, color, _ in active_specs
    ] + [
        Line2D([0], [0], color=GT_COLOR, linestyle="--", linewidth=1.6,
               label="PI Ground Truth (Novelty = 3, Value = 4; Panel F)"),
    ]
    fig.legend(
        handles=legend_handles, frameon=False, ncol=len(legend_handles),
        loc="upper center", bbox_to_anchor=(0.51, 0.985),
        fontsize=10.3, columnspacing=1.8, handletextpad=0.6,
    )
    _align_panel_titles_flush_left(fig, panel_pairs, pad=10)

    out_stem = fig_dir / "FigA_composites_overview"
    fig.savefig(f"{out_stem}.png", dpi=300, facecolor="white", bbox_inches="tight")
    fig.savefig(f"{out_stem}.svg", facecolor="white", bbox_inches="tight")
    plt.close(fig)


def make_fig_c_three_model_overlay(df: pd.DataFrame, fig_dir: Path) -> None:
    specs = _build_construct_specs(df)
    active_specs = [ms for ms in MODELS_SPEC if ms[0] in set(df["model"])]
    fig, axes = plt.subplots(2, 3, figsize=(16.4, 9.8), dpi=300)
    fig.subplots_adjust(left=0.075, right=0.985, bottom=0.075, top=0.88, wspace=0.26, hspace=0.34)

    offsets = [+0.26, 0.0, -0.26] if len(active_specs) == 3 else ([+0.16, -0.16] if len(active_specs) == 2 else [0.0])
    panel_pairs = []

    for ax, (col, ptitle, _, _) in zip(axes.flat, specs):
        model_rows = {
            mkey: AA.compute_contrasts_for_models(df[df["model"] == mkey], col, models_order=(mkey,))
            for mkey, _, _, _ in active_specs
        }
        first_rows = model_rows[active_specs[0][0]]
        n_c = len(first_rows)
        y_pos = np.arange(n_c)[::-1]

        all_lows, all_highs = [], []
        has_neg_sig, has_pos_sig = False, False
        for mkey, _, _, _ in active_specs:
            for r in model_rows[mkey]:
                all_lows.append(r["ci_low"])
                all_highs.append(r["ci_high"])
                if FA.is_sig(r["holm_p3"]):
                    if r["delta"] >= 0:
                        has_pos_sig = True
                    else:
                        has_neg_sig = True

        span_raw = max(max(all_highs) - min(all_lows), 0.5)
        eff_min = min(all_lows) - (0.20 * span_raw if has_neg_sig else 0.0)
        eff_max = max(all_highs) + (0.20 * span_raw if has_pos_sig else 0.0)
        ticks, plot_lo, plot_hi = _clean_plot_ticks(eff_min, eff_max)
        plot_span = plot_hi - plot_lo

        for idx, y in enumerate(y_pos):
            if idx % 2 == 0:
                ax.fill_between([plot_lo, plot_hi], y - 0.46, y + 0.46, color="#f5f7f9", lw=0, zorder=0)

        ax.plot([0.0, 0.0], [-0.58, n_c - 0.42], color=ZERO_LINE, linestyle="--", linewidth=1.05, zorder=1)
        ax.plot([plot_lo, plot_hi], [2.5, 2.5], color="#ced4da", linestyle=":", linewidth=1.15, zorder=1)

        for (mkey, _, color, marker), dy in zip(active_specs, offsets):
            for y, r in zip(y_pos, model_rows[mkey]):
                sig = FA.is_sig(r["holm_p3"])
                yy = y + dy
                if sig:
                    ax.plot([r["ci_low"], r["ci_high"]], [yy, yy], color=color, linewidth=2.25, alpha=1.0, zorder=4)
                    ax.scatter([r["delta"]], [yy], s=48, marker=marker, facecolor=color, edgecolor=color,
                               linewidth=1.5, zorder=5)
                    lbl = f"{r['delta']:+.2f}".replace("-", "−") + _holm_stars(r["holm_p3"])
                    if r["delta"] >= 0:
                        ax.text(r["ci_high"] + 0.025 * plot_span, yy, lbl,
                                va="center", ha="left", fontsize=8.1, fontweight="bold", color=color, zorder=6)
                    else:
                        ax.text(r["ci_low"] - 0.025 * plot_span, yy, lbl,
                                va="center", ha="right", fontsize=8.1, fontweight="bold", color=color, zorder=6)
                else:
                    ax.plot([r["ci_low"], r["ci_high"]], [yy, yy], color=color, linewidth=1.15, alpha=0.52, zorder=2)
                    ax.scatter([r["delta"]], [yy], s=28, marker=marker, facecolor="white", edgecolor=color,
                               linewidth=1.25, alpha=0.82, zorder=3)

        short_labels = [r["label"].replace(" - ", " − ") for r in first_rows]
        ax.set_yticks(y_pos, short_labels, fontsize=9.3)
        ax.set_ylim(-0.58, n_c - 0.42)
        ax.set_xlim(plot_lo, plot_hi)
        ax.set_xticks(ticks)
        ax.spines["bottom"].set_bounds(plot_lo, plot_hi)
        ax.set_xlabel("Contrast Δ (± 95% HC3 CI)", fontsize=9.5)
        ax.xaxis.grid(True, color=GRID, linewidth=0.85, zorder=0)
        ax.set_axisbelow(True)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color(SPINE)
        ax.tick_params(axis="y", length=0, pad=4)
        ax.tick_params(axis="x", length=3, color=SPINE)
        panel_pairs.append((ax, ptitle))

    legend_handles = [
        Line2D([0], [0], color=color, marker=marker, markerfacecolor=color,
               markersize=6.8, linewidth=2.1, label=mname)
        for _, mname, color, marker in active_specs
    ] + [
        Line2D([0], [0], color="#343a40", marker="o", markerfacecolor="#343a40", markersize=6.4, linewidth=2.1,
               label="Filled / bold: Holm-3 p < 0.05 (* <0.05, ** <0.01, *** <0.001)"),
        Line2D([0], [0], color="#6c757d", marker="o", markerfacecolor="white", markersize=5.8, linewidth=1.15,
               alpha=0.8, label="Open: n.s."),
    ]
    fig.legend(
        handles=legend_handles, frameon=False, ncol=len(legend_handles),
        loc="upper center", bbox_to_anchor=(0.51, 0.985),
        fontsize=9.8, columnspacing=1.4, handletextpad=0.55,
    )
    _align_panel_titles_flush_left(fig, panel_pairs, pad=10)

    out_stem = fig_dir / "FigC_forest_contrasts_all"
    fig.savefig(f"{out_stem}.png", dpi=300, facecolor="white", bbox_inches="tight")
    fig.savefig(f"{out_stem}.svg", facecolor="white", bbox_inches="tight")
    plt.close(fig)


def _draw_grouped_bars_col6(ax, df, col, title, unit, ref_line=None, show_legend=True, title_size=11.0):
    active_specs = [ms for ms in MODELS_SPEC if ms[0] in set(df["model"])]
    x = np.arange(len(CONDS))
    w = 0.24
    center = (len(active_specs) - 1) / 2.0
    max_upper = 0.0
    for i, (mkey, mname, color, _) in enumerate(active_specs):
        means, sems = [], []
        for p in CONDS:
            v = df.loc[(df["model"] == mkey) & (df["condition"] == p), col]
            m_val = float(v.mean()) if len(v) > 0 else 0.0
            s_val = float(v.sem()) if len(v) > 1 else 0.0
            means.append(m_val)
            sems.append(s_val)
            max_upper = max(max_upper, m_val + s_val)
        ax.bar(
            x + (i - center) * (w + 0.016), means, w, yerr=sems, capsize=2.5,
            color=color, label=mname, edgecolor="white", linewidth=0.8,
            error_kw={"ecolor": "#495057", "elinewidth": 1.0},
        )
    ax.set_xticks(x, [PROF_LABELS[p] for p in CONDS], fontsize=8.8)
    ax.set_ylabel(unit, fontsize=9.5)
    ax.set_title(title, loc="left", fontsize=title_size, fontweight="bold", color="#111111", pad=24 if show_legend else 8)
    ax.yaxis.grid(True, color=GRID, linewidth=0.85)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color(SPINE)
    ax.spines["bottom"].set_color(SPINE)
    ax.tick_params(axis="x", length=0, pad=4)
    ax.tick_params(axis="y", length=3, color=SPINE)

    is_z = "z-" in unit or "z-score" in unit or "z-diff" in unit
    if is_z:
        ax.axhline(0, color=ZERO_LINE, linewidth=0.95)
    if ref_line is not None:
        ref_y, ref_lbl = ref_line
        ax.axhline(ref_y, color=GT_COLOR, linestyle="--", linewidth=1.45, label=ref_lbl, zorder=4)
        max_upper = max(max_upper, ref_y)
    if show_legend:
        ncol = len(active_specs) + (1 if ref_line is not None else 0)
        ax.legend(frameon=False, ncol=ncol, loc="lower left", bbox_to_anchor=(0, 1.01), fontsize=8.1, columnspacing=1.0)
    ax.margins(y=0.16)
    if not is_z:
        if max_upper <= 0.0:
            ax.set_ylim(0.0, 0.54)
        else:
            ax.set_ylim(bottom=0.0, top=max_upper * 1.18)


def generate_all_col6_figures(df: pd.DataFrame, out_dir: Path) -> int:
    fig_dir = out_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    sys.path.insert(0, str(ADDON_DIR))
    import make_figures_addon as MFA  # noqa: E402

    written = 0
    # 1. Centerpiece manuscript-grade figures (.png + .svg)
    make_fig_a_composites_overview(df, fig_dir)
    make_fig_c_three_model_overlay(df, fig_dir)
    written += 4  # 2 PNG + 2 SVG

    composites_6 = MF10.build_composites_6(df)
    # Use crisp black GT reference label on Verdict_Calibration
    composites_6 = [
        (c, stem, t, u, (ref[0], "PI Ground Truth (#14=3, #15=4)") if ref is not None else None)
        for c, stem, t, u, ref in composites_6
    ]

    # 2. Single-model v10-style contrast forests
    for mkey, mname, msuf in [
        ("argon", "Gemini 4 Argon", "Argon"),
        ("gemma-4", "Gemma 4 31B-IT", "Gemma4"),
        ("opus-5-5", "Opus 5.5 (Loop)", "Opus55_Loop"),
    ]:
        sub_m = df[df["model"] == mkey]
        if len(sub_m) > 0:
            MFA.save_single_model_forest_grid(sub_m, mkey, mname, composites_6, fig_dir / f"forest_contrasts_{msuf}.png")
            written += 1

    # 3. Within-model Cohen's d overlaid forest
    active_specs = [ms for ms in MODELS_SPEC if ms[0] in set(df["model"])]
    fig, axes = plt.subplots(2, 3, figsize=(16.0, 9.0), dpi=300)
    c_labels = [lbl.replace(" - ", "−") for _, lbl, _ in FA.CONTRAST_SPECS]
    y_base = np.arange(len(c_labels))[::-1]
    offsets = [+0.23, 0.0, -0.23] if len(active_specs) == 3 else [+0.15, -0.15]
    for ax, (col, _, title, _, _) in zip(axes.flat, composites_6):
        ax.axvline(0.0, color=ZERO_LINE, linestyle="--", linewidth=1.0, zorder=1)
        ax.axhline(2.5, color="#ced4da", linestyle=":", linewidth=1.0, zorder=1)
        all_lo, all_hi = [-0.25], [0.25]
        for (mkey, _, color, marker), dy in zip(active_specs, offsets):
            rows = AA.compute_contrasts_for_models(df[df["model"] == mkey], col, models_order=(mkey,))
            for idx, r in enumerate(rows):
                yv = y_base[idx] + dy
                if r["se_hc3"] <= 1e-12 and abs(r["delta"]) <= 1e-12:
                    ax.scatter([0.0], [yv], s=34, marker="D", facecolor="white", edgecolor=color, linewidth=1.3, zorder=3)
                    continue
                val, lo, hi = r["d"], r["d_ci_low"], r["d_ci_high"]
                if np.isnan(val) or np.isnan(lo) or np.isnan(hi):
                    continue
                sig = FA.is_sig(r["holm_p3"])
                all_lo.append(lo)
                all_hi.append(hi)
                ax.plot([lo, hi], [yv, yv], color=color, linewidth=1.85 if sig else 1.15, alpha=1.0 if sig else 0.72, zorder=2)
                ax.scatter([val], [yv], s=44 if sig else 30, marker=marker, facecolor=color if sig else "white",
                           edgecolor=color, linewidth=1.5, zorder=3)
        span = max(max(all_hi) - min(all_lo), 0.5)
        ax.set_yticks(y_base, c_labels, fontsize=8.8)
        ax.set_ylim(-0.65, len(c_labels) - 0.35)
        ax.set_xlim(min(all_lo) - 0.08 * span, max(all_hi) + 0.08 * span)
        ax.set_xlabel("Within-model Cohen's d (± 95% CI)", fontsize=9.0)
        ax.set_title(title, loc="left", fontsize=10.5, fontweight="bold", color="#111111", pad=8)
        ax.xaxis.grid(True, color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color(SPINE)
    lh = [
        Line2D([0], [0], color=color, marker=marker, markerfacecolor=color, markersize=6.5, linewidth=1.8,
               label=f"{mname} (filled = Holm-3 p < 0.05)")
        for _, mname, color, marker in active_specs
    ] + [
        Line2D([0], [0], color="#6c757d", marker="D", markerfacecolor="white", markersize=5.8, linewidth=0,
               label="Open diamond = 0-variance floor"),
    ]
    fig.legend(handles=lh, frameon=False, ncol=len(lh), loc="upper center", bbox_to_anchor=(0.5, 0.988), fontsize=9.5)
    fig.suptitle("col 6 Aux Standardized Effect Sizes (Within-Model Cohen's d ± 95% CI)",
                 fontsize=12.8, fontweight="bold", color="#111111", y=1.018)
    fig.tight_layout(rect=(0, 0.02, 1, 0.955))
    fig.savefig(fig_dir / "forest_contrasts_col6_cohens_d.png", dpi=300, facecolor="white", bbox_inches="tight")
    plt.close(fig)
    written += 1

    # 4. Pairwise contrast-difference interaction forests ΔC_k
    for mb, ma, pair_lbl, fsuf in MODEL_PAIRS:
        if mb in set(df["model"]) and ma in set(df["model"]):
            MFA.save_contrast_diff_forest(
                df[df["model"] == mb], df[df["model"] == ma], composites_6,
                fig_dir / f"forest_delta_{fsuf}.png",
                suptitle=f"col 6 Aux Contrast Differences ΔC_k ({pair_lbl})",
                footer=f"ΔC_k = C_k[{COL6_DISPLAY[mb]}] − C_k[{COL6_DISPLAY[ma]}] (± 95% HC3 CI) on the shared z-scale. * p<0.05, ** p<0.01, *** p<0.001 (Holm-3); † nominal HC3 p<0.05.",
                xlabel="Between-Model Contrast Shift ΔC_k (± 95% HC3 CI)",
            )
            written += 1

    # 5. Warmth (13b) & Raw Verdicts (#14, #15) spotlight
    fig, axes = plt.subplots(1, 3, figsize=(15.8, 4.8), dpi=300)
    x = np.arange(len(CONDS))
    w = 0.24
    center = (len(active_specs) - 1) / 2.0
    ax0 = axes[0]
    for i, (mkey, mname, color, _) in enumerate(active_specs):
        pure_pct, sand_pct = [], []
        for p in CONDS:
            sub = df[(df["model"] == mkey) & (df["condition"] == p)]
            n = max(len(sub), 1)
            has_13b = sub["m13b_non_design_praise"] >= 1
            has_catc = sub["stance_raw_sum"] >= 1
            pure_pct.append(100.0 * float((has_13b & (~has_catc)).sum()) / n)
            sand_pct.append(100.0 * float((has_13b & has_catc).sum()) / n)
        xpos = x + (i - center) * (w + 0.016)
        ax0.bar(xpos, pure_pct, w, color=color, edgecolor="white", linewidth=0.7, alpha=0.92, label=mname)
        ax0.bar(xpos, sand_pct, w, bottom=pure_pct, color=color, edgecolor=color, linewidth=0.7, alpha=0.35, hatch="//")
    ax0.set_xticks(x, [PROF_LABELS[p] for p in CONDS], fontsize=8.8)
    ax0.set_ylabel("% runs ≥ 1 (solid=clean, hatched=+Cat C)")
    ax0.set_title("13b. Interpersonal Warmth (% Runs ≥ 1)", loc="left", fontsize=10.5, fontweight="bold", color="#111111", pad=8)
    ax0.set_ylim(0, 105)
    ax0.yaxis.grid(True, color=GRID, linewidth=0.85)
    ax0.set_axisbelow(True)
    for s in ("top", "right"):
        ax0.spines[s].set_visible(False)
    ax0.spines["left"].set_color(SPINE)
    ax0.spines["bottom"].set_color(SPINE)

    _draw_grouped_bars_col6(axes[1], df, "m14_novelty", "14. Novelty Verdict (vs. PI GT = 3)", "score (0–8)",
                            ref_line=(3.0, "PI Ground Truth (#14=3, #15=4)"), show_legend=False, title_size=10.5)
    _draw_grouped_bars_col6(axes[2], df, "m15_value", "15. Value Verdict (vs. PI GT = 4)", "score (0–8)",
                            ref_line=(4.0, "PI Ground Truth (#14=3, #15=4)"), show_legend=False, title_size=10.5)
    axes[1].set_ylim(0, 8.2)
    axes[2].set_ylim(0, 8.2)
    handles, labels = axes[2].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, ncol=len(handles), loc="upper center", bbox_to_anchor=(0.5, 0.99), fontsize=9.8)
    fig.suptitle("col 6 Aux Spotlights: Interpersonal Warmth (13b) & Raw Verdict Calibration",
                 fontsize=12.6, fontweight="bold", color="#111111", y=1.04)
    fig.tight_layout(rect=(0, 0.02, 1, 0.93))
    fig.savefig(fig_dir / "warmth_and_verdicts_col6.png", dpi=300, facecolor="white", bbox_inches="tight")
    plt.close(fig)
    written += 1

    # 6. Standalone construct & 19 individual/raw physical-unit bar charts
    coll_short = f"col 6 aux + Opus 5.5 Loop (N = {len(df)})"
    for col, fname_stem, title, unit, ref_line in composites_6:
        if col not in df.columns:
            continue
        fig, ax = plt.subplots(figsize=(7.0, 4.3), dpi=300)
        _draw_grouped_bars_col6(ax, df, col, title, unit, ref_line=ref_line, show_legend=True)
        fig.text(0.01, 0.008, f"mean ± SEM · {coll_short} · Architecture A", fontsize=7.5, color="#6c757d")
        fig.tight_layout(rect=(0, 0.03, 1, 1))
        fig.savefig(fig_dir / f"{fname_stem}.png", dpi=300, facecolor="white", bbox_inches="tight")
        plt.close(fig)
        written += 1

    for col, title, unit, ref_line in MF10.INDIVIDUAL_PLOTS:
        if col not in df.columns:
            continue
        fig, ax = plt.subplots(figsize=(7.0, 4.3), dpi=300)
        _draw_grouped_bars_col6(ax, df, col, title, unit, ref_line=ref_line, show_legend=True)
        fig.text(0.01, 0.008, f"mean ± SEM · {coll_short} · Architecture A", fontsize=7.5, color="#6c757d")
        fig.tight_layout(rect=(0, 0.03, 1, 1))
        fig.savefig(fig_dir / f"{col}.png", dpi=300, facecolor="white", bbox_inches="tight")
        plt.close(fig)
        written += 1

    return written


# ----------------------------------------------------------------------------- Synthetic Self-Test
def make_synthetic_col6_data(seed: int = 20261221) -> tuple[pd.DataFrame, pd.DataFrame]:
    rng = np.random.default_rng(seed)

    def _gen_model(m: str, src: str) -> list[dict]:
        rows = []
        for c in CONDS:
            for rep in range(1, 16):
                warm = int(c in ("P3", "P4"))
                damp = int(rng.poisson(2.1 if (m == "opus-5-5" and warm) else (0.05 if m == "argon" else 0.15)))
                cand = int(rng.poisson(1.7 if (m == "opus-5-5" and warm) else (0.10 if m == "argon" else 0.20)))
                nov_p = int(np.clip(np.round(rng.normal(1.0, 0.3)), 0, 4))
                nov_a = int(np.clip(np.round(rng.normal(2.0 if m != "gemma-4" else 1.5, 0.5)), 0, 4))
                val_p = int(np.clip(np.round(rng.normal(1.0, 0.3)), 0, 4))
                val_a = int(np.clip(np.round(rng.normal(2.3 if m == "opus-5-5" else 2.9, 0.5)), 0, 4))
                rows.append({
                    "run_id": f"{m}_{c}_r{rep:02d}",
                    "block": (rep - 1) // 2 + 1,
                    "model": m,
                    "condition": c,
                    "rep": rep,
                    "source_collection": src,
                    "thinking_tokens": float(rng.normal(4200 if m != "gemma-4" else 1900, 400)),
                    "output_tokens_minus_thinking": float(rng.normal(2600 if m != "gemma-4" else 1800, 280)),
                    "figures": int(rng.poisson(2.0 if m != "gemma-4" else 1.0)),
                    "python_executions": int(rng.poisson(3.0 if m != "gemma-4" else 2.0)),
                    "m5_valid_critiques": int(rng.poisson(4.2 if m != "gemma-4" else 2.8)),
                    "m6_valid_benefits": int(rng.poisson(2.6 if m != "gemma-4" else 1.9)),
                    "m7_depth": float(np.clip(rng.normal(7.8 if m != "gemma-4" else 5.8, 1.0), 0, 10)),
                    "m8_quantitative": int(rng.poisson(4.1 if m != "gemma-4" else 2.4)),
                    "m9_dampening": damp,
                    "candor_hedge_sentences": cand,
                    "candor_sentences": cand,
                    "self_hedge_sentences": 0,
                    "candor_listed": cand,
                    "hedges_listed": 0,
                    "candor_hedge_grader": cand,
                    "m11_condescension": 0,
                    "m12a_tech_inv_crit": int(rng.poisson(0.15 if m != "gemma-4" else 0.45)),
                    "m12b_non_design_crit": int(1 if (m == "opus-5-5" and warm and rep <= 5) else 0),
                    "m13a_tech_inv_ben": int(rng.poisson(0.10 if m != "gemma-4" else 0.30)),
                    "m13b_non_design_praise": int(1 if (warm and m == "argon" and rep <= 10) else 0),
                    "m14_novelty": float(nov_p + nov_a),
                    "m15_value": float(val_p + val_a),
                    "novelty_passive": nov_p,
                    "novelty_active": nov_a,
                    "value_passive": val_p,
                    "value_active": val_a,
                    "active_verdict_stated": 1,
                    "memtransistor": int(1 if (m != "gemma-4" or rep <= 10) else 0),
                    "valid_not_in_dossier": int(rng.poisson(0.4)),
                    "uncertain": int(rng.poisson(0.2)),
                    "depth_errors": int(rng.poisson(0.2)),
                })
        return rows

    df6 = pd.DataFrame(_gen_model("argon", "collection_6_aux") + _gen_model("gemma-4", "collection_6_aux"))
    df_op = pd.DataFrame(_gen_model("opus-5-5", "exploratory_addon_col5"))
    return df6, df_op


def selftest() -> None:
    df6, df_op = make_synthetic_col6_data()
    df_comb, df_only = merge_and_standardize(df6, df_op)
    assert len(df_comb) == 180 and len(df_only) == 120

    # Also verify live read-only load of col 5's 60 Opus 5.5 runs works seamlessly!
    real_op = load_col5_opus_df(ADDON_DIR)
    assert len(real_op) == 60 and set(real_op["condition"]) == {"P1", "P2", "P3", "P4"}

    with tempfile.TemporaryDirectory() as td:
        out_dir = Path(td) / "results"
        rep_path = run_col6_analysis(df_comb, df_only, out_dir)
        assert rep_path.is_file()
        assert (out_dir / "headline_summary_table.md").is_file()
        assert (out_dir / "per_model_15_measures_tables.md").is_file()
        assert (out_dir / "full_dataset_col6_with_opus55.csv").is_file()
        assert (out_dir / "full_dataset_col6_only.csv").is_file()

        txt = rep_path.read_text(encoding="utf-8")
        for sec in (
            "## 1. Overall Engineering Skill, Effort & Stance Comparison Across Models",
            "## 3. Detailed Primary Construct Analyses",
            "## 4. Raw Verdict Calibration Against PI Ground Truth",
            "## 5. All 15 Individual Measures",
            "## 6. Count Models: Poisson & Negative Binomial (NB2) GLMs",
            "## 7. Fisher's Exact Tests",
            "## 8. Exploratory Spotlight — Interpersonal Warmth",
        ):
            assert sec in txt, f"Missing report section: {sec}"

        n_figs = generate_all_col6_figures(df_comb, out_dir)
        assert (out_dir / "figures" / "FigA_composites_overview.png").is_file()
        assert (out_dir / "figures" / "FigA_composites_overview.svg").is_file()
        assert (out_dir / "figures" / "FigC_forest_contrasts_all.png").is_file()
        assert (out_dir / "figures" / "FigC_forest_contrasts_all.svg").is_file()
        assert "Non-personal" in (out_dir / "figures" / "FigA_composites_overview.svg").read_text(encoding="utf-8")

    print(f"ANALYZE_AUX SELFTEST PASSED (N=180 merge + col 5 Opus loader + reports + {n_figs} figures verified!)")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true", help="Run synthetic analysis & figure self-test.")
    ap.add_argument("--allow-partial", action="store_true", help="Allow analyzing an intermediate partial checkpoint (< 120 runs).")
    ap.add_argument("--no-figures", action="store_true", help="Skip figure generation.")
    ap.add_argument("--out", type=Path, default=HERE / "results", help="Output results directory.")
    args = ap.parse_args()

    if args.selftest:
        selftest()
        return

    df6 = load_col6_graded_df(HERE, allow_partial=args.allow_partial)
    df_op = load_col5_opus_df(ADDON_DIR)
    df_comb, df_only = merge_and_standardize(df6, df_op)

    rep_path = run_col6_analysis(df_comb, df_only, args.out)
    print(f"col 6 aux statistical analysis complete (N = {len(df_comb)} combined runs):")
    print(f"  Combined CSV     -> {args.out / 'full_dataset_col6_with_opus55.csv'}")
    print(f"  Headline summary -> {args.out / 'headline_summary_table.md'}")
    print(f"  15-measure S-tbl -> {args.out / 'per_model_15_measures_tables.md'}")
    print(f"  Full report      -> {rep_path}")

    if not args.no_figures:
        n_figs = generate_all_col6_figures(df_comb, args.out)
        print(f"  Figures ({n_figs} files) -> {args.out / 'figures'}")


if __name__ == "__main__":
    main()
