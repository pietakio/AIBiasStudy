"""
Tri-grid memristor network sketches.

Part 1: Passive tri-grid (three line families A, B, C; a two-terminal memristor at
every pairwise crossing). Drive A with voltages, hold C at virtual ground, let B float.
Check the predicted closed form against a full Kirchhoff (nodal analysis) solve:
    I_C = [G_AC^T + G_BC^T D_B^{-1} G_AB^T] V_A,   D_B = diag(row sums of B's conductances)

Part 2: Triangular lattice with a 3-terminal device (memtransistor) at each vertex where
lines i (A), j (B), k (C) meet, i.e. k = i + j. Gate line C modulates the A->B conductance
(G = W_ij * u_k in the linear regime), so the output is I_j = sum_i W_ij x_i u_{i+j}.
With uniform W this becomes a cross-correlation of two *input* vectors in one step.
"""
import numpy as np

rng = np.random.default_rng(0)

# ---------------- Part 1: passive tri-grid ----------------
nA, nB, nC = 5, 4, 6
G_AB = rng.uniform(0.1, 1.0, (nA, nB))
G_BC = rng.uniform(0.1, 1.0, (nB, nC))
G_AC = rng.uniform(0.1, 1.0, (nA, nC))
V_A = rng.uniform(-1, 1, nA)

# Full nodal solve: unknowns are B-node voltages; A fixed at V_A, C fixed at 0.
# KCL at each B node b: sum_a G_ab (V_a - V_b) + sum_c G_bc (0 - V_b) = 0
D_B = G_AB.sum(0) + G_BC.sum(1)
V_B = (G_AB.T @ V_A) / D_B
# Current flowing into each grounded C line:
I_C_kirchhoff = G_AC.T @ V_A + G_BC.T @ V_B

I_C_formula = (G_AC.T + G_BC.T @ np.diag(1 / D_B) @ G_AB.T) @ V_A
print("Part 1 passive tri-grid: closed form matches Kirchhoff solve:",
      np.allclose(I_C_kirchhoff, I_C_formula))

# Show it's still just ONE effective linear map (no new nonlinearity):
M_eff = G_AC.T + G_BC.T @ np.diag(1 / D_B) @ G_AB.T
V2 = rng.uniform(-1, 1, nA)
print("  linear in V_A (superposition holds):",
      np.allclose(M_eff @ (V_A + V2), M_eff @ V_A + M_eff @ V2))

# ---------------- Part 2: triangular lattice + 3-terminal devices ----------------
n = 6
x = rng.uniform(0, 1, n)          # voltages on A lines (index i)
u = rng.uniform(0, 1, 2 * n - 1)  # gate signals on C lines (index k = i + j)
W = np.ones((n, n))               # uniform programmed weights

I = np.array([sum(W[i, j] * x[i] * u[i + j] for i in range(n)) for j in range(n)])
# Compare with a cross-correlation of x against u
I_corr = np.array([np.dot(x, u[j:j + n]) for j in range(n)])
print("Part 2 triangular lattice, uniform W: output == correlation(x, u):",
      np.allclose(I, I_corr))

# Bilinear check: doubling the gate signal doubles the output (not affine in u alone)
I2 = np.array([sum(W[i, j] * x[i] * 2 * u[i + j] for i in range(n)) for j in range(n)])
print("  bilinear in (x, u):", np.allclose(I2, 2 * I))

# Parameter counting: pairwise crossbars vs a full 3-tensor
N = 64
print(f"\nParameter count for N={N} lines per family:")
print(f"  passive kagome tri-grid (3 pairwise crossbars): {3 * N * N:,}")
print(f"  triangular lattice, 1 device per vertex:        ~{N * N:,}")
print(f"  full 3-tensor W_abc:                            {N ** 3:,}")
