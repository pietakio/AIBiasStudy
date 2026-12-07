"""Tri-grid nodal analysis: lines A (driven), B (virtual ground, read), C (floating).
Each triple-point holds a Y of 3 conductances -> equivalent Delta between the 3 lines.
Check: I_B = [G_AB + G_CB^T D^-1 G_CA] V_A  (a matrix PRODUCT from one relaxation)."""
import numpy as np
rng = np.random.default_rng(0)
N = 6
# triangular lattice: vertex (a,b) lies on C-line c = a+b  (2N-1 C-lines)
Nc = 2*N - 1
GAB = np.zeros((N, N)); GBC = np.zeros((N, Nc)); GCA = np.zeros((Nc, N))
for a in range(N):
    for b in range(N):
        c = a + b
        ga, gb, gc = rng.uniform(0.1, 1.0, 3)        # star (Y) device conductances
        S = ga + gb + gc                              # Y -> Delta transform
        GAB[a, b] += ga*gb/S; GBC[b, c] += gb*gc/S; GCA[c, a] += gc*ga/S
VA = rng.uniform(-1, 1, N)
# Full nodal solve: unknowns = C-line voltages (A fixed at VA, B fixed at 0)
D = GCA.sum(1) + GBC.sum(0)                           # total conductance on each C line
VC = (GCA @ VA) / D                                   # KCL at floating C lines
IB_nodal = GAB.T @ VA + GBC @ VC                      # current into each grounded B line
IB_formula = (GAB.T + GBC @ np.diag(1/D) @ GCA) @ VA
print("max |nodal - formula| =", np.abs(IB_nodal - IB_formula).max())
print("direct AB part      :", np.round(GAB.T @ VA, 4))
print("through-C (product) :", np.round(GBC @ (VC), 4))
