"""Tri-grid (three wire families at 60 deg) -- structural and circuit checks.
Indexing follows the sketch: a_i (red), b_j (yellow), c_k (green), N = 5 per family.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5; off = (N - 1) // 2

# ---- 1. Incidence structure read off the sketch: c_k passes through (a_i, b_j) iff k = i - j + off
triple = [(i, j, i - j + off) for i in range(N) for j in range(N) if 0 <= i - j + off < N]
print("triple points:", len(triple), "| pairwise-only a-b crossings:", N*N - len(triple))
print("total pairwise crossings (all 3 pair types):", 3*N*N, "on", 3*N, "wires")
# partial-Latin-square property: any two indices fix the third
assert len({(i, j) for i, j, k in triple}) == len({(i, k) for i, j, k in triple}) == len({(j, k) for i, j, k in triple}) == len(triple)

# ---- 2. Passive two-terminal devices on every pairwise crossing -> complete tripartite graph K_{N,N,N}
Gab, Gac, Gbc = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))
Z = np.zeros((N, N))
W = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])     # weighted adjacency
L = np.diag(W.sum(1)) - W                                              # nodal conductance matrix (Laplacian)
Va, Vb = rng.normal(size=N), rng.normal(size=N)

# Mode 1: A, B driven, C at virtual ground. Current INTO the C amplifiers:
V = np.concatenate([Va, Vb, np.zeros(N)])
Ic = -(L @ V)[2*N:]
print("\nMode 1  max|Ic - (Gac^T Va + Gbc^T Vb)| =", np.abs(Ic - (Gac.T @ Va + Gbc.T @ Vb)).max())

# Mode 2: A driven, B at virtual ground, C floating (KCL solved by the physics)
Dc = np.diag(Gac.sum(0) + Gbc.sum(0))
Vc = np.linalg.solve(Dc, Gac.T @ Va)               # conductance-weighted average
V = np.concatenate([Va, np.zeros(N), Vc])
Ib = -(L @ V)[N:2*N]
Geff = Gab.T + Gbc @ np.linalg.inv(Dc) @ Gac.T     # Schur complement
print("Mode 2  max|Ib - Geff Va|               =", np.abs(Ib - Geff @ Va).max())
print("        KCL residual on floating C      =", np.abs((L @ V)[2*N:]).max())
# bottleneck: fewer floating wires -> rank-limited correction
for Nc in (1, 2, 3):
    corr = Gbc[:, :Nc] @ np.linalg.inv(np.diag(Gac[:, :Nc].sum(0) + Gbc[:, :Nc].sum(0))) @ Gac[:, :Nc].T
    print(f"        N_c = {Nc} floating wires -> rank of indirect path = {np.linalg.matrix_rank(corr)}")

# ---- 3. Multiplying (three-terminal) element at each triple point: I into c_k = w_ij * Va_i * Vb_j
w = np.ones((N, N))
Ic3 = np.zeros(N)
for i, j, k in triple:
    Ic3[k] += w[i, j] * Va[i] * Vb[j]
xc = np.correlate(Va, Vb, mode="full")             # lags -(N-1) .. (N-1); lag = i - j
print("\nMode 3  max|Ic - xcorr(Va,Vb)[lags -2..2]| =", np.abs(Ic3 - xc[(N-1)-off:(N-1)+off+1]).max())
# equivalently polynomial multiplication with one input index-reversed
print("        same as np.convolve(Va, Vb[::-1]) central coeffs:",
      np.allclose(Ic3, np.convolve(Va, Vb[::-1])[(N-1)-off:(N-1)+off+1]))
