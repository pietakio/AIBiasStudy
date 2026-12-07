"""Tri-grid (three wire families a, b, c on a triangular lattice) - sanity checks.
Lines a_i, b_j, c_k meet at a common point iff i + j + k = S."""
import numpy as np
rng = np.random.default_rng(0)
N = 5; S = 6   # 5 wires per family, hexagonal patch as in the drawing

# --- 1. incidence geometry -------------------------------------------------
triple = [(i, j, S - i - j) for i in range(N) for j in range(N) if 0 <= S - i - j < N]
print(f"triple points: {len(triple)}  | pair crossings per family pair: {N*N}"
      f"  | a-b crossings with no c wire: {N*N - len(triple)}")

# --- 2. pairwise (delta) devices: tripartite resistor network ---------------
Gab, Gbc, Gac = (rng.uniform(0.1, 1, (N, N)) for _ in range(3))
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(A.sum(1)) - A                       # Laplacian; I = L V
a, b, c = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)
Va = rng.normal(size=N)

# mode: drive a, FLOAT b, read c at virtual ground
Vb = np.linalg.solve(L[b, b], -L[b, a] @ Va)    # KCL on floating wires
Ic_nodal = -(L[c, a] @ Va + L[c, b] @ Vb)       # current collected at c
Db = np.diag(L[b, b])
W_eff = Gac.T + Gbc.T @ np.diag(1/Db) @ Gab.T   # skip path + two-layer path
print("float-b mode: I_c == (Gca + Gcb Db^-1 Gba) Va ?", np.allclose(Ic_nodal, W_eff @ Va))

# mode: drive a, FLOAT b and c -> physics solves a coupled linear system
f = np.r_[b.start:c.stop]
Vf = np.linalg.solve(L[np.ix_(f, f)], -L[f, a] @ Va)
M = L[np.ix_(f, f)]
print("float-b,c mode: coupled system, off-diagonal block nonzero:",
      not np.allclose(M[:N, N:], 0), "| cond =", round(np.linalg.cond(M), 2))
# same answer as the fixed point of a 2-layer recurrent map with input injection
vb, vc = np.zeros(N), np.zeros(N)
for _ in range(200):
    vb = (Gab.T @ Va + Gbc @ vc) / np.diag(L)[b]
    vc = (Gac.T @ Va + Gbc.T @ vb) / np.diag(L)[c]
print("   equals fixed point of b<->c recurrence:", np.allclose(np.r_[vb, vc], Vf))

# --- 3. one 3-terminal multiplicative device per triple point ---------------
# I_c[k] = sum_{i+j+k=S} g_ij * Va[i] * Vb[j]   (e.g. gated conductance)
x, y = rng.normal(size=N), rng.normal(size=N)
Ic = np.zeros(N)
for i, j, k in triple:
    Ic[k] += x[i] * y[j]                         # uniform g_ij = 1
full = np.convolve(x, y)                         # length 2N-1, index i+j
print("3-terminal mode: I_c[k] == (x*y)[S-k] ?", np.allclose(Ic, full[S - np.arange(N)]))
print("   -> the hexagon returns the", N, "central terms of the", 2*N-1, "term convolution")
