"""Sanity checks for the tri-grid (three wire families on a triangular lattice).
Labelling follows the sketch: device R_ij sits on wire a_i and wire b_j,
and the c-wire through it is k = i - j + 2 (hexagon = the R_ij for which 0 <= k <= 4)."""
import numpy as np
rng = np.random.default_rng(0)
N = 5
cells = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple points in hexagon:", len(cells), "of", N * N, "a-b pairs")

# --- Case B: one three-terminal (gated) device per vertex, I = W_ij * c_k * (Va_i - Vb_j), b at virtual ground
W = np.zeros((N, N)); 
for i, j, k in cells: W[i, j] = rng.uniform(0.1, 1)
a, c = rng.normal(size=N), rng.normal(size=N)
Ib = np.zeros(N)
for i, j, k in cells: Ib[j] += W[i, j] * c[k] * a[i]
T = np.array([[c[i - j + 2] if 0 <= i - j + 2 < N else 0 for j in range(N)] for i in range(N)])  # Toeplitz(c)
print("I_b == (W o Toeplitz(c))^T a :", np.allclose(Ib, (W * T).T @ a))
# uniform weights -> sliding correlation of a against c
Ib1 = np.array([sum(a[i] * c[k] for i, jj, k in cells if jj == j) for j in range(N)])
print("uniform W: I_b == correlate(a, c):", np.allclose(Ib1, np.correlate(a, c, mode="same")[::-1]) or
      np.allclose(Ib1, np.correlate(a, c, mode="same")))
# read on a instead, drive b and c -> convolution (polynomial product, middle coefficients)
b = rng.normal(size=N)
Ia1 = np.array([sum(b[j] * c[k] for ii, j, k in cells if ii == i) for i in range(N)])
print("uniform W: I_a == middle of convolve(b, c):", np.allclose(Ia1, np.convolve(b, c)[2:2 + N]))

# --- Case A: three two-terminal memristors per vertex (a-b, b-c, a-c). a driven, c grounded, b floating
Gab, Gbc, Gac = np.zeros((N, N)), np.zeros((N, N)), np.zeros((N, N))
for i, j, k in cells:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1, 3)
Va = rng.normal(size=N)
# brute-force nodal analysis: full Laplacian over 3N nodes
L = np.zeros((3 * N, 3 * N))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i, j, k in cells:
    add(i, N + j, Gab[i, j]); add(N + j, 2 * N + k, Gbc[j, k]); add(i, 2 * N + k, Gac[i, k])
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)          # KCL on floating b nodes, Vc = 0
Ic_brute = -(L[C, A] @ Va + L[C, B] @ Vb)             # current flowing into the grounded c wires
D = np.diag(Gab.sum(0) + Gbc.sum(1))
Geff = Gac.T + Gbc.T @ np.linalg.inv(D) @ Gab.T
print("floating-b: I_c == (Gac^T + Gbc^T D^-1 Gab^T) Va :", np.allclose(Ic_brute, Geff @ Va))
