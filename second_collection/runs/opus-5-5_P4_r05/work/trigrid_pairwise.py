"""
Tri-grid, 'pairwise' version: three line families A, B, C.
Two-terminal memristors at every A-B, B-C, A-C crossing (offset lines, kagome-like).
Drive A with voltages, hold C at virtual ground, leave B floating.
Full nodal analysis vs. the closed-form prediction:
    I_C = (G_AC^T + G_BC^T D_B^{-1} G_AB^T) V_A
where D_B = diag(sum of all conductances touching each B line).
"""
import numpy as np

rng = np.random.default_rng(0)
nA, nB, nC = 5, 4, 6
G_AB = rng.uniform(1e-6, 1e-4, (nA, nB))   # siemens
G_BC = rng.uniform(1e-6, 1e-4, (nB, nC))
G_AC = rng.uniform(1e-6, 1e-4, (nA, nC))
V_A = rng.uniform(-0.2, 0.2, nA)           # read voltages

# --- full Kirchhoff solve: unknowns are the floating B-line voltages ---
# KCL at B line b: sum_a G_ab (V_a - V_b) + sum_c G_bc (0 - V_b) = 0
D_B = G_AB.sum(0) + G_BC.sum(1)
V_B = (G_AB.T @ V_A) / D_B
# current into each grounded C line
I_C_full = G_AC.T @ V_A + G_BC.T @ V_B

# --- closed form ---
M = G_AC.T + G_BC.T @ np.diag(1 / D_B) @ G_AB.T
I_C_pred = M @ V_A

print("full solve :", I_C_full)
print("prediction :", I_C_pred)
print("max rel err:", np.max(np.abs(I_C_full - I_C_pred) / np.abs(I_C_full)))

# --- generic nodal-analysis cross-check (build the full Laplacian) ---
n = nA + nB + nC
L = np.zeros((n, n))
def add(i, j, g):
    L[i, i] += g; L[j, j] += g; L[i, j] -= g; L[j, i] -= g
for a in range(nA):
    for b in range(nB): add(a, nA + b, G_AB[a, b])
    for c in range(nC): add(a, nA + nB + c, G_AC[a, c])
for b in range(nB):
    for c in range(nC): add(nA + b, nA + nB + c, G_BC[b, c])
Bidx = np.arange(nA, nA + nB); Aidx = np.arange(nA); Cidx = np.arange(nA + nB, n)
VB2 = np.linalg.solve(L[np.ix_(Bidx, Bidx)], -L[np.ix_(Bidx, Aidx)] @ V_A)
V = np.zeros(n); V[Aidx] = V_A; V[Bidx] = VB2
I_into_C = -(L @ V)[Cidx]  # current flowing into the grounded C nodes
print("Laplacian check max rel err:", np.max(np.abs(I_into_C - I_C_full) / np.abs(I_C_full)))

# --- Y-Delta: a passive 3-terminal 'star' junction is just 3 pairwise conductances ---
ga, gb, gc = 2e-5, 5e-5, 3e-5
s = ga + gb + gc
print("\nY->Delta equivalent pairwise conductances:",
      dict(AB=ga * gb / s, BC=gb * gc / s, AC=ga * gc / s))
