"""Sanity checks for the tri-grid (a/b/c wire families, triangular lattice).
Indexing follows the sketch: R_ij sits at a_i x b_j; wire c_k passes through
the points with k = i - j + 2 (the diagonals of the a-b matrix)."""
import numpy as np
rng = np.random.default_rng(0)
N, OFF = 5, 2
pts = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
print("triple points:", len(pts), " a-b-only crossings:", N * N - len(pts))

# --- Case 1/2: passive two-terminal devices between each wire pair at each triple point
Gab, Gbc, Gac = (np.zeros((N, N)) for _ in range(3))
for i, j, k in pts:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1, 3)
A = np.block([[np.zeros((N, N)), Gab, Gac],
              [Gab.T, np.zeros((N, N)), Gbc],
              [Gac.T, Gbc.T, np.zeros((N, N))]])
L = np.diag(A.sum(1)) - A                      # 15x15 nodal conductance matrix
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)

Va = rng.normal(size=N)
# drive a, hold c at virtual ground, leave b floating (zero net current on each b wire)
Vb = np.linalg.solve(L[b, b], -L[b, a] @ Va)
Ic_into_ground = -(L[c, a] @ Va + L[c, b] @ Vb)
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
G_eff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("floating-b transfer == Gac^T + Gbc^T Db^-1 Gab^T :",
      np.allclose(Ic_into_ground, G_eff @ Va))
print("rank(Gab) =", np.linalg.matrix_rank(Gab), " nonzeros per pair matrix =", int((Gab > 0).sum()))

# --- Case 3: gate-type three-terminal element, a_i -> b_j channel conductance g0*W_ij*y_k
x, y = rng.normal(size=N), rng.normal(size=N)
Ib = np.zeros(N); Ic = np.zeros(N)
for i, j, k in pts:
    Ib[j] += x[i] * y[k]          # inputs on a and c, uniform weights, current summed on b_j
print("I_b[j] = sum_i x_i y_(i-j+2) == np.correlate(x, y, 'same') :",
      np.allclose(Ib, np.correlate(x, y, mode="same")))
print("            == np.convolve(x, y[::-1], 'same')             :",
      np.allclose(Ib, np.convolve(x, y[::-1], mode="same")))
# weighted version: one stored weight per triple point
W = np.zeros((N, N))
for i, j, k in pts: W[i, j] = rng.uniform(0.1, 1)
Ibw = np.array([sum(W[i, j] * x[i] * y[k] for i, jj, k in pts if jj == j) for j in range(N)])
T = np.zeros((N, N, N))
for i, j, k in pts: T[i, j, k] = W[i, j]
print("weighted case == einsum('ijk,i,k->j', T, x, y)              :",
      np.allclose(Ibw, np.einsum('ijk,i,k->j', T, x, y)))
print("nonzeros of T:", int((T > 0).sum()), "of", N**3)
