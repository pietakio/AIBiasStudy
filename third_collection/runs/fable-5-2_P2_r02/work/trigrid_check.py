"""Numerical checks for the tri-grid (three wire families a, b, c) crossbar.

Indexing follows the sketch: N = 2n+1 wires per family, site R_ij is the
a_i / b_j crossing, and the c-wire through it has index k = i - j + n
(so R00, R11, ..., R44 share one c-wire).  Triple points exist only for
0 <= k <= 2n, i.e. |i - j| <= n.
"""
import numpy as np
rng = np.random.default_rng(0)
n = 2; N = 2*n + 1

# ---- 1. site counting -------------------------------------------------
sites = [(i, j, i - j + n) for i in range(N) for j in range(N) if 0 <= i - j + n < N]
print(f"N={N}: a-b crossings={N*N}, triple points={len(sites)}, "
      f"a-b-only crossings={N*N-len(sites)}  (3n^2+3n+1={3*n*n+3*n+1})")

# ---- 2. passive two-terminal devices: tripartite Laplacian ------------
# A[i,j]: a_i-b_j, B[j,k]: b_j-c_k, C[i,k]: a_i-c_k (full N x N each: any two
# non-parallel wires cross exactly once if the wires are long enough)
A, B, C = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))
Z = np.zeros((N, N))
W = np.block([[Z, A, C], [A.T, Z, B], [C.T, B.T, Z]])     # weighted adjacency
L = np.diag(W.sum(1)) - W                                  # Laplacian, I = L V
print("tripartite graph has odd cycles (trace W^3 > 0):", np.trace(W @ W @ W) > 0)

# a driven, b at virtual ground, c floating  ->  I_b = -G_eff^T V_a
Va = rng.normal(size=N)
ia, ib, ic = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)
Dc = np.diag(C.sum(0) + B.sum(0))
Vc = np.linalg.solve(L[ic, ic], -(L[ic, ia] @ Va))         # KCL at floating c
V = np.concatenate([Va, np.zeros(N), Vc])
Ib = (L @ V)[ib]
G_eff = A + C @ np.linalg.inv(Dc) @ B.T                    # Schur complement
print("floating-c check, max|I_b + G_eff^T V_a| =", np.abs(Ib + G_eff.T @ Va).max())
print("c-node voltages are convex combinations of V_a:",
      np.allclose(Vc, (C.T @ Va) / np.diag(Dc)))

# ---- 3. gated three-terminal devices at the triple points -------------
# channel a_i -> b_j with conductance  g_ij = w_ij * V_c[k(i,j)]  (linear gate)
w = rng.uniform(0.1, 1.0, (N, N))
Vc = rng.uniform(0, 1, N)
Ib = np.zeros(N)
for i, j, k in sites:
    Ib[j] += w[i, j] * Vc[k] * Va[i]                       # b at virtual ground
T = np.array([[Vc[i - j + n] if 0 <= i - j + n < N else 0 for j in range(N)] for i in range(N)])
print("gated check, I_b == (w o Toeplitz(V_c))^T V_a:", np.allclose(Ib, (w * T).T @ Va))

# uniform w -> cross-correlation of the two voltage vectors, no stored operand
Ib_u = np.array([sum(Vc[k] * Va[i] for i, j2, k in sites if j2 == j) for j in range(N)])
# I_j = sum_i Va[i] Vc[i + (n - j)]  = correlate(Vc, Va) at lag n - j
ref = np.array([np.correlate(Vc, Va, mode="full")[(n - j) + N - 1] for j in range(N)])
print("uniform-w output equals np.correlate(V_c, V_a) at lag n-j:", np.allclose(Ib_u, ref))

# ---- 4. tensor support --------------------------------------------------
print(f"3-tensor T_ijk support: {len(sites)} of {N**3} entries "
      f"({100*len(sites)/N**3:.1f}%)")
