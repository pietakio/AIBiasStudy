"""Numerical checks for the tri-grid (three wire families A, B, C) crossbar.

Geometry as read from the sketch: 5 wires per family, A-B crossings labelled R_ij,
and the C wires run along the diagonals of the A-B matrix: k = i - j + 2.
"""
import numpy as np

rng = np.random.default_rng(0)
n, s = 5, 2

# ---- 1. Geometry / counting --------------------------------------------------
triple = [(i, j, i - j + s) for i in range(n) for j in range(n) if 0 <= i - j + s < n]
print(f"triple points (A,B,C coincide): {len(triple)}")
print(f"A-B crossings with no C wire  : {n*n - len(triple)}  (same for B-C, A-C)")
print(f"distinct crossing points      : {len(triple) + 3*(n*n - len(triple))}")
for k in range(n):
    print(f"  c{k} passes through", [f"R{i}{j}" for (i, j, kk) in triple if kk == k])

# ---- 2. Linear tripartite network: drive A, ground C, float B ----------------
GAB, GBC, GAC = (rng.uniform(0.1, 1.0, (n, n)) for _ in range(3))

def laplacian(GAB, GBC, GAC):
    Z = np.zeros((n, n))
    W = np.block([[Z, GAB, GAC], [GAB.T, Z, GBC], [GAC.T, GBC.T, Z]])
    return np.diag(W.sum(1)) - W

L = laplacian(GAB, GBC, GAC)
A, B, C = slice(0, n), slice(n, 2 * n), slice(2 * n, 3 * n)
VA = rng.uniform(-1, 1, n)

VB = np.linalg.solve(L[B, B], -L[B, A] @ VA)          # KCL on floating B, V_C = 0
IC_nodal = GAC.T @ VA + GBC.T @ VB                    # current into grounded C
DB = np.diag(GAB.sum(0) + GBC.sum(1))
IC_formula = (GAC.T + GBC.T @ np.linalg.inv(DB) @ GAB.T) @ VA
print("\nskip + two-hop formula matches nodal solve:", np.allclose(IC_nodal, IC_formula))

# Same with adjacent-layer devices only (G_AC = 0): a folded 2n x n crossbar
L2 = laplacian(GAB, GBC, np.zeros((n, n)))
VB2 = np.linalg.solve(L2[B, B], -L2[B, A] @ VA)
print("adjacent-only case = G_BC^T D^-1 G_AB^T V_A :",
      np.allclose(GBC.T @ VB2, GBC.T @ np.linalg.inv(DB) @ GAB.T @ VA))

# ---- 3. Float B and C, look into A: Schur complement with a real inverse -----
F = slice(n, 3 * n)
S = L[A, A] - L[A, F] @ np.linalg.inv(L[F, F]) @ L[F, A]
off = S - np.diag(np.diag(S))
print("\nSchur complement seen at A: symmetric", np.allclose(S, S.T),
      "| off-diagonals <= 0", (off <= 1e-12).all(),
      "| rows sum to 0", np.allclose(S.sum(1), 0))
print("L_FF diagonal when only B floats:", np.allclose(L[B, B], np.diag(np.diag(L[B, B]))),
      "| when B and C float:", np.allclose(L[F, F], np.diag(np.diag(L[F, F]))))

# ---- 4. Gated (three-terminal) node: C modulates the A-B conductance ---------
# I_Bj = sum_i g_ij * c_{i-j+2} * a_i   (first-order multiplicative gate)
g = rng.uniform(0.1, 1.0, (n, n))
a, c = rng.uniform(-1, 1, n), rng.uniform(0, 1, n)

def gated(g, a, c):
    out = np.zeros(n)
    for (i, j, k) in triple:
        out[j] += g[i, j] * c[k] * a[i]
    return out

T = np.array([[c[i - j + s] if 0 <= i - j + s < n else 0 for j in range(n)] for i in range(n)])
print("\ngated output = (G o Toeplitz(c))^T a :", np.allclose(gated(g, a, c), (g * T).T @ a))
print("uniform g -> cross-correlation of a with c:",
      np.allclose(gated(np.ones((n, n)), a, c), np.correlate(a, c, mode="same")))
print("bilinear in (a, c):",
      np.allclose(gated(g, 2 * a, 3 * c), 6 * gated(g, a, c)))
print("tensor entries used:", len(triple), "of", n**3)
