"""Sanity checks for the tri-grid (three wire families at 60 degrees) idea.

Indexing follows the drawing: node R_ij sits on wires a_i and b_j, and the
c wire through it is c_k with k = i - j + (N-1)/2.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
off = (N - 1) // 2
triples = [(i, j, i - j + off) for i in range(N) for j in range(N) if 0 <= i - j + off < N]
print("triple crossings:", len(triples), "of", N * N, "a-b crossings")
print("per-wire triple counts (a):", [sum(t[0] == i for t in triples) for i in range(N)])

# ---------- Model 1: three ordinary 2-terminal memristors per node (a-b, b-c, c-a)
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gca = np.zeros((N, N))
for i, j, k in triples:
    Gab[i, j], Gbc[j, k], Gca[k, i] = rng.uniform(0.1, 1.0, 3)
print("\nsparsity of G_ab (banded, |i-j|<=2):\n", (Gab > 0).astype(int))

# Laplacian over the 15 wires, order [a, b, c]
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gca.T], [Gab.T, Z, Gbc], [Gca, Gbc.T, Z]])
L = np.diag(A.sum(1)) - A
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)

# drive a, hold c at virtual ground, let b float -> solve Kirchhoff directly
Va = rng.normal(size=N)
Vb = np.linalg.solve(L[b, b], -L[b, a] @ Va)
Ic_direct = -(L[c, a] @ Va + L[c, b] @ Vb)          # current collected on c
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
M_eff = Gca + Gbc.T @ np.linalg.inv(Db) @ Gab.T     # skip path + normalised 2-layer path
print("\nfloating-b check, max |I_c - M_eff V_a|:", np.abs(Ic_direct - M_eff @ Va).max())
print("rows of D_b^-1 G_ba sum to (<1, i.e. weighted average):", (np.linalg.inv(Db) @ Gab.T).sum(1).round(3))
# linearity: superposition holds no matter what the geometry is
Va2 = rng.normal(size=N)
print("superposition error:", np.abs(M_eff @ (Va + Va2) - M_eff @ Va - M_eff @ Va2).max())

# ---------- Model 2: one 3-terminal multiplicative device per node
# current into c_k = sum over nodes on c_k of W_ij * x_i * y_j
W = np.ones((N, N))
x, y = rng.normal(size=N), rng.normal(size=N)
out = np.zeros(N)
for i, j, k in triples:
    out[k] += W[i, j] * x[i] * y[j]
ref = np.correlate(x, y, mode="full")[N - 1 - off: N + off]   # lags -2..2
print("\n3-terminal nodes, W=1: max |tri-grid output - cross-correlation(x,y)|:", np.abs(out - ref).max())
# bilinear, not linear:
out2 = np.zeros(N)
for i, j, k in triples:
    out2[k] += (2 * x[i]) * (2 * y[j])
print("scaling both inputs by 2 scales output by:", (out2 / out).round(6))
