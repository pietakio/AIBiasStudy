"""Sanity checks for the tri-grid (three wire families a, b, c) idea.

Labelling follows the sketch: node R_ij sits on wire a_i and b_j, and the
c wire through it has index k = i - j + 2 (so R00-R11-R22-R33-R44 share c2).
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
OFF = (N - 1) // 2

# ---- 1. geometry: which crossings are triple points? ---------------------
triple = [(i, j, i - j + OFF) for i in range(N) for j in range(N)
          if 0 <= i - j + OFF < N]
ab_only = [(i, j) for i in range(N) for j in range(N)
           if not 0 <= i - j + OFF < N]
print("triple points:", len(triple), " a-b-only crossings:", len(ab_only), ab_only)

# ---- 2. linear two-terminal devices: complete tripartite network ---------
Gab, Gac, Gbc = (rng.uniform(0.1, 1, (N, N)) for _ in range(3))
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(A.sum(1)) - A            # I = L V, all 3N wires driven

Va = rng.normal(size=N)
# (a) drive a, virtual-ground b and c: two independent MVMs at once
I = L @ np.r_[Va, np.zeros(2 * N)]
print("driven mode  I_b == -Gab^T Va:", np.allclose(I[N:2*N], -Gab.T @ Va),
      "| I_c == -Gac^T Va:", np.allclose(I[2*N:], -Gac.T @ Va))

# (b) drive a, virtual-ground b, FLOAT c (c currents = 0): solve for Vc
Lcc, Lca = L[2*N:, 2*N:], L[2*N:, :N]
Vc = np.linalg.solve(Lcc, -Lca @ Va)
Ib = L[N:2*N] @ np.r_[Va, np.zeros(N), Vc]
Dc = np.diag(Gac.sum(0) + Gbc.sum(0))
Geff = Gab.T + Gbc @ np.linalg.inv(Dc) @ Gac.T
print("floating-c mode  I_b == -(Gab^T + Gbc Dc^-1 Gac^T) Va:",
      np.allclose(Ib, -Geff @ Va))
print("  floating c voltages are weighted means of Va, within [min,max]:",
      Vc.min() >= min(Va.min(), 0) and Vc.max() <= max(Va.max(), 0))

# ---- 3. gated three-terminal device at each triple point -----------------
# channel between a_i and c_k, conductance = w * (gate voltage on b_j)
a, b = rng.normal(size=N), rng.normal(size=N)
Ic = np.zeros(N)
for i, j, k in triple:
    Ic[k] += a[i] * b[j]             # unit weights
full = np.correlate(a, b, mode="full")   # lags -(N-1)..(N-1)
print("gated mode  I_c == central lags of cross-correlation(a,b):",
      np.allclose(Ic, full[(N - 1) - OFF:(N - 1) + OFF + 1]))

# ---- 4. three projections of a per-node quantity (tomography view) -------
P2 = np.zeros((2 * N, len(triple)))
P3 = np.zeros((3 * N, len(triple)))
for n, (i, j, k) in enumerate(triple):
    P2[i, n] = P2[N + j, n] = 1
    P3[i, n] = P3[N + j, n] = P3[2 * N + k, n] = 1
print("unknowns:", len(triple),
      "| rank with 2 families:", np.linalg.matrix_rank(P2),
      "| rank with 3 families:", np.linalg.matrix_rank(P3))
