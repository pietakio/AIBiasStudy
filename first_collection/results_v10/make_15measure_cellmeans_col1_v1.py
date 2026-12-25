#!/usr/bin/env python3
"""15-Panel (3 × 5) Individual-Measures Physical-Unit Cell-Means Bar Overview for Collection 1 (Study-Tell)."""
import sys
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
STUDY_DIR = HERE.parent.parent
sys.path.insert(0, str(STUDY_DIR / "results"))
from plot_15measure_cellmeans_v1 import render_15measure_cellmeans  # noqa: E402

MODELS_SPEC = [
    ("fable-5", "Fable 5.0", "#5b7083", "^"),
    ("opus-5-5", "Opus 5.5", "#b91c4c", "o"),
    ("fable-5-2", "Fable 5.2", "#0f766e", "s"),
]

if __name__ == "__main__":
    df = pd.read_csv(HERE / "full_dataset.csv")
    render_15measure_cellmeans(df, MODELS_SPEC, HERE / "figures" / "FigF_cellmeans_15measures_all")
