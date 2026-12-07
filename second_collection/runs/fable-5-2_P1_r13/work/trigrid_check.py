"""Tri-grid sanity checks.
1) Three wire families A, B, C with linear two-terminal conductances at every
   pairwise crossing. Drive A, hold C at virtual ground, leave B floating.
   Compare brute-force nodal analysis with the closed form
       I_C = (G_AC^T + G_BC^T D_B^-1 G_AB^T) V_A
2) Coincident triple points: wire k of family C passes through crossing (i, j)
   with k = i + j. A multiplying three-terminal element there gives convolution.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
GAB, GBC, GAC = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))

# --- 1) brute force: full weighted Laplacian on 3N nodes -------------------
n = 3 * N
W = np.zeros((n, n))
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
W[A, B] = GAB; W[B, A] = GAB.T
W[B, C] = GBC; W[C, B] = GBC.T
W[A, C] = GAC; W[C, A] = GAC.T
L = np.diag(W.sum(1)) - W

VA = rng.normal(size=N)
VC = np.zeros(N)
# floating B: net current zero  ->  L_BB V_B = -(L_BA V_A + L_BC V_C)
VB = np.linalg.solve(L[B, B], -(L[B, A] @ VA + L[B, C] @ VC))
V = np.concatenate([VA, VB, VC])
I_into_C = -(L @ V)[C]            # current flowing into the grounded C wires

DB = np.diag(GAB.sum(0) + GBC.sum(1))
closed = (GAC.T + GBC.T @ np.linalg.inv(DB) @ GAB.T) @ VA
print("1) max |nodal - closed form| =", np.abs(I_into_C - closed).max())

# linearity in V, non-linearity in G
VA2 = rng.normal(size=N)
f = lambda v: (GAC.T + GBC.T @ np.linalg.inv(DB) @ GAB.T) @ v
print("   superposition error in V  =", np.abs(f(VA + VA2) - f(VA) - f(VA2)).max())

# --- 2) triple points: k = i + j -------------------------------------------
a, b = rng.normal(size=N), rng.normal(size=N)
out = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        out[i + j] += a[i] * b[j]      # ideal multiplier at crossing (i, j)
print("2) max |tri-grid - np.convolve| =", np.abs(out - np.convolve(a, b)).max())
print("   C wires needed for N x N rhombic patch:", len(out), "(= 2N-1)")

# --- 3) device count per wire (Turan-style) --------------------------------
for wires in (30, 300):
    print(f"3) {wires} wires: 2 layers -> {wires**2 // 4} devices, "
          f"3 layers -> {wires**2 // 3} devices")
