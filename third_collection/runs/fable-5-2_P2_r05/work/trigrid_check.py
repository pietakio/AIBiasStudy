"""Tri-grid crossbar: index bookkeeping and two limiting device models.
Wires: a_i, b_j, c_k (i,j,k = 0..N-1). Triple point where k = i - j + (N-1)/2.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5; off = (N - 1) // 2
verts = [(i, j, i - j + off) for i in range(N) for j in range(N) if 0 <= i - j + off < N]
print("triple points:", len(verts), " a-b crossings without a c-line:", N * N - len(verts))

# ---- Case A: linear two-terminal devices on each pair at each vertex ----
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in verts:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(A.sum(1)) - A                      # 15x15 nodal admittance matrix
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)

Va = rng.normal(size=N)
# drive a, hold c at virtual ground, float b (zero net current on b)
Vb = np.linalg.solve(L[b, b], -L[b, a] @ Va)
Ic = L[c, a] @ Va + L[c, b] @ Vb               # current flowing out of the c terminals into the network
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Meff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("Schur-complement formula holds:", np.allclose(Ic, -Meff @ Va))
print("nonzeros  direct a->c:", np.count_nonzero(Gac), "  two-hop via floating b:",
      np.count_nonzero(Gbc.T @ np.linalg.inv(Db) @ Gab.T), "of", N * N)
print("b voltages are convex averages of a,c voltages:",
      np.allclose(Vb, (Gab.T @ Va) / np.diag(Db)))
# all three driven: no cross terms between Va and Vc anywhere -> purely linear
Va2, Vc2 = rng.normal(size=N), rng.normal(size=N)
f = lambda va, vc: L[b, a] @ va + L[b, c] @ vc     # I_b with b at virtual ground
print("superposition (no a*c product term):", np.allclose(f(Va2, Vc2), f(Va2, 0 * Vc2) + f(0 * Va2, Vc2)))

# ---- Case B: ideal three-terminal multiplying device at each vertex ----
x, y = rng.normal(size=N), rng.normal(size=N)
W = np.ones((N, N))
Ic = np.zeros(N)
for i, j, k in verts:
    Ic[k] += W[i, j] * x[i] * y[j]
full = np.correlate(x, y, "full")              # lags -(N-1)..(N-1)
print("uniform weights -> c-lines read cross-correlation, lags -2..2:",
      np.allclose(Ic, full[N - 1 - off:N - 1 + off + 1]))
# gate view: c-voltages select diagonals of the a-b matrix
Wr = rng.uniform(size=(N, N)); vc = rng.normal(size=N)
M = np.zeros((N, N))
for i, j, k in verts:
    M[j, i] = Wr[i, j] * vc[k]
T = np.array([[vc[i - j + off] if 0 <= i - j + off < N else 0 for i in range(N)] for j in range(N)])
print("effective matrix = W (Hadamard) Toeplitz(Vc):", np.allclose(M, Wr.T * T))
