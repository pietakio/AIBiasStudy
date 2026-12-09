"""Sanity checks for the tri-grid (three wire families a, b, c on a triangular lattice).
Indexing read off the sketch: node R_ij sits on a_i and b_j, and on c_k with k = i - j + n  (N = 2n+1 lines per family).
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5; n = (N - 1) // 2

# 1. geometry: which a-b crossings also carry a c line?
nodes = [(i, j, i - j + n) for i in range(N) for j in range(N) if 0 <= i - j + n < N]
print("triple points:", len(nodes), " a-b crossings with no c line:", N * N - len(nodes))
for M in (5, 11, 51, 201):
    m = (M - 1) // 2
    print(f"  N={M:4d}: triple points = {3*m*m+3*m+1:6d}, fraction of N^2 = {(3*m*m+3*m+1)/M**2:.4f}")

# 2. passive linear devices (a delta of three 2-terminal memristors per node)
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gca = np.zeros((N, N))
for i, j, k in nodes:
    Gab[i, j], Gbc[j, k], Gca[k, i] = rng.uniform(0.1, 1, 3)
# full nodal (Laplacian) matrix on the 3N wires, ordering [A, B, C]
W = np.block([[np.zeros((N, N)), Gab, Gca.T],
              [Gab.T, np.zeros((N, N)), Gbc],
              [Gca, Gbc.T, np.zeros((N, N))]])
L = np.diag(W.sum(1)) - W
Va = rng.normal(size=N)
# mode 1: drive A, hold B and C at virtual ground -> two MVMs at once
V = np.concatenate([Va, np.zeros(2 * N)]); I = L @ V
print("mode 1  I_B == -Gab^T Va:", np.allclose(I[N:2*N], -Gab.T @ Va),
      "| I_C == -Gca Va:", np.allclose(I[2*N:], -Gca @ Va))
# superposition test: response is linear in the drive, whatever we do
V1, V2 = rng.normal(size=3 * N), rng.normal(size=3 * N)
print("linear (superposition holds):", np.allclose(L @ (V1 + V2), L @ V1 + L @ V2))
# mode 2: drive A, float B, ground C -> Schur complement (matrix product + skip path)
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)
Ic = -(L[C, A] @ Va + L[C, B] @ Vb)          # current flowing INTO the grounded C lines
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
pred = (Gca + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va
print("mode 2  I_C == (Gca + Gcb Db^-1 Gba) Va:", np.allclose(Ic, pred))

# 3. three-terminal multiplying device at each node: i_node = g_ij * Va_i * u_k  (u = gate overdrive on c)
g = np.zeros((N, N))
for i, j, k in nodes: g[i, j] = rng.uniform(0.1, 1)
u = rng.normal(size=N)
Ib = np.zeros(N)
for i, j, k in nodes: Ib[j] += g[i, j] * Va[i] * u[k]
T = np.array([[u[i - j + n] if 0 <= i - j + n < N else 0 for j in range(N)] for i in range(N)])  # Toeplitz from c
print("gated   I_B == (g o Toeplitz(u))^T Va:", np.allclose(Ib, (g * T).T @ Va))
# uniform g -> plain cross-correlation, 'same' mode
Ib1 = np.zeros(N)
for i, j, k in nodes: Ib1[j] += Va[i] * u[k]
print("uniform g: I_B == correlate(Va, u, 'same'):", np.allclose(Ib1, np.correlate(Va, u, 'same')),
      "| == convolve(Va, u[::-1], 'same'):", np.allclose(Ib1, np.convolve(Va, u[::-1], 'same')))
# bilinearity: doubling BOTH inputs quadruples the output (not possible in the passive case)
Ib2 = np.zeros(N)
for i, j, k in nodes: Ib2[j] += g[i, j] * (2 * Va[i]) * (2 * u[k])
print("bilinear (2a,2c -> 4b):", np.allclose(Ib2, 4 * Ib))
