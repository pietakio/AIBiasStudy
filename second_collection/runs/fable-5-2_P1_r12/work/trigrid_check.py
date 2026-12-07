"""Sanity checks for a three-family (A, B, C) memristor grid.

Model: every wire is one node (ideal wires), a two-terminal linear device of
conductance G sits at every pairwise crossing, so the circuit is the complete
tripartite graph K_{n,n,n}.
"""
import itertools
import numpy as np

rng = np.random.default_rng(0)
n = 5
G_AB, G_BC, G_AC = (rng.uniform(0.1, 1.0, (n, n)) for _ in range(3))

# Full weighted Laplacian, node order A, B, C
Z = np.zeros((n, n))
W = np.block([[Z, G_AB, G_AC], [G_AB.T, Z, G_BC], [G_AC.T, G_BC.T, Z]])
L = np.diag(W.sum(1)) - W

# --- 1. Drive A, hold C at virtual ground, leave B floating -----------------
V_A = rng.uniform(-1, 1, n)
a, b, c = slice(0, n), slice(n, 2 * n), slice(2 * n, 3 * n)
V_B = np.linalg.solve(L[b, b], -L[b, a] @ V_A)          # KCL on floating wires
V = np.concatenate([V_A, V_B, np.zeros(n)])
I_C = -(L @ V)[c]                                        # current into C grounds

D_B = np.diag(G_AB.sum(0) + G_BC.sum(1))
M_eff = G_AC.T + G_BC.T @ np.linalg.inv(D_B) @ G_AB.T    # predicted transfer
print("1. Schur-complement formula holds:", np.allclose(I_C, M_eff @ V_A))
print("   floating-B voltages within hull of driven ones:",
      V_B.min() >= min(V_A.min(), 0) and V_B.max() <= max(V_A.max(), 0))
print("   |B-path| / |direct A-C path| contribution:",
      round(np.linalg.norm(G_BC.T @ np.linalg.inv(D_B) @ G_AB.T @ V_A)
            / np.linalg.norm(G_AC.T @ V_A), 3))

# --- 2. Frustration: antiferromagnetic Ising on K_{n,n} vs K_{n,n,n} --------
def ground(J):
    N = len(J)
    best = min(itertools.product([-1, 1], repeat=N),
               key=lambda s: np.array(s) @ J @ np.array(s))
    s = np.array(best)
    unsat = sum(J[i, j] > 0 and s[i] == s[j]
                for i in range(N) for j in range(i + 1, N))
    return unsat, int((J > 0).sum() // 2)

m = 3
O, Zm = np.ones((m, m)), np.zeros((m, m))
bip = np.block([[Zm, O], [O, Zm]])
tri = np.block([[Zm, O, O], [O, Zm, O], [O, O, Zm]])
print("2. unsatisfied AFM bonds in ground state (unsat, total):",
      "bipartite", ground(bip), "| tripartite", ground(tri))

# --- 3. Triple-point geometry: (i, j) meets C-wire k = i + j ----------------
# gated (multiplying) device at each triple point -> weighted convolution
av, bv = rng.uniform(0, 1, n), rng.uniform(0, 1, n)
I_k = np.zeros(2 * n - 1)
for i in range(n):
    for j in range(n):
        I_k[i + j] += av[i] * bv[j]          # unit weights
print("3. antidiagonal collection == polynomial product:",
      np.allclose(I_k, np.convolve(av, bv)))
print("   triple points:", n * n, "vs entries of a full 3-tensor:", n ** 3)

# --- 4. V/2 half-select with three families ---------------------------------
Vw = 1.0
volt = np.full(3 * n, Vw / 2)
volt[0], volt[n] = Vw, 0.0                   # select A_0 - B_0
drops = np.abs(volt[:, None] - volt[None, :]) * (W > 0)
vals, counts = np.unique(np.round(drops[np.triu_indices(3 * n, 1)], 6),
                         return_counts=True)
print("4. device voltage drops under V/2 scheme:", dict(zip(vals, counts)))
