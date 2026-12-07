"""Sanity checks for the tri-grid memristor idea.

Wire families A, B, C. Two-terminal conductances:
  P[i,j] : A_i -- B_j     Q[j,k] : B_j -- C_k     R[i,k] : A_i -- C_k
"""
import numpy as np
rng = np.random.default_rng(0)

# ---------- Check 1: floating middle layer = Kron reduction -------------
nA, nB, nC = 5, 3, 4
P = rng.uniform(0.1, 1, (nA, nB))
Q = rng.uniform(0.1, 1, (nB, nC))
R = rng.uniform(0.1, 1, (nA, nC))
VA = rng.uniform(-1, 1, nA)

# Brute force: build the full node Laplacian, fix V_A, ground C, solve for floating B.
n = nA + nB + nC
W = np.zeros((n, n))
a, b, c = slice(0, nA), slice(nA, nA + nB), slice(nA + nB, n)
W[a, b] = P; W[b, c] = Q; W[a, c] = R
W = W + W.T
L = np.diag(W.sum(1)) - W
VB = np.linalg.solve(L[b, b], -L[b, a] @ VA)          # KCL at floating B nodes (V_C = 0)
I_C = -(L[c, a] @ VA + L[c, b] @ VB)                  # current flowing INTO grounded C wires

# Closed form: G_eff = R + P D^-1 Q,  D = diag(sum_i P_ij + sum_k Q_jk)
D = P.sum(0) + Q.sum(1)
G_eff = R + P @ np.diag(1 / D) @ Q
print("Check 1  floating-B readout == (R + P D^-1 Q)^T V_A :",
      np.allclose(I_C, G_eff.T @ VA))
print("         V_B is a normalized weighted average of V_A:",
      np.allclose(VB, (P.T @ VA) / D))

# ---------- Check 2: triangular geometry forces k = i + j ---------------
# Lines at 0, 60, 120 degrees through a triangular lattice. Use lattice
# coords (i, j): A-lines are i = const, B-lines are j = const, and the third
# direction's lines are i + j = const.  Count which (A_i, C_k) pairs actually
# cross inside an n x n rhombus.
n = 6
cross_AC = np.zeros((n, 2 * n - 1), dtype=int)
for i in range(n):
    for j in range(n):
        cross_AC[i, i + j] = 1
print("\nCheck 2  A-C crossing pattern inside an n x n rhombus (rows A_i, cols C_k):")
print(cross_AC)
print("         -> banded: this is the sparsity pattern of a convolution matrix.")

# ---------- Check 3: linear devices give SUMS on C, gated devices give CONVOLUTION
x = rng.uniform(-1, 1, n)   # voltages on A
y = rng.uniform(-1, 1, n)   # voltages on B
# (a) passive two-terminal devices A-C and B-C, unit conductance, C at virtual ground
I_lin = np.zeros(2 * n - 1)
for i in range(n):
    for j in range(n):
        I_lin[i + j] += x[i] + y[j]
# (b) three-terminal device at each triple point: channel B_j -> C_k, gate on A_i,
#     small-signal conductance proportional to gate voltage:  I = w_ij * x_i * y_j
w = np.ones((n, n))
I_gated = np.zeros(2 * n - 1)
for i in range(n):
    for j in range(n):
        I_gated[i + j] += w[i, j] * x[i] * y[j]
print("\nCheck 3  gated triple-point devices: C currents == np.convolve(x, y):",
      np.allclose(I_gated, np.convolve(x, y)))
print("         passive devices: C currents == convolve(x,1)+convolve(1,y) (just sums):",
      np.allclose(I_lin, np.convolve(x, np.ones(n)) + np.convolve(np.ones(n), y)))
