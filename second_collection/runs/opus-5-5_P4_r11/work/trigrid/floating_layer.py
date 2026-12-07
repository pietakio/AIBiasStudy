"""Tri-grid resistor network: three line families A, B, C.
Two-terminal memristors at A-B, B-C, A-C crossings.
Check: drive A, hold C at virtual ground, let B float.
Prediction: I_C = (G_AC^T + G_BC^T D_B^{-1} G_AB^T) V_A   (Schur complement)
"""
import numpy as np
rng = np.random.default_rng(0)
nA, nB, nC = 5, 4, 3
G_AB = rng.uniform(0.1, 1, (nA, nB))
G_BC = rng.uniform(0.1, 1, (nB, nC))
G_AC = rng.uniform(0.1, 1, (nA, nC))
V_A = rng.uniform(-1, 1, nA)

# Full nodal analysis: build the Laplacian of the tripartite graph
n = nA + nB + nC
A = slice(0, nA); B = slice(nA, nA + nB); C = slice(nA + nB, n)
W = np.zeros((n, n))
W[A, B] = G_AB; W[B, C] = G_BC; W[A, C] = G_AC
W = W + W.T
L = np.diag(W.sum(1)) - W
# Known voltages: A = V_A, C = 0. Unknown: B. Solve L_BB V_B = -L_BA V_A
V_B = np.linalg.solve(L[B, B], -L[B, A] @ V_A)
V = np.concatenate([V_A, V_B, np.zeros(nC)])
I_C_sim = -(L @ V)[C]          # current flowing out of C nodes into virtual ground

D_B = G_AB.sum(0) + G_BC.sum(1)
M_eff = G_AC.T + G_BC.T @ np.diag(1 / D_B) @ G_AB.T
print("simulated I_C :", I_C_sim)
print("predicted I_C :", M_eff @ V_A)
print("max error     :", np.abs(I_C_sim - M_eff @ V_A).max())

# Sensitivity: how many effective-matrix entries move when ONE device changes?
eps = 1e-3
G_AB2 = G_AB.copy(); G_AB2[0, 0] += eps
D2 = G_AB2.sum(0) + G_BC.sum(1)
M2 = G_AC.T + G_BC.T @ np.diag(1 / D2) @ G_AB2.T
print("entries of M_eff changed by tweaking one A-B device:",
      int((np.abs(M2 - M_eff) > 1e-12).sum()), "of", M_eff.size)
