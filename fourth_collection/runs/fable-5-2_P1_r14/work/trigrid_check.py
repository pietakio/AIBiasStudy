"""Sanity checks for the tri-grid (3 wire families a, b, c on a triangular lattice).
Indexing taken from the drawing: R_ij sits on wires a_i and b_j; the c wire through it is k = i - j + 2.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple points:", len(nodes), " (a-b crossings in total: %d)" % (N * N))

# ---------- 1. passive version: three 2-terminal memristors per node (delta) ----------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gca = np.zeros((N, N))
for i, j, k in nodes:
    Gab[i, j], Gbc[j, k], Gca[k, i] = rng.uniform(0.1, 1.0, 3)

# full 15x15 Laplacian, terminal order [a | b | c]
A = np.block([[np.zeros((N, N)), Gab, Gca.T],
              [Gab.T, np.zeros((N, N)), Gbc],
              [Gca, Gbc.T, np.zeros((N, N))]])
L = np.diag(A.sum(1)) - A
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)

# drive a, float b, hold c at virtual ground and read its currents
Va = rng.normal(size=N)
Vb = np.linalg.solve(L[b, b], -L[b, a] @ Va)          # KCL on floating b wires
Ic = L[c, a] @ Va + L[c, b] @ Vb                      # current flowing into c terminals
Db = np.diag(L[b, b])
formula = -(Gca + Gbc.T @ np.diag(1 / Db) @ Gab.T) @ Va
print("floating-b:  I_c = -(G_ca + G_cb D_b^-1 G_ba) V_a   max err:", abs(Ic - formula).max())
P = np.diag(1 / Db) @ Gab.T
print("   rows of D_b^-1 G_ba sum to (<1 because c also loads b):", np.round(P.sum(1), 3))

# drive a, float b AND c: input conductance seen at a = Schur complement with a real matrix inverse
f = slice(N, 3 * N)
Y = L[a, a] - L[a, f] @ np.linalg.solve(L[f, f], L[f, a])
print("floating b,c: Schur complement symmetric:", np.allclose(Y, Y.T),
      "| rows sum to 0:", np.allclose(Y.sum(1), 0),
      "| dense (all a-pairs coupled):", (abs(Y) > 1e-9).all())

# ---------- 2. gated version: c wire modulates the a-b conductance ----------
W = np.zeros((N, N))
for i, j, k in nodes:
    W[i, j] = rng.uniform(0.1, 1.0)
av, cv = rng.normal(size=N), rng.normal(size=N)
T = np.array([[cv[i - j + 2] if 0 <= i - j + 2 < N else 0 for j in range(N)] for i in range(N)])
Ib = (W * T).T @ av                                   # b held at virtual ground
print("gated: effective matrix = W o Toeplitz(c); Toeplitz check:",
      all(np.allclose(np.diag(T, d), cv[2 - d]) for d in range(-2, 3)))
Ib_uniform = T.T @ av
print("gated, W = 1:  I_b == cross-correlation(a, c):",
      np.allclose(Ib_uniform, np.correlate(av, cv, "same")))
