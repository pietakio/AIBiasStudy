"""Tri-grid (three-rail) resistive network: verify operating modes by full nodal analysis.

Network: three line families a, b, c (N lines each, each line = one ideal node).
Devices: nonnegative conductance matrices G_ab, G_bc, G_ac between family pairs.
We build the full (3N x 3N) Laplacian and solve KCL exactly, then compare
against the closed-form predictions for each operating mode.
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5

# Random nonnegative device conductances (some devices absent -> sparsity)
def rand_G():
    G = rng.uniform(0.1, 1.0, (N, N))
    G *= (rng.random((N, N)) < 0.8)  # 20% of crossings unpopulated
    return G

G_ab, G_bc, G_ac = rand_G(), rand_G(), rand_G()
g_shunt_b = rng.uniform(0.0, 0.5, N)   # optional tuning shunts: b-lines -> ground

# Full Laplacian over nodes [a(0..N-1), b(N..2N-1), c(2N..3N-1)]
L = np.zeros((3 * N, 3 * N))
L[0:N, N:2*N]     = -G_ab
L[0:N, 2*N:3*N]   = -G_ac
L[N:2*N, 2*N:3*N] = -G_bc
L = L + L.T
L[np.arange(3*N), np.arange(3*N)] = -L.sum(axis=1)
L[N:2*N, N:2*N] += np.diag(g_shunt_b)  # shunts add only to diagonal

a = slice(0, N); b = slice(N, 2*N); c = slice(2*N, 3*N)
V_a = rng.uniform(-1, 1, N)  # input vector

def solve(known_idx, known_V, float_idx):
    """Solve KCL: zero net current at floating nodes; return full V and
    current flowing OUT of each held node into its source/TIA."""
    V = np.zeros(3 * N)
    V[known_idx] = known_V
    if len(float_idx):
        Lff = L[np.ix_(float_idx, float_idx)]
        Lfk = L[np.ix_(float_idx, known_idx)]
        V[float_idx] = np.linalg.solve(Lff, -Lfk @ V[known_idx])
    I_into_terminals = -(L @ V)   # current delivered BY network INTO each held node
    return V, I_into_terminals

idx = np.arange(3 * N)

# ---- Mode A: drive a, ground b and c -> two simultaneous MVMs ----
V, I = solve(idx, np.concatenate([V_a, np.zeros(2 * N)]), [])
print("Mode A  (drive a; b,c grounded):")
print("  max |I_b - G_ab^T V_a| =", np.abs(I[b] - G_ab.T @ V_a).max())
print("  max |I_c - G_ac^T V_a| =", np.abs(I[c] - G_ac.T @ V_a).max())

# ---- Mode B: drive a and b, ground c -> fused y = A x1 + B x2 ----
V_b_in = rng.uniform(-1, 1, N)
V, I = solve(idx, np.concatenate([V_a, V_b_in, np.zeros(N)]), [])
pred = G_ac.T @ V_a + G_bc.T @ V_b_in
print("\nMode B  (drive a,b; c grounded):")
print("  max |I_c - (G_ac^T V_a + G_bc^T V_b)| =", np.abs(I[c] - pred).max())

# ---- Mode C: drive a, FLOAT b, ground c -> one-shot two-layer transform ----
known = np.concatenate([idx[a], idx[c]])
V, I = solve(known, np.concatenate([V_a, np.zeros(N)]), idx[b])
D_b = np.diag(G_ab.sum(axis=0) + G_bc.sum(axis=1) + g_shunt_b)
M_eff = G_ac.T + G_bc.T @ np.linalg.inv(D_b) @ G_ab.T
print("\nMode C  (drive a; b floating; c grounded):")
print("  max |I_c - M_eff V_a|  =", np.abs(I[c] - M_eff @ V_a).max())
print("  max |V_b - D^-1 G_ab^T V_a| =",
      np.abs(V[b] - np.linalg.inv(D_b) @ (G_ab.T @ V_a)).max())
print("  effective matrix M = G_ac^T + G_bc^T D^-1 G_ab^T  (skip + normalized product)")

# Is Mode C reachable by ANY single 2-layer crossbar? Only if M_eff is
# elementwise nonnegative with the same input convention -- it is, but the
# point is it's a *product* of programmed matrices, computed in one step.
print("\n  rank-structure check: ||G_bc^T D^-1 G_ab^T|| =",
      np.linalg.norm(M_eff - G_ac.T), " (nonzero -> genuine 2nd layer)")
