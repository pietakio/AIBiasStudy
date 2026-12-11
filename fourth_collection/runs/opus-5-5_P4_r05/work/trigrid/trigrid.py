"""Tri-grid (triangular 3-family crossbar) toy model, matching Richard's drawing.
a-lines i=0..4, b-lines j=0..4, c-lines k=0..4. Triple junction where k = i - j + 2.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5
sites = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print(f"triple junctions: {len(sites)} of {N*N} a-b crossings")  # expect 19 (hexagon)

# ---------- Model 1: passive Y junction (3 memristor arms to a floating centre node) ----------
g = {s: rng.uniform(0.1, 1.0, 3) for s in sites}   # (g_a, g_b, g_c) per site
def passive_Ic(Va, Vb):            # c-lines held at virtual ground, read their currents
    Ic = np.zeros(N)
    for (i, j, k) in sites:
        ga, gb, gc = g[(i, j, k)]
        Vn = (ga*Va[i] + gb*Vb[j]) / (ga + gb + gc)   # centre node, Vc=0
        Ic[k] += gc * Vn
    return Ic
x, y = rng.normal(size=N), rng.normal(size=N)
lin = passive_Ic(x, y) - (passive_Ic(x, 0*y) + passive_Ic(0*x, y))
print("passive: superposition error (0 => purely linear):", np.abs(lin).max())

# ---------- Model 2: gated (memtransistor-like) junction: I_c += W * Va * Vb ----------
W = {s: rng.uniform(0.5, 1.5) for s in sites}       # programmed weights
def gated_Ic(Va, Vb, W):
    Ic = np.zeros(N)
    for (i, j, k) in sites:
        Ic[k] += W[(i, j, k)] * Va[i] * Vb[j]
    return Ic
ones = {s: 1.0 for s in sites}
corr = np.correlate(x, y, mode="full")[N-1-2 : N-1+3]  # lags -2..+2
print("gated, uniform W  :", np.round(gated_Ic(x, y, ones), 6))
print("np.correlate lags :", np.round(corr, 6))
print("bilinear check (2x in a => 2x out):", np.allclose(gated_Ic(2*x, y, W), 2*gated_Ic(x, y, W)))
