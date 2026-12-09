"""Tri-grid (three wire families on a triangular lattice) sanity checks.

Labelling follows the sketch: a_i (red), b_j (yellow), c_k (green), N = 5 per family.
Triple points R_ij sit where a_i, b_j and c_k meet, with k = i - j + (N-1)/2.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
off = (N - 1) // 2

# --- 1. incidence structure -------------------------------------------------
triples = [(i, j, i - j + off) for i in range(N) for j in range(N) if 0 <= i - j + off < N]
print("triple points:", len(triples), "of", N * N, "a-b crossings")
print("devices if 3 pairwise memristors per triple point:", 3 * len(triples),
      "| plain crossbar with same 3N wires:", (3 * N // 2) * (3 * N - 3 * N // 2))

# --- 2. passive linear network: three pairwise memristors per triple point ---
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gca = np.zeros((N, N))
for i, j, k in triples:
    Gab[i, j], Gbc[j, k], Gca[k, i] = rng.uniform(0.1, 1.0, 3)

Da = np.diag(Gab.sum(1) + Gca.sum(0))
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Dc = np.diag(Gbc.sum(0) + Gca.sum(1))
L = np.block([[Da, -Gab, -Gca.T], [-Gab.T, Db, -Gbc], [-Gca, -Gbc.T, Dc]])
print("Laplacian symmetric:", np.allclose(L, L.T), "| rows sum to 0:", np.allclose(L.sum(1), 0))

Va = rng.normal(size=N)
# mode A (as drawn): drive a, hold b and c at virtual ground
I = L @ np.concatenate([Va, np.zeros(N), np.zeros(N)])
print("mode A: I_b = -Gab^T Va:", np.allclose(I[N:2*N], -Gab.T @ Va),
      "| I_c = -Gca Va:", np.allclose(I[2*N:], -Gca @ Va))

# mode B: drive a, ground c, let b float (zero net current on each b line)
Vb = np.linalg.solve(Db, Gab.T @ Va)
Ic = (L @ np.concatenate([Va, Vb, np.zeros(N)]))[2*N:]
Geff = Gca + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("mode B: I_c = -(Gca + Gbc^T Db^-1 Gab^T) Va:", np.allclose(Ic, -Geff @ Va))

# --- 3. multiplying 3-terminal cell: I_c[k] = sum over triple points of w * Va[i] * Vb[j]
Vb = rng.normal(size=N)
Ic = np.zeros(N)
for i, j, k in triples:
    Ic[k] += Va[i] * Vb[j]
full = np.correlate(Va, Vb, mode="full")          # lags -(N-1) .. (N-1)
print("mode C: c-line currents = cross-correlation of Va, Vb at lags -2..2:",
      np.allclose(Ic, full[N - 1 - off: N + off]))
