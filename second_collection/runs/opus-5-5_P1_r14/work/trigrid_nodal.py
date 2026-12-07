"""Nodal (Kirchhoff) analysis of a three-family 'tri-grid' of memristive crosspoints.

Wire families A, B, C. Each wire is one equipotential node. Two-terminal devices
sit between wires of different families: conductance matrices G_AB, G_AC, G_BC.

Mode 1: drive A, hold B and C at virtual ground (TIAs)  -> two ordinary MVMs.
Mode 2: drive A, hold B at virtual ground, leave C floating -> Schur complement.
"""
import numpy as np

rng = np.random.default_rng(0)
nA, nB, nC = 5, 4, 3
GAB = rng.uniform(1e-6, 1e-4, (nA, nB))
GAC = rng.uniform(1e-6, 1e-4, (nA, nC))
GBC = rng.uniform(1e-6, 1e-4, (nB, nC))
VA = rng.uniform(-0.2, 0.2, nA)

# Full Laplacian of the network (nodes ordered A, B, C)
N = nA + nB + nC
W = np.zeros((N, N))
a, b, c = slice(0, nA), slice(nA, nA + nB), slice(nA + nB, N)
W[a, b] = GAB; W[a, c] = GAC; W[b, c] = GBC
W = W + W.T
L = np.diag(W.sum(1)) - W

def solve(fixed_idx, fixed_V):
    """Fix voltages on some nodes, solve KCL for the rest, return all V and injected currents."""
    free = np.setdiff1d(np.arange(N), fixed_idx)
    V = np.zeros(N); V[fixed_idx] = fixed_V
    if len(free):
        V[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fixed_idx)] @ fixed_V)
    return V, L @ V   # current injected into each node by the sources

idxA, idxB, idxC = np.arange(nA), np.arange(nA, nA + nB), np.arange(nA + nB, N)

# Mode 1
V, I = solve(np.r_[idxA, idxB, idxC], np.r_[VA, np.zeros(nB + nC)])
print("Mode 1: I_B == -G_AB^T V_A ?", np.allclose(I[idxB], -GAB.T @ VA))
print("        I_C == -G_AC^T V_A ?", np.allclose(I[idxC], -GAC.T @ VA))

# Mode 2: C floating
V, I = solve(np.r_[idxA, idxB], np.r_[VA, np.zeros(nB)])
DC = np.diag(GAC.sum(0) + GBC.sum(0))           # total conductance on each C wire
Geff = GAB.T + GBC @ np.linalg.inv(DC) @ GAC.T  # Schur complement
print("Mode 2: I_B == -(G_AB^T + G_BC D_C^-1 G_AC^T) V_A ?", np.allclose(I[idxB], -Geff @ VA))
print("        floating C voltages:", np.round(V[idxC], 4))
print("        rank of product term:", np.linalg.matrix_rank(GBC @ np.linalg.inv(DC) @ GAC.T),
      "(<= nC =", nC, ")")

# Linearity check: is the output ever bilinear (needed for a true 3-index tensor contraction)?
V1, I1 = solve(np.r_[idxA, idxB], np.r_[VA, np.zeros(nB)])
V2, I2 = solve(np.r_[idxA, idxB], np.r_[2 * VA, np.zeros(nB)])
print("Output scales linearly with input (no bilinear term):", np.allclose(I2, 2 * I1))
