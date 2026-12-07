"""Nodal analysis of a three-family (A, B, C) resistive grid with two-terminal
devices at pairwise crossings. A driven, C at virtual ground, B floating.
Checks the closed form  I_C = [G_AC^T + G_BC^T D^-1 G_AB^T] V_A."""
import numpy as np

rng = np.random.default_rng(0)
nA, nB, nC = 5, 6, 4
gmin, gmax = 1e-6, 1e-4                      # siemens, typical memristor range
G_AB = rng.uniform(gmin, gmax, (nA, nB))
G_BC = rng.uniform(gmin, gmax, (nB, nC))
G_AC = rng.uniform(gmin, gmax, (nA, nC))
V_A = rng.uniform(-0.2, 0.2, nA)

# Full Laplacian of the tripartite graph, nodes ordered [A | B | C]
N = nA + nB + nC
W = np.zeros((N, N))
a, b, c = slice(0, nA), slice(nA, nA + nB), slice(nA + nB, N)
W[a, b] = G_AB; W[b, c] = G_BC; W[a, c] = G_AC
W = W + W.T
L = np.diag(W.sum(1)) - W

# Solve: A fixed to V_A, C fixed to 0, B unknown (KCL)
V = np.zeros(N); V[a] = V_A
V[b] = np.linalg.solve(L[b, b], -L[b, a] @ V_A)
I_C_sim = -(L[c, :] @ V)                    # current flowing into the grounded C lines

D = np.diag(G_AB.sum(0) + G_BC.sum(1))
I_C_formula = (G_AC.T + G_BC.T @ np.linalg.inv(D) @ G_AB.T) @ V_A
print("max |sim - formula| =", np.abs(I_C_sim - I_C_formula).max())
print("product-term gain ~", np.abs(G_BC.T @ np.linalg.inv(D) @ G_AB.T).max() / gmax,
      "(relative to one device conductance)")

# Concurrency count on a planar triangular lattice: lines x=i, y=j, z=k with
# barycentric x+y+z = const  ->  triple points are only the (i,j,k) with i+j+k = n
n = 8
triples = [(i, j, n - i - j) for i in range(n + 1) for j in range(n + 1 - i)]
print(f"n={n}: triple junctions = {len(triples)}  vs  full tensor cells = {(n+1)**3}")
