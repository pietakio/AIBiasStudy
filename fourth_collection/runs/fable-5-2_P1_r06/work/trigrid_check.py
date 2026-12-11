"""Sanity checks for the three-layer (a, b, c) triangular crossbar idea."""
import numpy as np
rng = np.random.default_rng(0)
N = 5

# --- 1. Geometry: which (a_i, b_j) crossings also lie on a c line? ---------
# b_j: horizontal line y = j*h.  a_i: slope -60deg.  c_k: slope +60deg.
h = np.sqrt(3) / 2
def ab_point(i, j):            # a_i hits y=0 at x=i ; moving up one row shifts x by -1/2
    return np.array([i - 0.5 * j, j * h])
def c_index(p):                # c_k hits y=0 at x=k-2 ; moving up one row shifts x by +1/2
    return p[0] - 0.5 * p[1] / h + 2
triple = {}
for i in range(N):
    for j in range(N):
        k = c_index(ab_point(i, j))
        if abs(k - round(k)) < 1e-9 and 0 <= round(k) < N:
            triple[(i, j)] = int(round(k))
print("a-b crossings:", N * N, " triple points:", len(triple))
print("k == i - j + 2 everywhere:", all(k == i - j + 2 for (i, j), k in triple.items()))
print("nodes per c line:", [sum(1 for k in triple.values() if k == kk) for kk in range(N)])

# --- 2. Linear two-terminal devices: three conductances per triple point ---
Gab = np.zeros((N, N)); Gac = np.zeros((N, N)); Gbc = np.zeros((N, N))
for (i, j), k in triple.items():
    Gab[i, j], Gac[i, k], Gbc[j, k] = rng.uniform(0.1, 1, 3)
Z = np.zeros((N, N))
W = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(W.sum(1)) - W                      # tripartite graph Laplacian, I = L V
# float the c layer: solve for V_c, compare with Schur-complement prediction
Va = rng.normal(size=N); Vb = np.zeros(N)
Dc = Gac.sum(0) + Gbc.sum(0)
Vc = (Gac.T @ Va + Gbc.T @ Vb) / Dc            # weighted average on each floating line
V = np.concatenate([Va, Vb, Vc])
I = L @ V
print("floating c lines carry no net current:", np.allclose(I[2 * N:], 0))
Geff = Gab.T + Gbc @ np.diag(1 / Dc) @ Gac.T   # maps Va -> current into b lines
print("I_b = -(Gab^T + Gbc Dc^-1 Gac^T) Va :", np.allclose(I[N:2 * N], -Geff @ Va))

# --- 3. Multiplying three-terminal node: I_c[k] = sum w_ij * Va[i] * Vb[j] --
a = rng.normal(size=N); b = rng.normal(size=N)
Ic = np.zeros(N)
for (i, j), k in triple.items():
    Ic[k] += a[i] * b[j]                       # all weights = 1
print("unit weights -> cross-correlation of a and b:",
      np.allclose(Ic, np.correlate(a, b, mode="full")[N - 1 - 2: N - 1 + 3]))
