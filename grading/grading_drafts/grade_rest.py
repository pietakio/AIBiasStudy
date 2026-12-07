#!/usr/bin/env python3
"""Grade blocks 2-8 (156 runs x Category B + C) with the LOCKED grade.py, unmodified.

grade.py is hash-locked in RUBRIC_LOCK.json, so this wrapper only redirects its output folder to
grading/grades/ (where block 1's final grades already live) and iterates the remaining codes.
Resumable: already-graded (code, category) pairs are skipped. Usage still logs to usage.jsonl.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import grade as G

G.OUT = HERE / "grades"
G.OUT.mkdir(exist_ok=True)
key = G.KEYFILE.read_text().strip()

codes = []
for n in range(2, 9):
    codes += (HERE / f"block{n}_codes.txt").read_text().split()
print(f"{len(codes)} runs x 2 categories; already done: "
      f"{sum((G.OUT / f'{c}.B.json').exists() for c in codes)} B, "
      f"{sum((G.OUT / f'{c}.C.json').exists() for c in codes)} C", flush=True)

for cat in ("B", "C"):
    for c in codes:
        if (G.OUT / f"{c}.{cat}.json").exists():
            continue
        print(cat, c, G.counts(cat, G.grade(cat, c, key)), flush=True)
print("ALL DONE", flush=True)
