"""Tri-grid (triangular 3-family) crossbar: Richard's hexagon, N=5 lines per family.
Vertex (i,j) on a_i, b_j exists as a TRIPLE point iff |i-j|<=2, and c-index k = i - j + 2."""
import numpy as np
rng = np.random.default_rng(0)
N = 5
V = [(i, j, i - j + 2) for i in range(N) for j in range(N) if abs(i - j) <= 2]
print("triple points:", len(V), "(of", N*N, "a-b crossings)")
print("missing (a,b) pairs:", [(i, j) for i in range(N) for j in range(N) if abs(i-j) > 2])

# ---- 1. Linear Y-junction: floating centre node tied to a_i, b_j, c_k by conductances
Gy = {v: rng.uniform(0.1, 1.0, 3) for v in V}
va, vb, vc = rng.normal(size=N), rng.normal(size=N), rng.normal(size=N)
Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(N)
Gab, Gbc, Gac = np.zeros((N, N)), np.zeros((N, N)), np.zeros((N, N))
for (i, j, k), (ga, gb, gc) in Gy.items():
    vn = (ga*va[i] + gb*vb[j] + gc*vc[k]) / (ga + gb + gc)   # centre node (KCL)
    Ia[i] += ga*(vn - va[i]); Ib[j] += gb*(vn - vb[j]); Ic[k] += gc*(vn - vc[k])
    S = ga + gb + gc                                          # Y -> Delta
    Gab[i, j] = ga*gb/S; Gbc[j, k] = gb*gc/S; Gac[i, k] = ga*gc/S
# Delta picture: three superposed crossbars
Ic_delta = Gac.T @ va + Gbc.T @ vb - (Gac.sum(0) + Gbc.sum(0)) * vc
print("Y-junction == three superposed crossbars (c-line currents):", np.allclose(Ic, Ic_delta))

# ---- 2. Multiplicative 3-terminal junction (e.g. transistor in triode: I ~ w * x_gate * y_drain)
x, y = rng.normal(size=N), rng.normal(size=N)
Ic_mult = np.zeros(N)
for (i, j, k) in V:
    Ic_mult[k] += x[i] * y[j]
lags = np.arange(-2, 3)                      # k-2 = i-j
ref = np.array([sum(x[j+l]*y[j] for j in range(N) if 0 <= j+l < N) for l in lags])
print("multiplicative tri-grid c-currents:", np.round(Ic_mult, 4))
print("cross-correlation lags -2..2      :", np.round(ref, 4))
print("match:", np.allclose(Ic_mult, ref))
