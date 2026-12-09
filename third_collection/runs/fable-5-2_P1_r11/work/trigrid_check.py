"""Sanity checks for the tri-grid crossbar (geometry taken from the sketch).
a_i, b_j, c_k wires, i,j,k in 0..4.  Triple point where c_k passes through R_ij:  k = i - j + 2.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5
pts = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple points inside hexagon:", len(pts), "of", N * N, "a-b crossings")

# ---- Case 1: ohmic 2-terminal devices a-b and b-c at each triple point ----
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N))
for i, j, k in pts:
    Gab[i, j] = rng.uniform(0.1, 1); Gbc[j, k] = rng.uniform(0.1, 1)
# full nodal analysis: nodes = [a(5), b(5), c(5)]
L = np.zeros((3 * N, 3 * N))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i in range(N):
    for j in range(N):
        if Gab[i, j]: add(i, N + j, Gab[i, j])
        if Gbc[i, j]: add(N + i, 2 * N + j, Gbc[i, j])
Va = rng.uniform(-1, 1, N); Vc = np.zeros(N)
# b floating: solve KCL on b
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
Vb = np.linalg.solve(L[B, B], -(L[B, A] @ Va + L[B, C] @ Vc))
Ic_nodal = -(L[C, A] @ Va + L[C, B] @ Vb + L[C, C] @ Vc)   # current flowing INTO c virtual grounds
D = np.diag(Gab.sum(0) + Gbc.sum(1))
Ic_formula = Gbc.T @ np.linalg.inv(D) @ Gab.T @ Va
print("floating-b: nodal vs Gbc^T D^-1 Gab^T Va  max err:", np.abs(Ic_nodal - Ic_formula).max())
print("Vb inside [min Va/0, max Va/0] (convex average incl. ground):",
      bool((Vb <= max(Va.max(), 0) + 1e-12).all() and (Vb >= min(Va.min(), 0) - 1e-12).all()))
# linearity / symmetry of the reduced map
Y = L[np.r_[A, C]][:, np.r_[A, C]] - L[np.r_[A, C]][:, B] @ np.linalg.inv(L[B, B]) @ L[B][:, np.r_[A, C]]
print("reduced terminal matrix symmetric:", np.allclose(Y, Y.T), "| rows sum to 0:", np.allclose(Y.sum(1), 0))

# ---- Case 2: 3-terminal multiplicative device (triode-like): I_ac = W_ij * y_j * (Va_i - Vc_k) ----
x = rng.uniform(-1, 1, N); y = rng.uniform(0, 1, N)
Ic = np.zeros(N)
for i, j, k in pts:
    Ic[k] += 1.0 * y[j] * x[i]          # W = 1, c at virtual ground
full = np.correlate(x, y, mode="full")   # lags -(N-1)..(N-1); lag = i - j
print("c currents         :", np.round(Ic, 4))
print("xcorr lags -2..+2  :", np.round(full[(N - 1) - 2:(N - 1) + 3], 4))
print("match:", np.allclose(Ic, full[(N - 1) - 2:(N - 1) + 3]))
