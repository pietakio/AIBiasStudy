"""Tri-grid memristor crossbar: nodal-analysis checks on Rachel's 5-5-5 layout.

Labeling follows the drawing: site R_ij sits where wire a_i crosses wire b_j.
A c-wire also passes through when k = i - j + 2 is in 0..4 (19 of the 25 sites).
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5
sites = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print(f"triple points: {len(sites)}  (a-b only crossings: {N*N - len(sites)})")

# ---------- Model 1: three two-terminal memristors per triple point (a-b, b-c, c-a)
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gca = np.zeros((N, N))
for i, j, k in sites:
    Gab[i, j], Gbc[j, k], Gca[k, i] = rng.uniform(0.1, 1.0, 3)

# Full 15-node weighted Laplacian, node order [a | b | c]
L = np.zeros((3 * N, 3 * N))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i, j, k in sites:
    add(i, N + j, Gab[i, j]); add(N + j, 2 * N + k, Gbc[j, k]); add(2 * N + k, i, Gca[k, i])
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
x = rng.normal(size=N)

# (1a) drive a, hold b and c at virtual ground -> two matrix-vector products at once
V = np.zeros(3 * N); V[A] = x
I = L @ V                      # current each source must inject; outputs sink -I
print("1a  I_b == Gab^T x :", np.allclose(-I[B], Gab.T @ x),
      "| I_c == Gca x :", np.allclose(-I[C], Gca @ x))

# (1b) drive a, ground c, let b FLOAT (hidden layer)
Vb = np.linalg.solve(L[B, B], -L[B, A] @ x)
V = np.zeros(3 * N); V[A] = x; V[B] = Vb
Ic = -(L @ V)[C]
D = np.diag(Gab.sum(0) + Gbc.sum(1))            # total conductance on each b wire
M_eff = Gca + Gbc.T @ np.linalg.inv(D) @ Gab.T  # skip path + normalized two-hop path
print("1b  I_c == (Gca + Gcb D^-1 Gba) x :", np.allclose(Ic, M_eff @ x))

# (1c) two inputs (a and c), read b at virtual ground -> I_b = W x + U h
h = rng.normal(size=N)
V = np.zeros(3 * N); V[A] = x; V[C] = h
print("1c  I_b == Gab^T x + Gbc h :", np.allclose(-(L @ V)[B], Gab.T @ x + Gbc @ h))

# ---------- Model 2: one multiplying (gated / three-terminal) device per triple point
# ideal bilinear element: current = w_ij * (signal on one wire) * (signal on another)
y = rng.normal(size=N); g = rng.normal(size=N)

# (2a) inject w*x_i*y_j into wire c_k: c-wires collect diagonals -> cross-correlation
Ic = np.zeros(N)
for i, j, k in sites:
    Ic[k] += x[i] * y[j]
full = np.correlate(x, y, "full")               # lags -4..4
print("2a  I_c == central 5 lags of xcorr(x, y):", np.allclose(Ic, full[2:7]))

# (2b) c-wires gate the a-b devices: effective matrix is Toeplitz -> FIR filter
Ib = np.zeros(N)
for i, j, k in sites:
    Ib[j] += g[k] * x[i]
print("2b  I_b == x filtered by 5-tap kernel g :", np.allclose(Ib, np.correlate(x, g, "same")))

# ---------- Cube-slice identity: the hexagon is a diagonal slice of a 5x5x5 tensor
cube = [(p, q, r) for p in range(N) for q in range(N) for r in range(N) if p + q + r == 6]
print("lattice points of 5x5x5 cube on plane p+q+r=6:", len(cube))
