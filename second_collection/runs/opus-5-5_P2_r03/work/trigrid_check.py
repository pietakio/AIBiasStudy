"""Numerical checks for two readings of a three-family ("tri-grid") memristive array.

Reading 1: two-terminal memristors at pairwise crossings (A-B, B-C, C-A).
  Drive A, hold C at virtual ground, leave B floating -> solve the nodal equations
  and compare with the Kron-reduction (Schur complement) closed form.

Reading 2: three lines concurrent at each triangular-lattice node, with a
  three-terminal (gated, bilinear) device at each triple point. Lines indexed
  A_i, B_j, C_k with concurrency when k = i + j. Check that the output currents
  are a weighted discrete convolution of the two input vectors.
"""
import numpy as np

rng = np.random.default_rng(0)
n = 6

# ---------------- Reading 1: tripartite two-terminal network ----------------
GAB = rng.uniform(1e-6, 1e-4, (n, n))  # conductance A_i -- B_j
GBC = rng.uniform(1e-6, 1e-4, (n, n))  # B_j -- C_k
GAC = rng.uniform(1e-6, 1e-4, (n, n))  # A_i -- C_k
VA = rng.uniform(-0.2, 0.2, n)
VC = np.zeros(n)                      # virtual ground (TIA inputs)

# KCL on floating B lines: sum_i GAB_ij (VA_i - VB_j) + sum_k GBC_jk (VC_k - VB_j) = 0
DB = np.diag(GAB.sum(0) + GBC.sum(1))
VB = np.linalg.solve(DB, GAB.T @ VA + GBC @ VC)
IC_nodal = GAC.T @ (VA - 0) + GBC.T @ VB        # current into each C line

M = GAC.T + GBC.T @ np.linalg.inv(DB) @ GAB.T   # Kron-reduced transfer matrix
print("Reading 1: max |I_C(nodal) - M V_A| =", np.abs(IC_nodal - M @ VA).max())
print("           floating-B voltages (V):", np.round(VB, 4))

# ---------------- Reading 2: bilinear devices at triple points ----------------
# Device at node (i, j) couples A_i (signal x_i), B_j (gate y_j) and C_{i+j} (output).
# Idealized triode: I = w_ij * x_i * y_j  (plus a quadratic error term below).
W = rng.uniform(0.5, 1.5, (n, n))
x = rng.uniform(0, 0.1, n)
y = rng.uniform(0, 1.0, n)
IC = np.zeros(2 * n - 1)
for i in range(n):
    for j in range(n):
        IC[i + j] += W[i, j] * x[i] * y[j]

conv = np.convolve(x, y)  # unweighted reference
IC_unit = np.zeros(2 * n - 1)
for i in range(n):
    for j in range(n):
        IC_unit[i + j] += x[i] * y[j]
print("\nReading 2: unit weights == np.convolve(x, y):", np.allclose(IC_unit, conv))
print("           stored tensor entries on n^2 nodes:", n * n, " vs full n^3 =", n ** 3)

# Triode non-ideality: I = w (y - Vt) x - w x^2 / 2  -> relative error vs ideal bilinear
Vt = 0.0
IC_tri = np.zeros(2 * n - 1)
for i in range(n):
    for j in range(n):
        IC_tri[i + j] += W[i, j] * ((y[j] - Vt) * x[i] - 0.5 * x[i] ** 2)
print("           triode quadratic-term relative error:",
      np.round(np.abs(IC_tri - IC) / np.abs(IC), 3))
