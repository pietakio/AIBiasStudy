import numpy as np
rng = np.random.default_rng(7)
N = 5
# Pairwise conductance matrices (uS scale), tri-grid geometric constraint:
# a-c and b-c devices only exist where the c-line k = i+j passes (Hankel mask).
G_ab = rng.uniform(10, 100, (N, N))                     # a_i -- b_j, full
K = 2*N - 1                                             # c-lines k = 0..8
G_ac = np.zeros((N, K)); G_bc = np.zeros((N, K))
for i in range(N):
    for j in range(N):
        k = i + j
        G_ac[i, k] = rng.uniform(10, 100)               # a_i -- c_{i+j}
        G_bc[j, k] = rng.uniform(10, 100)               # b_j -- c_{i+j}

Va = rng.uniform(-0.2, 0.2, N)      # drive a-lines
# Full nodal analysis: unknowns = V_b (floating), c-lines at virtual ground.
# KCL at b_j: sum_i G_ab[i,j](Va_i - Vb_j) + sum_k G_bc[j,k](0 - Vb_j) = 0
Db = np.diag(G_ab.sum(axis=0) + G_bc.sum(axis=1))
Vb = np.linalg.solve(Db, G_ab.T @ Va)
Ic_nodal = G_ac.T @ Va + G_bc.T @ Vb     # current into grounded c-lines

# Claimed closed form: Ic = [G_ac^T + G_bc^T Db^{-1} G_ab^T] Va
M_eff = G_ac.T + G_bc.T @ np.linalg.inv(Db) @ G_ab.T
Ic_formula = M_eff @ Va
print("max |nodal - formula| =", np.abs(Ic_nodal - Ic_formula).max())

# Structure check: direct a->c path alone is Hankel-banded (convolution mask)
print("\nSparsity of G_ac^T (rows=c-line k, cols=a-line i), 1=device present:")
print((G_ac.T > 0).astype(int))

# Convolution demo: program shared weights g[i, i+m] = h[m] -> Ic = h * Va
h = np.array([1.0, 2.0, 3.0, 2.0, 1.0]) * 1e-5
G_conv = np.zeros((N, K))
for i in range(N):
    for m in range(N):
        G_conv[i, i+m] = h[m]
print("\nIc (conv wiring)   :", G_conv.T @ Va)
print("np.convolve(h, Va) :", np.convolve(h, Va))
