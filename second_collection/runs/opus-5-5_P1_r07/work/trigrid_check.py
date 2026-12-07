"""Quick numerical checks for a three-family ("tri-grid") memristor network.

Model: each wire is an ideal equipotential node; each memristor is a linear
conductance between two wires. Families A, B, C with N wires each.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
GAB = rng.uniform(0.1, 1.0, (N, N))  # conductance between A_i and B_j
GBC = rng.uniform(0.1, 1.0, (N, N))  # between B_j and C_k
GAC = rng.uniform(0.1, 1.0, (N, N))  # between A_i and C_k

# Full Laplacian of the tripartite graph, node order [A | B | C]
W = np.zeros((3 * N, 3 * N))
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
W[A, B], W[B, C], W[A, C] = GAB, GBC, GAC
W = W + W.T
L = np.diag(W.sum(1)) - W

x = rng.uniform(-1, 1, N)  # input voltages on family A

# --- Mode 1: drive A, hold B and C at virtual ground -> two parallel MVMs
V = np.concatenate([x, np.zeros(N), np.zeros(N)])
I = -(L @ V)  # current flowing out of the network into each node's source
print("Mode 1: I_B == GAB^T x ?", np.allclose(I[B], GAB.T @ x))
print("Mode 1: I_C == GAC^T x ?", np.allclose(I[C], GAC.T @ x))
print("        (B-C devices see 0 V and contribute nothing)")

# --- Mode 2: drive A, ground C, let B float -> Kron reduction
# Solve Kirchhoff at floating B nodes: L_BB V_B = -L_BA V_A - L_BC V_C
VB = np.linalg.solve(L[B, B], -L[B, A] @ x)
V = np.concatenate([x, VB, np.zeros(N)])
I_C = -(L @ V)[C]
D = np.diag(GAB.sum(0) + GBC.sum(1))  # total conductance at each B wire
predicted = GAC.T @ x + GBC.T @ np.linalg.solve(D, GAB.T @ x)
print("\nMode 2: I_C == GAC^T x + GBC^T D^-1 GAB^T x ?", np.allclose(I_C, predicted))
M_eff = GAC.T + GBC.T @ np.linalg.inv(D) @ GAB.T
print("        effective map is still one fixed matrix; all entries >= 0:",
      bool((M_eff >= 0).all()))

# --- Star (Y) junction at a concurrent triple point == pairwise triangle
ga, gb, gc = rng.uniform(0.1, 1.0, 3)
Ls = np.zeros((4, 4))  # nodes: a, b, c, center
for n, g in enumerate([ga, gb, gc]):
    Ls[n, n] += g; Ls[3, 3] += g; Ls[n, 3] -= g; Ls[3, n] -= g
# eliminate the internal centre node (Schur complement)
Lred = Ls[:3, :3] - np.outer(Ls[:3, 3], Ls[3, :3]) / Ls[3, 3]
S = ga + gb + gc
delta = {"ab": ga * gb / S, "bc": gb * gc / S, "ac": ga * gc / S}
print("\nY junction == triangle of pairwise conductances (Y-Delta)?",
      np.isclose(-Lred[0, 1], delta["ab"]) and np.isclose(-Lred[1, 2], delta["bc"])
      and np.isclose(-Lred[0, 2], delta["ac"]))

# --- Power is a quadratic form: no trilinear term is possible passively
v = rng.uniform(-1, 1, 3 * N)
P_quad = v @ L @ v
P_pairs = sum(W[i, j] * (v[i] - v[j]) ** 2 for i in range(3 * N) for j in range(i + 1, 3 * N))
print("\nDissipated power == sum over PAIRS G_ij (V_i - V_j)^2 ?", np.isclose(P_quad, P_pairs))

# --- Concurrent triangular lattice with a multiplicative (3-terminal) junction
# Lines a=i, b=j, and a+b=const meet at one point, so k is fixed by (i, j).
# If each junction gives I = g_ij * x_i * z_k (z sets conductance via a gate),
# summing current on B wires gives y_j = sum_i g_ij x_i z_{i+j}.
# With uniform g this is a cross-correlation of x and z:
x2, z2 = rng.uniform(-1, 1, N), rng.uniform(-1, 1, 2 * N)
y = np.array([sum(x2[i] * z2[i + j] for i in range(N)) for j in range(N)])
y_ref = np.correlate(z2, x2, mode="valid")[:N]
print("\nUniform multiplicative tri-grid == cross-correlation?", np.allclose(y, y_ref))
