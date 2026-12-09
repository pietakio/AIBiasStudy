"""Sanity checks for the tri-grid (three wire families, triangular lattice) idea.
Wires: a_i, b_j, c_k, i,j,k in 0..n-1. Labelling follows the sketch: node R_ij sits on c_k with k = i - j + (n-1)/2.
"""
import numpy as np
rng = np.random.default_rng(0)
n = 5
off = (n - 1) // 2
nodes = [(i, j, i - j + off) for i in range(n) for j in range(n) if 0 <= i - j + off < n]
orphans = [(i, j) for i in range(n) for j in range(n) if not 0 <= i - j + off < n]
print("triple points:", len(nodes), "| a-b crossings with no c wire:", orphans)

# ---- Case 1: passive two-terminal memristors, one per wire pair at each triple point
Gab = np.zeros((n, n)); Gbc = np.zeros((n, n)); Gca = np.zeros((n, n))
for i, j, k in nodes:
    Gab[i, j], Gbc[j, k], Gca[k, i] = rng.uniform(0.1, 1, 3)
N = 3 * n
A, B, C = slice(0, n), slice(n, 2 * n), slice(2 * n, 3 * n)
W = np.zeros((N, N))
W[A, B] = Gab; W[B, C] = Gbc; W[C, A] = Gca
W = W + W.T
L = np.diag(W.sum(1)) - W                      # network Laplacian: I = L V

Va = rng.normal(size=n)
# drive A, hold C at virtual ground, let B float (zero net current)
Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)
Ic = L[C, A] @ Va + L[C, B] @ Vb               # current delivered by the C terminals
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
M_eff = Gca + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("floating-B formula  I_C = -(G_CA + G_CB D_B^-1 G_BA) V_A :", np.allclose(Ic, -M_eff @ Va))
print("B voltages are convex averages of A voltages:", np.allclose(Vb, (Gab.T @ Va) / np.diag(Db)))

# all three layers driven: just a (banded) linear map of the concatenated voltages
print("bandwidth of G_AB pattern (|i-j| max):", max(abs(i - j) for i, j, _ in nodes))

# ---- Case 2: three-terminal multiplying element, a-b conductance = w_ij * V_c[k]
a = rng.normal(size=n); c = rng.normal(size=n)
Ib = np.zeros(n)
for i, j, k in nodes:
    Ib[j] += 1.0 * c[k] * a[i]                 # w_ij = 1, b wires at virtual ground
print("gated tri-grid == 'same'-mode cross-correlation:", np.allclose(Ib, np.correlate(a, c, "same")))

# full coverage needs 2n-1 c wires -> full correlation of two length-n vectors
c9 = rng.normal(size=2 * n - 1)
T = np.array([[c9[i - j + n - 1] for i in range(n)] for j in range(n)])
print("with 2n-1 c wires the c voltages set a full Toeplitz matrix:",
      all(np.allclose(np.diag(T, d), np.diag(T, d)[0]) for d in range(-n + 1, n)))
