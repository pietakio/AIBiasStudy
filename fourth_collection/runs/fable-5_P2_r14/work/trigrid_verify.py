"""
Verification of the tri-grid (three-wire-family) resistive array analysis.

Topology: three families of ideal wires a (n_a), b (n_b), c (n_c).
Devices (conductances) only between different families:
    g_ab[i,j], g_ac[i,k], g_bc[j,k]   (all >= 0)

Mode C under test:
    - a-lines driven by ideal voltage sources V_a
    - b-lines held at virtual ground (0 V), currents I_b measured
    - c-lines floating
Claim:  I_b = (G_ab^T + G_bc D^{-1} G_ac^T) V_a,
        D = diag_k( sum_i g_ac[i,k] + sum_j g_bc[j,k] )

Verified by building the full nodal (Laplacian) system and solving it
without any elimination shortcuts.
"""
import numpy as np

rng = np.random.default_rng(7)
n_a, n_b, n_c = 5, 5, 5

# Random positive conductances (mS scale), arbitrary sparsity
g_ab = rng.uniform(0.0, 1.0, (n_a, n_b)) * (rng.random((n_a, n_b)) > 0.3)
g_ac = rng.uniform(0.0, 1.0, (n_a, n_c)) * (rng.random((n_a, n_c)) > 0.2)
g_bc = rng.uniform(0.0, 1.0, (n_b, n_c)) * (rng.random((n_b, n_c)) > 0.2)

V_a = rng.uniform(-1.0, 1.0, n_a)   # input vector (volts)

# ---------- Full MNA / Laplacian solve (ground truth) ----------
# Node ordering: [a (0..n_a-1), b, c]; build graph Laplacian L.
N = n_a + n_b + n_c
L = np.zeros((N, N))
def stamp(block, r0, c0):
    for p in range(block.shape[0]):
        for q in range(block.shape[1]):
            g = block[p, q]
            if g == 0.0: continue
            i, j = r0 + p, c0 + q
            L[i, i] += g; L[j, j] += g
            L[i, j] -= g; L[j, i] -= g
stamp(g_ab, 0, n_a)
stamp(g_ac, 0, n_a + n_b)
stamp(g_bc, n_a, n_a + n_b)

# Known voltages: a driven at V_a, b clamped at 0. Unknown: V_c (floating -> KCL=0).
idx_a = np.arange(0, n_a)
idx_b = np.arange(n_a, n_a + n_b)
idx_c = np.arange(n_a + n_b, N)
V_known = np.concatenate([V_a, np.zeros(n_b)])
idx_known = np.concatenate([idx_a, idx_b])

# Solve KCL at floating c nodes: L_cc V_c + L_c,known V_known = 0
V_c = np.linalg.solve(L[np.ix_(idx_c, idx_c)],
                      -L[np.ix_(idx_c, idx_known)] @ V_known)

# Current flowing INTO each b terminal (what a TIA at virtual ground measures)
V_full = np.zeros(N)
V_full[idx_known] = V_known
V_full[idx_c] = V_c
I_b_truth = -(L @ V_full)[idx_b]   # current delivered into the b clamp

# ---------- Closed-form claim ----------
d = g_ac.sum(axis=0) + g_bc.sum(axis=0)          # total conductance at each c line
D_inv = np.diag(1.0 / d)
I_b_formula = (g_ab.T + g_bc @ D_inv @ g_ac.T) @ V_a

err = np.max(np.abs(I_b_truth - I_b_formula))
print("Mode C: floating-c Schur-complement formula")
print("  I_b (full nodal solve):", np.array2string(I_b_truth, precision=5))
print("  I_b (closed form):     ", np.array2string(I_b_formula, precision=5))
print(f"  max |error| = {err:.3e}")

# ---------- Two-matrix product mode: G_ab = 0 ----------
g_ab0 = np.zeros_like(g_ab)
L2 = np.zeros((N, N))
def stamp2(block, r0, c0, M):
    for p in range(block.shape[0]):
        for q in range(block.shape[1]):
            g = block[p, q]
            if g == 0.0: continue
            i, j = r0 + p, c0 + q
            M[i, i] += g; M[j, j] += g
            M[i, j] -= g; M[j, i] -= g
stamp2(g_ab0, 0, n_a, L2)
stamp2(g_ac, 0, n_a + n_b, L2)
stamp2(g_bc, n_a, n_a + n_b, L2)
V_c2 = np.linalg.solve(L2[np.ix_(idx_c, idx_c)],
                       -L2[np.ix_(idx_c, idx_known)] @ V_known)
V_full2 = np.zeros(N); V_full2[idx_known] = V_known; V_full2[idx_c] = V_c2
I_b2_truth = -(L2 @ V_full2)[idx_b]

M2 = g_bc                     # second-stage matrix (b x c)
M1 = g_ac.T                   # first-stage matrix (c x a)
I_b2_formula = M2 @ D_inv @ (M1 @ V_a)
err2 = np.max(np.abs(I_b2_truth - I_b2_formula))
print("\nProduct mode (G_ab = 0): I_b = G_bc D^-1 G_ac^T V_a")
print(f"  max |error| = {err2:.3e}")

# Intermediate c-line voltages are normalized weighted means of the inputs:
print("\nFloating c-line voltages (analog 'weighted average' of inputs):")
print("  V_c =", np.array2string(V_c2, precision=5))
print("  check vs D^-1 G_ac^T V_a:",
      np.max(np.abs(V_c2 - D_inv @ (g_ac.T @ V_a))))
