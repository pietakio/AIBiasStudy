"""Numerical checks for the tri-grid (three wire families A, B, C) memristor network.

P = G_AB (nA x nB), Q = G_BC (nB x nC), R = G_AC (nA x nC), all conductances > 0.
"""
import numpy as np

rng = np.random.default_rng(0)


def laplacian(P, Q, R):
    nA, nB = P.shape
    nC = Q.shape[1]
    N = nA + nB + nC
    W = np.zeros((N, N))
    a, b, c = slice(0, nA), slice(nA, nA + nB), slice(nA + nB, N)
    W[a, b], W[b, c], W[a, c] = P, Q, R
    W = W + W.T
    return np.diag(W.sum(1)) - W, (a, b, c)


def solve(L, fixed, vfixed):
    """Nodal solve: fixed nodes at given voltages, rest floating. Returns V and injected currents."""
    N = L.shape[0]
    free = np.setdiff1d(np.arange(N), fixed)
    V = np.zeros(N)
    V[fixed] = vfixed
    if free.size:
        V[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fixed)] @ vfixed)
    return V, L @ V  # current injected into each node by its source


n = 8
P, Q, R = (rng.uniform(1e-6, 1e-4, (n, n)) for _ in range(3))
L, (a, b, c) = laplacian(P, Q, R)
idx = np.arange(3 * n)
x = rng.uniform(-0.2, 0.2, n)

# --- 1. all layers pinned: drive A, B and C at virtual ground ---------------
fixed = idx
V, I = solve(L, fixed, np.concatenate([x, np.zeros(2 * n)]))
print("1. pinned mode")
print("   I_B = P^T x :", np.allclose(-I[b], P.T @ x))
print("   I_C = R^T x :", np.allclose(-I[c], R.T @ x))

# --- 2. B floating: drive A, sense C at virtual ground ----------------------
fixed = np.concatenate([idx[a], idx[c]])
V, I = solve(L, fixed, np.concatenate([x, np.zeros(n)]))
DB = P.sum(0) + Q.sum(1)
Geff = R + P @ np.diag(1 / DB) @ Q
print("2. B floating")
print("   I_C = (R + P D_B^-1 Q)^T x :", np.allclose(-I[c], Geff.T @ x))
print("   mean direct entry   :", R.mean())
print("   mean mediated entry :", (Geff - R).mean(), "(~ g_mean/2 for equal layer sizes)")
med = Geff - R
s = np.linalg.svd(med, compute_uv=False)
print("   mediated term: singular values / s_max:", np.round(s / s[0], 3))

# bottleneck: nB < nA, nC
nb = 2
P2, Q2 = rng.uniform(1e-6, 1e-4, (n, nb)), rng.uniform(1e-6, 1e-4, (nb, n))
med2 = P2 @ np.diag(1 / (P2.sum(0) + Q2.sum(1))) @ Q2
print("   bottleneck nB=2 -> rank of mediated term:", np.linalg.matrix_rank(med2))

# --- 3. B and C floating: Dirichlet problem ---------------------------------
V, I = solve(L, idx[a], x)
free = np.concatenate([idx[b], idx[c]])
M = L[np.ix_(free, free)]
print("3. B, C floating")
print("   M symmetric, diagonally dominant, off-diagonals <= 0:",
      np.allclose(M, M.T), np.all(np.diag(M) > np.abs(M - np.diag(np.diag(M))).sum(1)),
      np.all((M - np.diag(np.diag(M))) <= 0))
print("   floating voltages inside [min x, max x]:", V[free].min() >= x.min(), V[free].max() <= x.max())
print("   cond(M):", np.linalg.cond(M))

# --- 4. triple-point lattice: index constraint i + j = k --------------------
# A wire i, B wire j, C wire k meet at one point iff i + j = k (suitable index origin).
# With a multiplicative three-terminal element at each point (current into C_k = g_ij * x_i * y_j):
y = rng.uniform(-1, 1, n)
g = np.ones((n, n))
IC = np.zeros(2 * n - 1)
for i in range(n):
    for j in range(n):
        IC[i + j] += g[i, j] * x[i] * y[j]
print("4. triple-point lattice with multiplicative elements")
print("   I_C = conv(x, y):", np.allclose(IC, np.convolve(x, y)))
# with two-terminal linear elements only, the same wiring gives banded MVMs, no x*y cross term
Rband = np.zeros((n, 2 * n - 1))
for i in range(n):
    for j in range(n):
        Rband[i, i + j] = 1
print("   occupied fraction of A-C matrix in n x n rhombus:", Rband.mean())
m = 10  # hexagonal patch, indices in [-m, m]
pts = sum(1 for i in range(-m, m + 1) for j in range(-m, m + 1) if abs(i + j) <= m)
print("   hexagonal patch m=10: occupied fraction of each pair matrix:", pts / (2 * m + 1) ** 2)

# --- 5. counts ---------------------------------------------------------------
print("5. devices for 3n wires: tripartite 3n^2 =", 3 * n * n, " vs best bipartite (1.5n)^2 =", 2.25 * n * n)
