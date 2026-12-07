"""Numerical checks for a three-family (triangular) memristive line grid.

Geometry: triangular lattice in barycentric coordinates. Vertex (i, j, k) with
i + j + k = N lies on line a_i, b_j, c_k (one line from each family).
"""
import numpy as np

rng = np.random.default_rng(0)
N = 6
verts = [(i, j, N - i - j) for i in range(N + 1) for j in range(N + 1 - i)]
n = N + 1  # lines per family

# ---- 1. Which line pairs actually meet inside a triangular patch? ----------
AB = np.zeros((n, n), bool)
for i, j, k in verts:
    AB[i, j] = True
print("A-B crossing support (1 = lines meet inside the patch):")
print(AB.astype(int))
print(f"pairwise crossings per family pair: {AB.sum()} of {n*n} possible")
print(f"triple points: {len(verts)}  (~N^2/2, not N^3)\n")

# ---- 2. Two-terminal devices: linear Kirchhoff solve ----------------------
# Put one device per family pair at every vertex (a 'delta' of 3 devices).
G_AB = np.zeros((n, n)); G_AC = np.zeros((n, n)); G_BC = np.zeros((n, n))
for i, j, k in verts:
    G_AB[i, j] = rng.uniform(0.1, 1)
    G_AC[i, k] = rng.uniform(0.1, 1)
    G_BC[j, k] = rng.uniform(0.1, 1)

# Full Laplacian over 3n line-nodes (wire resistance neglected).
W = np.zeros((3 * n, 3 * n))
A, B, C = slice(0, n), slice(n, 2 * n), slice(2 * n, 3 * n)
W[A, B] = G_AB; W[B, A] = G_AB.T
W[A, C] = G_AC; W[C, A] = G_AC.T
W[B, C] = G_BC; W[C, B] = G_BC.T
L = np.diag(W.sum(1)) - W

# Mode (i): drive A and B, hold C at virtual ground -> read C currents.
VA, VB = rng.normal(size=n), rng.normal(size=n)
IC = G_AC.T @ VA + G_BC.T @ VB
print("Mode (i): drive A,B; sense C.  I_C = G_AC^T V_A + G_BC^T V_B")
print("  = one ordinary crossbar with stacked rows [G_AC; G_BC]\n")

# Mode (ii): drive A, B at virtual ground, C floating -> Kron reduction.
fixed = np.r_[0:2 * n]; free = np.r_[2 * n:3 * n]
V = np.zeros(3 * n); V[A] = VA
V[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fixed)] @ V[fixed])
I_into_B = -(L @ V)[B]  # current flowing from network into B lines
D = G_AC.sum(0) + G_BC.sum(0)  # total conductance on each C line
pred = G_AB.T @ VA + G_BC @ np.diag(1 / D) @ G_AC.T @ VA
print("Mode (ii): drive A, ground B, float C.")
print("  I_B = [G_AB^T + G_BC D_C^-1 G_AC^T] V_A ; max error:",
      np.abs(I_into_B - pred).max())
M = G_AB.T + G_BC @ np.diag(1 / D) @ G_AC.T
print("  effective matrix is still a single nonnegative matrix; rank",
      np.linalg.matrix_rank(M), "of", n, "\n")

# ---- 3. Three-terminal multiplicative element at triple points -------------
# If the element on c_k passes current ~ w_ijk * x_i * z_j (e.g. a gated
# device), output y_k = sum_{i+j=N-k} w_ij x_i z_j : a weighted convolution.
x, z = rng.normal(size=n), rng.normal(size=n)
y = np.zeros(n)
for i, j, k in verts:
    y[k] += x[i] * z[j]  # uniform weights
conv = np.convolve(x, z)[:n]          # coefficients 0..N of x*z
print("Mode (iii): multiplicative 3-terminal cells, uniform weights:")
print("  y_k vs (x * z)_{N-k}; max error:",
      np.abs(y - conv[::-1]).max())
