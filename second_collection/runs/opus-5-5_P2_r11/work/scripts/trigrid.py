"""Nodal analysis of a triangular 'tri-grid' crossbar.
Lines: a_i, b_j, c_k. On a triangular lattice, a_i and b_j meet at a node that
lies on c_k with k = i - j + (N-1). Zero wire resistance assumed."""
import numpy as np
rng = np.random.default_rng(0)
N = 5
K = 2*N - 1                       # number of c lines needed to cover an N x N patch
kidx = lambda i, j: i - j + (N - 1)

# ---- Case 1: three pairwise devices per node (a-b, b-c, a-c) ----
gab = rng.uniform(1, 10, (N, N))   # gab[i,j]  at node (i,j)
gbc = rng.uniform(1, 10, (N, N))   # device b_j - c_k at node (i,j)
gac = rng.uniform(1, 10, (N, N))   # device a_i - c_k at node (i,j)
Gab = gab.copy()
Gbc = np.zeros((N, K)); Gac = np.zeros((N, K))
for i in range(N):
    for j in range(N):
        Gbc[j, kidx(i, j)] += gbc[i, j]
        Gac[i, kidx(i, j)] += gac[i, j]
print("Support of G_ac (N x 2N-1): each a-c pair meets at most once -> banded")
print((Gac > 0).astype(int))

# Full Laplacian over all 2N+K terminals
M = 2*N + K
L = np.zeros((M, M))
A, B, C = range(0, N), range(N, 2*N), range(2*N, M)
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i in range(N):
    for j in range(N):
        k = kidx(i, j)
        add(A[i], B[j], gab[i, j]); add(B[j], C[k], gbc[i, j]); add(A[i], C[k], gac[i, j])

# (a) Drive a, hold b and c at virtual ground: two independent MVMs
Va = rng.normal(size=N)
V = np.zeros(M); V[:N] = Va
I = -(L @ V)                       # current into each grounded terminal
print("\n(a) I_b == G_ab^T Va :", np.allclose(I[N:2*N], Gab.T @ Va))
print("    I_c == G_ac^T Va :", np.allclose(I[2*N:], Gac.T @ Va))

# (b) Let c float: Kron reduction gives effective a-b coupling
ab = list(A) + list(B); cc = list(C)
Lred = L[np.ix_(ab, ab)] - L[np.ix_(ab, cc)] @ np.linalg.solve(L[np.ix_(cc, cc)], L[np.ix_(cc, ab)])
Dc = np.diag(L[np.ix_(cc, cc)])
Geff_pred = Gab + Gac @ np.diag(1/Dc) @ Gbc.T
print("(b) floating c: G_eff(a->b) == G_ab + G_ac D_c^-1 G_bc^T :",
      np.allclose(-Lred[:N, N:], Geff_pred))
print("    still symmetric (reciprocal):", np.allclose(Lred, Lred.T))

# ---- Case 2: gated (3-terminal) device: c line gates the a-b conductance ----
# I_ab(node) = W_ij * (x_i) * z_k   (triode-like small-signal multiplication)
x = rng.normal(size=N); z = rng.normal(size=K)
W = np.ones((N, N))
Ib = np.array([sum(W[i, j]*x[i]*z[kidx(i, j)] for i in range(N)) for j in range(N)])
corr = np.correlate(z, x, mode='valid')   # sum_i x_i z_{i+m}
print("\n(c) gated tri-grid with uniform W computes cross-correlation:",
      np.allclose(Ib, corr[::-1]))
