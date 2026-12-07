"""Tri-grid (tripartite) memristor network: full Kirchhoff solve vs. Schur-complement prediction.

Geometry: three wire families A (driven), B (virtual ground, read currents), C (floating).
Devices: memristor conductances G_AB (nA x nB), G_AC (nA x nC), G_BC (nB x nC).
Claim:  I_B = [G_AB^T + G_BC D_C^{-1} G_AC^T] V_A   with  D_C = diag(colsum G_AC + colsum G_BC).
"""
import numpy as np

rng = np.random.default_rng(7)
nA, nB, nC = 5, 4, 6

# random positive conductances (mS scale)
G_AB = rng.uniform(0.1, 1.0, (nA, nB))
G_AC = rng.uniform(0.1, 1.0, (nA, nC))
G_BC = rng.uniform(0.1, 1.0, (nB, nC))
V_A  = rng.uniform(-1, 1, nA)

# ---------- ground truth: full nodal analysis ----------
# unknowns: V_C (floating). V_B = 0 (virtual ground), V_A known.
# KCL at C_k: sum_i G_AC[i,k](V_Ai - V_Ck) + sum_j G_BC[j,k](0 - V_Ck) = 0
D_C = np.diag(G_AC.sum(axis=0) + G_BC.sum(axis=0))
V_C = np.linalg.solve(D_C, G_AC.T @ V_A)

# current flowing INTO each B wire (collected at virtual ground)
I_B_full = G_AB.T @ V_A + G_BC @ V_C

# ---------- prediction: Schur complement formula ----------
W_eff = G_AB.T + G_BC @ np.linalg.inv(D_C) @ G_AC.T
I_B_pred = W_eff @ V_A

print("max |full - schur| :", np.max(np.abs(I_B_full - I_B_pred)))

# ---------- sanity check vs. an independent brute-force solve ----------
# Build the complete (nA+nB+nC) Laplacian of the tripartite network, clamp A and B,
# solve only for C, recompute B currents. Independent code path.
N = nA + nB + nC
L = np.zeros((N, N))
def add(i, j, g):
    L[i,i] += g; L[j,j] += g; L[i,j] -= g; L[j,i] -= g
for i in range(nA):
    for j in range(nB): add(i, nA+j, G_AB[i,j])
    for k in range(nC): add(i, nA+nB+k, G_AC[i,k])
for j in range(nB):
    for k in range(nC): add(nA+j, nA+nB+k, G_BC[j,k])

V = np.zeros(N); V[:nA] = V_A                      # V_B = 0
free = slice(nA+nB, N)                              # C floating
V[free] = np.linalg.solve(L[free, free], -L[free, :nA+nB] @ V[:nA+nB])
I_B_brute = -(L @ V)[nA:nA+nB]                      # current absorbed by each clamped B node

print("max |brute - schur| :", np.max(np.abs(I_B_brute - I_B_pred)))

# ---------- what the composition term looks like ----------
print("\nDirect term   G_AB^T (nB x nA), fro norm: %.3f" % np.linalg.norm(G_AB.T))
print("Product term  G_BC D^-1 G_AC^T, fro norm: %.3f" % np.linalg.norm(G_BC @ np.linalg.inv(D_C) @ G_AC.T))

# pure 'composition machine': remove direct AB devices entirely
W_pure = G_BC @ np.linalg.inv(D_C) @ G_AC.T
print("\nPure two-stage mode (G_AB = 0): rank of W_pure =", np.linalg.matrix_rank(W_pure),
      " (min(nA,nB,nC) =", min(nA,nB,nC), ")")

# ---------- the same effect as a BUG in read mode ----------
# try to read a single device G_AB[0,0] by driving A_0 only, reading B_0,
# with C fabricated but unused (floating): sneak contamination through C.
V_test = np.zeros(nA); V_test[0] = 1.0
I_read = (W_eff @ V_test)[0]
print("\nSingle-device read of G_AB[0,0]=%.3f  ->  measured %.3f  (%.0f%% error from C-layer sneak paths)"
      % (G_AB[0,0], I_read, 100*abs(I_read-G_AB[0,0])/G_AB[0,0]))
