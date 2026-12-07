"""
Nodal-analysis checks for a tri-grid (three line families A, B, C) of resistive elements.

Vertex model: a "Y" (star) element at each triple point -- three conductances
g_a, g_b, g_c from line A_i, B_j, C_k to a floating internal node m.
Triple points: k = (i + j) mod N (a Latin-square incidence; a planar triangular
lattice gives i + j + k = const, i.e. the same structure up to truncation).

Checks:
 1. Y-Delta: the full tri-grid equals three independent bipartite crossbars
    G_ab, G_bc, G_ca (Laplacian identity).
 2. Single read (A driven, B and C at virtual ground): output = stacked MVM.
 3. B floating, A driven, C at virtual ground:
       I_C = (G_ca + G_cb D_b^{-1} G_ba) V_A
    (direct term + normalized two-stage cascade).
 4. Weights-per-peripheral-line comparison.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
idx_a = lambda i: i
idx_b = lambda j: N + j
idx_c = lambda k: 2 * N + k
nL = 3 * N                      # external line nodes
verts = [(i, j, (i + j) % N) for i in range(N) for j in range(N)]
nV = len(verts)                 # internal (floating) star nodes
gY = rng.uniform(1e-6, 1e-4, size=(nV, 3))   # siemens, g_a, g_b, g_c per vertex

# ---- full nodal conductance matrix (lines + internal nodes) ----
n = nL + nV
Y = np.zeros((n, n))
def add(p, q, g):
    Y[p, p] += g; Y[q, q] += g; Y[p, q] -= g; Y[q, p] -= g
for v, (i, j, k) in enumerate(verts):
    m = nL + v
    add(idx_a(i), m, gY[v, 0]); add(idx_b(j), m, gY[v, 1]); add(idx_c(k), m, gY[v, 2])

# Kron-reduce internal nodes -> effective line-line Laplacian
L_eff = Y[:nL, :nL] - Y[:nL, nL:] @ np.linalg.solve(Y[nL:, nL:], Y[nL:, :nL])

# ---- Delta-equivalent crossbars ----
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gca = np.zeros((N, N))
for v, (i, j, k) in enumerate(verts):
    ga, gb, gc = gY[v]; s = ga + gb + gc
    Gab[i, j] = ga * gb / s; Gbc[j, k] = gb * gc / s; Gca[k, i] = gc * ga / s
W = np.zeros((nL, nL))
W[:N, N:2*N] = Gab; W[N:2*N, 2*N:] = Gbc; W[2*N:, :N] = Gca
W = W + W.T
L_delta = np.diag(W.sum(1)) - W
print("1. Y-Delta equivalence, max |L_eff - L_delta| / max|L| =",
      np.abs(L_eff - L_delta).max() / np.abs(L_delta).max())

# ---- 2. Single read: drive A, hold B and C at 0 V, read currents into B, C ----
Va = rng.uniform(-0.2, 0.2, N)
V = np.concatenate([Va, np.zeros(2 * N)])
I = -(L_eff @ V)                # current delivered INTO a virtual-ground line
print("2. Read B: max err vs G_ab^T Va =", np.abs(I[N:2*N] - Gab.T @ Va).max())
print("   Read C: max err vs G_ca Va    =", np.abs(I[2*N:] - Gca @ Va).max())

# ---- 3. B floating ----
A_, B_, C_ = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)
Vb = np.linalg.solve(L_eff[B_, B_], -L_eff[B_, A_] @ Va)   # KCL on floating B (C = 0)
Ic = -(L_eff[C_, A_] @ Va + L_eff[C_, B_] @ Vb)
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Ic_pred = (Gca + Gbc.T @ np.linalg.solve(Db, Gab.T)) @ Va
print("3. B floating: max err vs (G_ca + G_cb D_b^-1 G_ba) Va =", np.abs(Ic - Ic_pred).max(),
      " (|Ic| ~", np.abs(Ic).max(), "A)")
cascade = Gbc.T @ np.linalg.solve(Db, Gab.T)
print("   spectral norm of normalized cascade term / G_ca term:",
      np.linalg.norm(cascade, 2), "/", np.linalg.norm(Gca, 2))

# ---- 4. weights per peripheral line ----
print("4. Weights for 3N lines, N=%d:" % N)
print("   tri-grid K_{N,N,N} :", 3 * N * N)
print("   best crossbar (1.5N x 1.5N):", (1.5 * N) ** 2,
      " ratio = %.3f" % (3 * N * N / (1.5 * N) ** 2))
print("   but per single read (fixed in/out split) usable weights:",
      "A->B,C:", 2 * N * N, " vs crossbar N x 2N:", 2 * N * N)
