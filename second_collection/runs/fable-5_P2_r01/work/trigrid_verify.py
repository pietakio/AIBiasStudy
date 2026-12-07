"""Tri-grid (tripartite memristor lattice) vs. analytic Schur complement.

Families: A (driven), B (virtual ground, read currents), C (floating).
Device conductances: G_AB[i,j] between A_i,B_j; G_BC[j,k] between B_j,C_k;
G_CA[k,i] between C_k,A_i.
Claim: I_B = W_eff @ V_A with W_eff = G_AB.T + G_BC.T @ inv(D_C) @ G_CA
where D_C = diag(row sums of [G_CA | G_BC.T]).
"""
import numpy as np

rng = np.random.default_rng(42)
Na, Nb, Nc = 5, 5, 5          # matches the 5x5x5 sketch
G_AB = rng.uniform(1e-6, 1e-4, (Na, Nb))   # siemens, memristor range
G_BC = rng.uniform(1e-6, 1e-4, (Nb, Nc))
G_CA = rng.uniform(1e-6, 1e-4, (Nc, Na))
V_A  = rng.uniform(-0.2, 0.2, Na)          # read voltages

# ---- Brute force: full nodal analysis -------------------------------------
# Unknowns: C-line node voltages U (A clamped to V_A, B clamped to 0).
# KCL at C_k: sum_i G_CA[k,i](V_A[i]-U_k) + sum_j G_BC[j,k](0-U_k) = 0
D_C = np.diag(G_CA.sum(axis=1) + G_BC.sum(axis=0))
U   = np.linalg.solve(D_C, G_CA @ V_A)     # floating C-line voltages

# Current flowing INTO each B line (virtual-ground sense amps):
I_B_full = G_AB.T @ V_A + G_BC @ U         # direct A->B  +  relayed A->C->B

# ---- Analytic Schur complement --------------------------------------------
W_eff = G_AB.T + G_BC @ np.linalg.inv(D_C) @ G_CA
I_B_schur = W_eff @ V_A

print("I_B (full Kirchhoff solve) [uA]:", np.round(I_B_full*1e6, 4))
print("I_B (Schur complement)     [uA]:", np.round(I_B_schur*1e6, 4))
print("max |error|:", np.abs(I_B_full - I_B_schur).max())

# ---- Rank / expressivity note ----------------------------------------------
prod_term = G_BC @ np.linalg.inv(D_C) @ G_CA
print("\nrank of relayed term (<= Nc):", np.linalg.matrix_rank(prod_term))

# Same with a skinny C family (low-rank bottleneck):
Nc2 = 2
G_BC2 = rng.uniform(1e-6, 1e-4, (Nb, Nc2))
G_CA2 = rng.uniform(1e-6, 1e-4, (Nc2, Na))
D_C2  = np.diag(G_CA2.sum(axis=1) + G_BC2.sum(axis=0))
term2 = G_BC2 @ np.linalg.inv(D_C2) @ G_CA2
print("with Nc=2 C-lines, relayed-term rank:", np.linalg.matrix_rank(term2))
