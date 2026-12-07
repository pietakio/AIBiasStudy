"""Sanity checks for the tri-grid (three wire families at 60 degrees) idea.
Indices follow Rachel's drawing: R_ij sits on a_i and b_j; the c line through it is k = i - j + 2.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5

# 1) Geometry: which a-b crossings are also on a c line?
triple = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("a-b crossings:", N * N, "| triple points:", len(triple))
print("a-b crossings with no c line:", [(i, j) for i in range(N) for j in range(N) if not 0 <= i - j + 2 < N])

# 2) Passive two-terminal devices between every pair of families (complete tripartite network).
Gab, Gbc, Gac = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))
Va = rng.uniform(-1, 1, N)
# Drive a, hold c at virtual ground, let b float. Solve KCL on the b wires.
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Vb = np.linalg.solve(Db, Gab.T @ Va)                 # floating b voltages
Ic_nodal = Gbc.T @ Vb + Gac.T @ Va                   # current into the c virtual grounds
Ic_schur = (Gac + Gab @ np.linalg.inv(Db) @ Gbc).T @ Va
print("floating-b readout == Schur complement:", np.allclose(Ic_nodal, Ic_schur))
# full-Laplacian cross-check (Kron reduction of the 3N-node network)
L = np.zeros((3 * N, 3 * N))
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
L[A, B], L[B, A], L[B, C], L[C, B], L[A, C], L[C, A] = -Gab, -Gab.T, -Gbc, -Gbc.T, -Gac, -Gac.T
L -= np.diag(L.sum(1))
keep = np.r_[0:N, 2 * N:3 * N]
Lred = L[np.ix_(keep, keep)] - L[np.ix_(keep, range(N, 2 * N))] @ np.linalg.inv(L[B, B]) @ L[np.ix_(range(N, 2 * N), keep)]
print("Kron reduction a->c block matches:", np.allclose(-Lred[:N, N:], Gac + Gab @ np.linalg.inv(Db) @ Gbc))

# 3) Three-terminal device at each triple point: channel b_j -> a_i, gated by c_k (ideal multiplier).
W = np.zeros((N, N))
for i, j, k in triple:
    W[i, j] = 1.0                                    # uniform stored weights
b, c = rng.uniform(0, 1, N), rng.uniform(0, 1, N)
Ia = np.array([sum(W[i, j] * b[j] * c[k] for (i2, j, k) in triple if i2 == i) for i in range(N)])
print("a-line currents == central part of conv(b, c):", np.allclose(Ia, np.convolve(b, c)[2:2 + N]))
# Same hardware seen as a matrix from a to b whose entries are set live by c:
M = np.array([[W[i, j] * c[i - j + 2] if 0 <= i - j + 2 < N else 0 for j in range(N)] for i in range(N)])
print("effective a->b matrix is banded Toeplitz in c:\n", np.round(M, 2))
