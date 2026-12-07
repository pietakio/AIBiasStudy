"""
Tri-grid memristor network: quick numerical checks.

Model (kagome-style tri-grid): three families of wires A, B, C (N each).
Every pair of families crosses, with a memristor (conductance) at each
crossing -> a weighted complete tripartite graph K_{N,N,N}.

Check 1: drive A with voltages, hold B at virtual ground, let C FLOAT.
Claim: I_B = [G_BA + G_BC D_C^{-1} G_CA] V_A, where D_C = diag(row sums of C's conductances)
i.e. the floating layer acts as a physical 'hidden layer' (Schur complement).

Check 2: true triangular lattice (all three lines meet at each node, a+b = c).
With a multiplicative (gated / memtransistor-like) junction and uniform weights,
output on B-line b is the cross-correlation of the A-input and the C-input.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5

# --- Check 1: full Kirchhoff nodal solve vs. closed form ---------------------
G_AB = rng.uniform(0.1, 1.0, (N, N))
G_BC = rng.uniform(0.1, 1.0, (N, N))
G_CA = rng.uniform(0.1, 1.0, (N, N))

# Build full 3N x 3N conductance (Laplacian) matrix; node order A, B, C
W = np.zeros((3 * N, 3 * N))
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
W[A, B] = G_AB; W[B, A] = G_AB.T
W[B, C] = G_BC; W[C, B] = G_BC.T
W[C, A] = G_CA; W[A, C] = G_CA.T
L = np.diag(W.sum(1)) - W

V_A = rng.uniform(-1, 1, N)
V_B = np.zeros(N)                    # virtual ground
# Floating C: net current into each C node = 0  ->  L_CC V_C = -(L_CA V_A + L_CB V_B)
V_C = np.linalg.solve(L[C, C], -(L[C, A] @ V_A + L[C, B] @ V_B))
V = np.concatenate([V_A, V_B, V_C])
I_B_sim = -(L @ V)[B]                # current flowing out of B nodes into the sense amps

D_C = np.diag(G_BC.sum(0) + G_CA.sum(1))
G_eff = G_AB.T + G_BC @ np.linalg.inv(D_C) @ G_CA
I_B_formula = G_eff @ V_A
print("Check 1 (floating hidden layer = Schur complement)")
print("  max |sim - formula| =", np.abs(I_B_sim - I_B_formula).max())

# --- Check 2: triangular lattice index structure -> correlation -------------
# Lattice points (a, b); A-line a, B-line b, C-line c = a + b pass through it.
M = 8
x = rng.uniform(0, 1, M)             # voltages on A lines
g = rng.uniform(0, 1, 2 * M)         # gate signals on C lines (c = 0..2M-2)
I_B = np.zeros(M)
for a in range(M):
    for b in range(M):
        c = a + b
        I_B[b] += x[a] * g[c]        # multiplicative junction, uniform weight
corr = np.array([sum(x[a] * g[a + b] for a in range(M)) for b in range(M)])
print("Check 2 (triangular lattice + multiplicative junction = correlation)")
print("  max |lattice - correlation| =", np.abs(I_B - corr).max())
