"""
Numerical checks for a tri-grid (three wire families A, B, C on a triangular lattice).

Model: ideal (zero-resistance) wires, one linear conductance per crossing.
Check 1: with A driven, B at virtual ground, C floating, the B-line currents equal
         I_B = [G_AB^T + G_BC D_C^{-1} G_AC^T] V_A   (Schur complement / two-hop path).
Check 2: with multiplicative three-terminal devices at triple points (i + j + k = const),
         uniform weights give a discrete convolution of two *voltage* inputs.
"""
import numpy as np

rng = np.random.default_rng(0)
n = 6  # lines per family

# Pairwise conductances (all pairs of non-parallel lines cross once in the plane)
G_AB = rng.uniform(0.1, 1.0, (n, n))
G_AC = rng.uniform(0.1, 1.0, (n, n))
G_BC = rng.uniform(0.1, 1.0, (n, n))

# ---- Check 1: full nodal analysis on the 3n-node line graph -------------------
N = 3 * n
A, B, C = range(0, n), range(n, 2 * n), range(2 * n, 3 * n)
W = np.zeros((N, N))
W[np.ix_(A, B)] = G_AB; W[np.ix_(A, C)] = G_AC; W[np.ix_(B, C)] = G_BC
W = W + W.T
L = np.diag(W.sum(1)) - W  # graph Laplacian: I = L V

V_A = rng.uniform(-1, 1, n)
fixed = list(A) + list(B)
free = list(C)
V = np.zeros(N); V[list(A)] = V_A  # B held at 0 V
# Solve KCL at floating C nodes: L_ff V_f = -L_fx V_x
V[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fixed)] @ V[fixed])
I_into_B_from_network = -(L @ V)[list(B)]  # current collected by virtual-ground B lines

D_C = np.diag(G_AC.sum(0) + G_BC.sum(0))  # total conductance on each C line
M_pred = G_AB.T + G_BC @ np.linalg.inv(D_C) @ G_AC.T
print("Check 1 (floating C = Schur complement):",
      np.allclose(I_into_B_from_network, M_pred @ V_A))
print("  direct-term norm  :", np.linalg.norm(G_AB.T))
print("  two-hop-term norm :", np.linalg.norm(G_BC @ np.linalg.inv(D_C) @ G_AC.T))

# ---- Check 2: triple-point multiplicative devices -------------------------------
# Triangular lattice: point (i, j) lies on A-line i, B-line j, C-line k = i + j.
# Device current flows A->C, gated by B voltage: I = g_ij * V_Ai * V_Bj (linear-region model)
x = rng.uniform(-1, 1, n)   # voltages on A lines
z = rng.uniform(-1, 1, n)   # voltages on B lines (gates)
g = np.ones((n, n))         # uniform programmed weights
y = np.zeros(2 * n - 1)     # currents collected on C lines
for i in range(n):
    for j in range(n):
        y[i + j] += g[i, j] * x[i] * z[j]
print("Check 2 (uniform weights -> convolution of two inputs):",
      np.allclose(y, np.convolve(x, z)))
print("  devices used:", n * n, " | params a general 3-tensor would need:", n * n * (2 * n - 1))
