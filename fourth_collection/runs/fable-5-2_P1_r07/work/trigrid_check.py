"""Sanity checks for the tri-grid (three wire families on a triangular lattice).
Labels follow the sketch: R_ij sits where a_i crosses b_j; c_k passes through it iff k = i - j + 2."""
import numpy as np
rng = np.random.default_rng(0)
N = 5
kof = lambda i, j: i - j + 2
J = [(i, j, kof(i, j)) for i in range(N) for j in range(N) if 0 <= kof(i, j) < N]
print("a-b crossings:", N * N, " triple points:", len(J))

# --- Regime 1: linear two-terminal devices between each pair of wires at each triple point
Gab, Gbc, Gac = np.zeros((N, N)), np.zeros((N, N)), np.zeros((N, N))
for i, j, k in J:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1, 3)
# full nodal (Laplacian) matrix, node order A, B, C
W = np.block([[np.zeros((N, N)), Gab, Gac], [Gab.T, np.zeros((N, N)), Gbc], [Gac.T, Gbc.T, np.zeros((N, N))]])
L = np.diag(W.sum(1)) - W
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
Va = rng.normal(size=N)
# drive A, ground C, leave B floating -> solve KCL on B
Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)
Ic = L[C, A] @ Va + L[C, B] @ Vb                      # current flowing out of the C terminals into the array
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
pred = -(Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va
print("floating-B formula holds:", np.allclose(Ic, pred))
print("B voltages are convex averages of A/C voltages:", np.allclose(Vb, np.linalg.inv(Db) @ Gab.T @ Va))
print("full network matrix symmetric (reciprocal):", np.allclose(L, L.T))

# --- Regime 2: gated junction, I(a_i -> c_k) = G_ij * Vb_j * Va_i  (c at virtual ground)
a, b = rng.normal(size=N), rng.normal(size=N)
G = np.ones((N, N))
Ic = np.zeros(N)
for i, j, k in J:
    Ic[k] += G[i, j] * a[i] * b[j]
print("uniform G -> cross-correlation:", np.allclose(Ic, np.correlate(a, b, "same")))
print("              = convolution with b reversed:", np.allclose(Ic, np.convolve(a, b[::-1], "same")))
# drive a and c instead, read b: matrix-vector product with a Toeplitz-masked matrix
G = rng.uniform(0.1, 1, (N, N)); c = rng.normal(size=N)
Ib = np.zeros(N)
for i, j, k in J:
    Ib[j] += G[i, j] * c[k] * a[i]
T = np.array([[c[kof(i, j)] if 0 <= kof(i, j) < N else 0 for j in range(N)] for i in range(N)])
print("read on b = (G * Toeplitz(c))^T a:", np.allclose(Ib, (G * T).T @ a))
