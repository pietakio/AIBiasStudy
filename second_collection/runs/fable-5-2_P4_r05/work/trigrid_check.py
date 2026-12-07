"""Numerical checks for the tri-grid (three wire families) idea.

Check 1: three families A, B, C with a two-terminal memristor at every pairwise
         crossing. Drive A, ground C, let B float. Does the full Kirchhoff solve
         match  I_C = (G_CA + G_CB D_B^-1 G_BA) V_A ?

Check 2: triangular lattice where one wire of each family meets at every node,
         so the indices obey i + j + k = const. If each node multiplies its A and
         B signals and dumps the result on its C wire, is the C read-out the
         convolution of the two input vectors?
"""
import numpy as np

rng = np.random.default_rng(0)
N = 6

# ---------- Check 1: floating middle layer = Schur complement ----------
G_AB = rng.uniform(0.1, 1.0, (N, N))   # conductance between A_i and B_j
G_BC = rng.uniform(0.1, 1.0, (N, N))   # between B_j and C_k
G_AC = rng.uniform(0.1, 1.0, (N, N))   # between A_i and C_k

# Full weighted graph Laplacian on 3N nodes, ordered [A, B, C]
W = np.zeros((3 * N, 3 * N))
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
W[A, B], W[B, A] = G_AB, G_AB.T
W[B, C], W[C, B] = G_BC, G_BC.T
W[A, C], W[C, A] = G_AC, G_AC.T
L = np.diag(W.sum(1)) - W

V_A = rng.normal(size=N)
V_C = np.zeros(N)
# B floats: zero net current at each B node  ->  L_BB V_B = -(L_BA V_A + L_BC V_C)
V_B = np.linalg.solve(L[B, B], -(L[B, A] @ V_A + L[B, C] @ V_C))
V = np.concatenate([V_A, V_B, V_C])
I_C_full = -(L @ V)[C]                 # current flowing into the grounded C wires

D_B = np.diag(G_AB.sum(0) + G_BC.sum(1))
M_eff = G_AC.T + G_BC.T @ np.linalg.inv(D_B) @ G_AB.T
I_C_formula = M_eff @ V_A

print("Check 1  max |full solve - formula| =", np.abs(I_C_full - I_C_formula).max())
# B voltages are conductance-weighted averages of their neighbours:
print("         B voltages inside [min, max] of driven voltages:",
      bool(V_B.min() >= min(V_A.min(), 0) and V_B.max() <= max(V_A.max(), 0)))

# ---------- Check 2: triple-point lattice = convolution wiring ----------
x = rng.normal(size=N)                 # signal on A wires
y = rng.normal(size=N)                 # signal on B wires
out = np.zeros(2 * N - 1)              # C wires, labelled by k = i + j
for i in range(N):
    for j in range(N):
        out[i + j] += x[i] * y[j]      # node (i, j) sits on C wire i + j
print("Check 2  max |tri-grid readout - np.convolve| =",
      np.abs(out - np.convolve(x, y)).max())

# with a stored weight at each node the readout is a *weighted* convolution;
# number of independent triple points vs. a general 3-index tensor:
print(f"         triple points: {N*N}   general rank-3 tensor entries: {N**3}")
