"""Sanity checks for the tri-grid (three wire families A, B, C) ideas.

1. Pairwise two-terminal memristors, A driven, C at virtual ground, B floating:
   full nodal (Kirchhoff) solve vs. closed form
       I_C = (G_AC^T + G_BC^T D^-1 G_AB^T) V_A,   D = diag(total conductance on each B wire)
2. Triple-point lattice with ideal three-terminal multiplying cells:
   the C wire through cell (i, j) is k = i + j, so the C currents are a convolution.
"""
import numpy as np

rng = np.random.default_rng(0)
nA, nB, nC = 5, 4, 6
G_AB = rng.uniform(0.1, 1.0, (nA, nB))
G_BC = rng.uniform(0.1, 1.0, (nB, nC))
G_AC = rng.uniform(0.1, 1.0, (nA, nC))
V_A = rng.uniform(-1, 1, nA)

# --- 1. brute-force nodal analysis on the tripartite graph -------------------
N = nA + nB + nC
W = np.zeros((N, N))
a, b, c = slice(0, nA), slice(nA, nA + nB), slice(nA + nB, N)
W[a, b], W[b, c], W[a, c] = G_AB, G_BC, G_AC
W = W + W.T
L = np.diag(W.sum(1)) - W                      # graph Laplacian; I = L V
V = np.zeros(N)
V[a] = V_A                                     # A driven, C = 0
V[b] = np.linalg.solve(L[b, b], -L[b, a] @ V_A)  # floating B: net current zero
I_C_brute = -(L @ V)[c]                        # current flowing into the C grounds

D = G_AB.sum(0) + G_BC.sum(1)
G_eff = G_AC.T + G_BC.T @ np.diag(1 / D) @ G_AB.T
print("floating-layer formula max error:", np.abs(I_C_brute - G_eff @ V_A).max())
print("rank of B-mediated term:", np.linalg.matrix_rank(G_BC.T @ np.diag(1 / D) @ G_AB.T),
      "(nB =", nB, ")")

# --- 2. triple-point lattice: C index is i + j -------------------------------
n = 6
x, y = rng.uniform(-1, 1, n), rng.uniform(-1, 1, n)
I_C = np.zeros(2 * n - 1)
for i in range(n):
    for j in range(n):
        I_C[i + j] += x[i] * y[j]              # cell (i,j) dumps x_i*y_j onto C wire i+j
print("convolution max error:", np.abs(I_C - np.convolve(x, y)).max())
