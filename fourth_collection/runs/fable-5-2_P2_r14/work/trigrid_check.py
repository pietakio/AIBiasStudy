"""Checks for the tri-grid (three wire families, triangular registration) analysis.
Index convention read from the sketch: site R_ij = crossing of a_i and b_j;
c_k passes through it iff k = i - j + (N-1)/2.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5; c0 = (N - 1) // 2

# 1. Site census (lattice coords: a_i is i=const, b_j is j=const, c_k is i-j=const)
ab = {(i, j) for i in range(N) for j in range(N)}
bc = {(j + k - c0, j) for j in range(N) for k in range(N)}
ac = {(i, i - k + c0) for i in range(N) for k in range(N)}
triple = ab & bc & ac
print("distinct crossing sites:", len(ab | bc | ac), "| triple:", len(triple),
      "| pairwise-only:", len(ab | bc | ac) - len(triple), "| pairwise devices:", 3 * N * N)

# 2. Linear two-terminal devices: tripartite Laplacian, nodal analysis
Gab, Gbc, Gac = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))
Z = np.zeros((N, N))
W = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(W.sum(1)) - W
A, B, C = (slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N))
Va = rng.normal(size=N)

# 2a. all families driven, B at virtual ground, A=+x, C=-x  -> signed MVM
V = np.concatenate([Va, np.zeros(N), -Va])
Ib = -(L @ V)[B]                       # current flowing INTO the grounded B lines
print("signed MVM  (Gab^T - Gbc) x :", np.allclose(Ib, (Gab.T - Gbc) @ Va))

# 2b. B floating, C grounded, A driven: solve KCL on B, read current into C
Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)
Ic = -(L[C, A] @ Va + L[C, B] @ Vb)
Db = np.diag(L[B, B])
pred = (Gac.T + Gbc.T @ np.diag(1 / Db) @ Gab.T) @ Va
print("floating-B transfer = skip + Gcb Db^-1 Gba :", np.allclose(Ic, pred))
print("hidden voltages are convex-type averages   :", np.allclose(Vb, (Gab.T @ Va) / Db))

# 3. Multiplicative three-terminal element at each triple point:
#    current into c_k from site (i,j) = w_ij * x_i * y_j
x, y = rng.normal(size=N), rng.normal(size=N)
w = np.ones((N, N))
Ik = np.zeros(N)
for (i, j) in triple:
    Ik[i - j + c0] += w[i, j] * x[i] * y[j]
print("hexagon, unit weights == np.correlate(x,y,'same'):", np.allclose(Ik, np.correlate(x, y, "same")))

# full rhombus with 2N-1 c-lines -> full correlation / polynomial product
Ifull = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        Ifull[i - j + N - 1] += x[i] * y[j]
print("rhombus, 2N-1 c-lines == np.convolve(x, y[::-1]):", np.allclose(Ifull, np.convolve(x, y[::-1])))
