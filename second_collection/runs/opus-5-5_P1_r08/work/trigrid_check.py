"""Quick numerical checks for a three-layer (A, B, C) resistive crossbar.

Model: two-terminal memristors (conductances) at pairwise crossings
A-B, B-C, A-C. Solve the circuit with Kirchhoff's laws (nodal analysis).
"""
import numpy as np

rng = np.random.default_rng(0)
nA, nB, nC = 4, 5, 3
G_AB = rng.uniform(0.1, 1, (nA, nB))
G_BC = rng.uniform(0.1, 1, (nB, nC))
G_AC = rng.uniform(0.1, 1, (nA, nC))
V_A = rng.uniform(-1, 1, nA)

# --- Case 1: B lines left floating, C lines at virtual ground, A driven ---
# KCL at each floating B line: sum of currents in = 0
#   sum_i G_AB[i,j](V_A[i]-V_B[j]) + sum_k G_BC[j,k](0 - V_B[j]) = 0
D_B = G_AB.sum(0) + G_BC.sum(1)            # total conductance on each B line
V_B = (G_AB.T @ V_A) / D_B
I_C_circuit = G_AC.T @ V_A + G_BC.T @ V_B  # current into each grounded C line

# Closed-form Kron reduction (Schur complement)
M_eff = G_AC.T + G_BC.T @ np.diag(1 / D_B) @ G_AB.T
print("Floating-B result matches G_AC^T + G_BC^T D_B^-1 G_AB^T:",
      np.allclose(I_C_circuit, M_eff @ V_A))

# --- Case 2: star (Y) three-terminal cell is equivalent to a delta ---
# Three conductances g1,g2,g3 from lines A,B,C to one shared internal node.
g = rng.uniform(0.1, 1, 3)
V = rng.uniform(-1, 1, 3)
Vn = (g @ V) / g.sum()                     # internal node voltage
I_star = g * (V - Vn)                      # current out of each line
# Delta equivalent: G_xy = g_x g_y / (g1+g2+g3)
S = g.sum()
Gd = np.outer(g, g) / S
np.fill_diagonal(Gd, 0)
I_delta = np.array([sum(Gd[x, y] * (V[x] - V[y]) for y in range(3)) for x in range(3)])
print("Y cell == delta of pairwise conductances:", np.allclose(I_star, I_delta))

# --- Case 3: parameter count of a planar triangular grid ---
# Nodes where all three families meet satisfy i + j + k = const,
# so a planar grid has O(N^2) triple-nodes, not N^3.
for N in (8, 32, 128):
    triples = sum(1 for i in range(N) for j in range(N)
                  if 0 <= (N - 1) - i - j + (N - 1) // 2 < N)
    print(f"N={N:4d}: triple-intersection nodes ~ {triples:6d}  vs full 3-tensor N^3 = {N**3}")
