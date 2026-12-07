"""Numerical checks for two tri-grid claims.

1. Floating middle layer: a tripartite resistor network (wire sets A, B, C,
   a two-terminal conductance at every pairwise crossing) with A driven,
   C held at 0 V and B left floating delivers
       I_C = (G_AC^T + G_BC^T D^-1 G_AB^T) V_A
   where D is the total conductance hanging on each B wire.

2. Triple-point lattice: wires A_i, B_j, C_k meet at one point iff k = i + j,
   so a multiplying element at each triple point sums a_i * b_j onto C_{i+j},
   which is the discrete convolution of a and b.
"""
import numpy as np

rng = np.random.default_rng(0)

# ---------- 1. floating middle layer, full nodal analysis ----------
nA, nB, nC = 6, 4, 5
G_AB = rng.uniform(1e-6, 1e-4, (nA, nB))   # siemens
G_BC = rng.uniform(1e-6, 1e-4, (nB, nC))
G_AC = rng.uniform(1e-6, 1e-4, (nA, nC))

N = nA + nB + nC
A = slice(0, nA)
B = slice(nA, nA + nB)
C = slice(nA + nB, N)

W = np.zeros((N, N))                        # weighted adjacency
W[A, B], W[B, C], W[A, C] = G_AB, G_BC, G_AC
W = W + W.T
L = np.diag(W.sum(axis=1)) - W              # graph Laplacian

V_A = rng.uniform(-0.2, 0.2, nA)
V = np.zeros(N)
V[A] = V_A
# B floats: net current into each B wire is zero -> solve L_BB V_B = -L_BA V_A
V[B] = np.linalg.solve(L[B, B], -L[B, A] @ V_A)
I_C_nodal = -(L @ V)[C]                     # current flowing into the grounded C wires

D = np.diag(G_AB.sum(axis=0) + G_BC.sum(axis=1))
W_eff = G_AC.T + G_BC.T @ np.linalg.inv(D) @ G_AB.T
I_C_formula = W_eff @ V_A

print("1. floating middle layer")
print("   max |nodal - formula| / max |I| =",
      np.abs(I_C_nodal - I_C_formula).max() / np.abs(I_C_nodal).max())
print("   rank of the through-B term:",
      np.linalg.matrix_rank(G_BC.T @ np.linalg.inv(D) @ G_AB.T), "(= nB =", nB, ")")

# ---------- 2. triple-point lattice as a convolver ----------
n = 7
a = rng.normal(size=n)
b = rng.normal(size=n)
I_Ck = np.zeros(2 * n - 1)
for i in range(n):
    for j in range(n):
        I_Ck[i + j] += a[i] * b[j]          # node (i, j) sits on C wire i + j

print("2. triple-point lattice")
print("   C wires needed for an n x n rhombus:", len(I_Ck), "(= 2n - 1)")
print("   max |lattice sum - np.convolve| =", np.abs(I_Ck - np.convolve(a, b)).max())
