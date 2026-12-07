"""
Tri-grid memristor explorations.

1. Three stacked line families A, B, C with two-terminal memristors A-B and B-C,
   middle layer B left floating. Full nodal (Kirchhoff) solve vs. the closed form
   I_C = G2^T D^-1 G1^T V_A  (a chained matrix product with diagonal normalization).

2. Triangular concurrency: if line families meet at triple points, line k of C
   only meets the (i, j) pairs with i + j = k. With a multiplicative 3-terminal
   device (memtransistor-like, I = w * V_gate * V_in), the outputs become a
   weighted discrete convolution of the two input vectors.
"""
import numpy as np

rng = np.random.default_rng(0)

# ---------- Part 1: floating middle layer ----------
nA, nB, nC = 5, 4, 6
G1 = rng.uniform(0.1, 1.0, (nA, nB))   # A_i -- B_j conductances
G2 = rng.uniform(0.1, 1.0, (nB, nC))   # B_j -- C_k conductances
VA = rng.uniform(-1, 1, nA)            # driven inputs
# C lines held at virtual ground (transimpedance amps); B lines float.

# Nodal analysis: unknowns are the floating B-node voltages.
# KCL at B_j: sum_i G1_ij (VA_i - VB_j) + sum_k G2_jk (0 - VB_j) = 0
D = G1.sum(axis=0) + G2.sum(axis=1)
VB = (G1.T @ VA) / D
IC_kirchhoff = G2.T @ VB              # current flowing into each grounded C line

# Do it the brute-force way too: full Laplacian of the whole network
N = nA + nB + nC
L = np.zeros((N, N))
def link(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i in range(nA):
    for j in range(nB):
        link(i, nA + j, G1[i, j])
for j in range(nB):
    for k in range(nC):
        link(nA + j, nA + nB + k, G2[j, k])
fixed = list(range(nA)) + list(range(nA + nB, N))
free = list(range(nA, nA + nB))
Vfixed = np.concatenate([VA, np.zeros(nC)])
Vfree = -np.linalg.solve(L[np.ix_(free, free)], L[np.ix_(free, fixed)] @ Vfixed)
V = np.zeros(N); V[fixed] = Vfixed; V[free] = Vfree
I_inj = L @ V                          # current injected at each node
IC_full = -I_inj[nA + nB:]             # current absorbed by C lines

IC_formula = G2.T @ np.diag(1 / D) @ G1.T @ VA
print("Part 1: floating middle layer")
print("  full nodal solve :", np.round(IC_full, 6))
print("  closed form      :", np.round(IC_formula, 6))
print("  match:", np.allclose(IC_full, IC_formula))

# ---------- Part 2: triangular concurrency -> convolution ----------
n = 6
x = rng.uniform(-1, 1, n)   # voltages on family A (e.g. gate lines)
y = rng.uniform(-1, 1, n)   # voltages on family B (e.g. input lines)
W = np.ones((n, n))         # stored device weights at triple points
out = np.zeros(2 * n - 1)   # family C lines, index k = i + j
for i in range(n):
    for j in range(n):
        out[i + j] += W[i, j] * x[i] * y[j]   # bilinear 3-terminal device
print("\nPart 2: triple points with k = i + j, uniform weights")
print("  tri-grid output :", np.round(out, 6))
print("  np.convolve     :", np.round(np.convolve(x, y), 6))
print("  match:", np.allclose(out, np.convolve(x, y)))
