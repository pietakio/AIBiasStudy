"""Tri-grid crossbar sanity checks (Richard's 5+5+5 hexagonal layout).

Indexing from the sketch: junction R_ij sits on wire a_i and wire b_j,
and the c-wire through it is k = i - j + 2 (c runs along the diagonals).
Only |i-j| <= 2 lies inside the hexagon -> 19 triple points.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5
pts = [(i, j, i - j + 2) for i in range(N) for j in range(N) if abs(i - j) <= 2]
print("triple points:", len(pts), "| a-b pairs if it were a plain crossbar:", N * N)

# ---------- Model 1: three pairwise two-terminal memristors per triple point ----------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in pts:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1, 3)
print("two-terminal devices:", 3 * len(pts))

# Full nodal (Kirchhoff) solve: nodes = 5 a-wires, 5 b-wires, 5 c-wires
L = np.zeros((3 * N, 3 * N))
def stamp(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i, j, k in pts:
    stamp(i, N + j, Gab[i, j]); stamp(N + j, 2 * N + k, Gbc[j, k]); stamp(i, 2 * N + k, Gac[i, k])
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
x = rng.uniform(-1, 1, N)

# (1a) drive a, hold b and c at virtual ground -> two MVMs at once
V = np.zeros(3 * N); V[A] = x
I = L @ V
print("1a  I_b = Gab^T x :", np.allclose(-I[B], Gab.T @ x), "| I_c = Gac^T x :", np.allclose(-I[C], Gac.T @ x))

# (1b) drive a, ground c, let b FLOAT (zero net current on each b wire)
Vb = np.linalg.solve(L[B, B], -L[B, A] @ x)
V = np.zeros(3 * N); V[A] = x; V[B] = Vb
Ic = -(L @ V)[C]
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
pred = (Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ x
print("1b  floating b gives I_c = (Gac + Gbc^T Db^-1 Gab^T) x :", np.allclose(Ic, pred))

# ---------- Model 2: one three-terminal multiplicative device per triple point ----------
# channel between a_i and b_j, conductance = g_ij * (gate voltage on c_k)
g = np.zeros((N, N))
for i, j, k in pts:
    g[i, j] = rng.uniform(0.1, 1)
y = rng.uniform(-1, 1, N)
def read_b(g, x, y):
    out = np.zeros(N)
    for i, j, k in pts:
        out[j] += g[i, j] * y[k] * x[i]
    return out

# (2a) all weights equal -> the wiring alone does a cross-correlation of two live signals
ones = (g > 0).astype(float)
print("2a  g=1: I_b == np.correlate(x, y, 'same') :", np.allclose(read_b(ones, x, y), np.correlate(x, y, "same")))

# (2b) general weights -> effective matrix is g (.) Toeplitz(y): the c vector rewrites the matrix
T = np.array([[y[i - j + 2] if abs(i - j) <= 2 else 0 for j in range(N)] for i in range(N)])
print("2b  I_b == (g * Toeplitz(y))^T x :", np.allclose(read_b(g, x, y), (g * T).T @ x))

# (2c) it is bilinear, i.e. NOT a fixed matrix acting on x
y2 = rng.uniform(-1, 1, N)
print("2c  bilinear in (x,y):", np.allclose(read_b(g, x, y + y2), read_b(g, x, y) + read_b(g, x, y2)),
      "| tensor entries used:", len(pts), "of", N**3)
