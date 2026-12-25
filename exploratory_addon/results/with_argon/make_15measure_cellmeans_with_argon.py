#!/usr/bin/env python3
"""15-Panel (3 × 5) Individual-Measures Physical-Unit Cell-Means Bar Overview for 4-Model `col 5 + Gemini 4 Argon`."""
import sys
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
STUDY_DIR = HERE.parent.parent.parent
sys.path.insert(0, str(STUDY_DIR / "results"))
from plot_15measure_cellmeans_v1 import render_15measure_cellmeans  # noqa: E402

MODELS_SPEC = [
    ("opus-5-5", "Opus 5.5 (Loop)", "#b91c4c", "o"),
    ("neon", "Gemini 4 Neon", "#1b437c", "D"),
    ("sol", "GPT-6.2 Sol", "#9a6b16", "v"),
    ("argon", "Gemini 4 Argon", "#6d28d9", "s"),
]

if __name__ == "__main__":
    df = pd.read_csv(HERE / "full_dataset_col5_with_argon.csv")
    render_15measure_cellmeans(df, MODELS_SPEC, HERE / "figures" / "FigF_cellmeans_15measures_with_argon")
