"""Numerical checks for the three-family (a, b, c) triangular crossbar.

1. Geometry: which (i, j, k) line triples meet, and the index constraint.
2. Linear two-terminal devices, all lines driven: block matrix-vector product.
3. Linear devices, b family floating: Schur complement (normalised matrix product).
4. Bilinear three-terminal devices: correlation / convolution on the third family.
"""
import itertools
import numpy as np

rng = np.random.default_rng(0)
N = 5
s3 = np.sqrt(3.0)

# ---------- 1. geometry (indexing read off the sketch) ----------
# b_j : y = j*s3/2            (horizontal, b0 at bottom)
# a_i : x + y/s3 = i          (falling to the right, a0 leftmost)
# c_k : x - y/s3 = k - 2      (rising to the right, c0 leftmost)
triples = []
for i, j in itertools.product(range(N), repeat=2):
    y = j * s3 / 2
    x = i - y / s3
    k = x - y / s3 + 2
    if abs(k - round(k)) < 1e-9 and 0 <= round(k) < N:
        triples.append((i, j, int(round(k))))
print("1. triple points with 5 lines per family:", len(triples))
print("   all satisfy k = i - j + 2:", all(k == i - j + 2 for i, j, k in triples))
missing = sorted(set(itertools.product(range(N), repeat=2)) - {(i, j) for i, j, _ in triples})
print("   (a,b) pairs with no c line available:", missing)
print("   c lines needed for all 25 (a,b) pairs:", len({i - j for i in range(N) for j in range(N)}))

# ---------- 2 & 3. linear tripartite network ----------
Gab, Gbc, Gac = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))  # full tripartite
Va = rng.normal(size=N)

# full nodal analysis: a driven, c grounded (virtual ground), b floating
n = 3 * N
L = np.zeros((n, n))
def stamp(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i, j in itertools.product(range(N), repeat=2):
    stamp(i, N + j, Gab[i, j])
    stamp(N + i, 2 * N + j, Gbc[i, j])
    stamp(i, 2 * N + j, Gac[i, j])
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)          # KCL on floating b lines, Vc = 0
Ic_nodal = -(L[C, A] @ Va + L[C, B] @ Vb)             # current into the c virtual grounds

Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Geff = Gac + Gab @ np.linalg.inv(Db) @ Gbc
print("3. floating-b nodal solve == (Gac + Gab Db^-1 Gbc)^T Va:",
      np.allclose(Ic_nodal, Geff.T @ Va))
print("   floating b voltages == conductance-weighted mean of inputs:",
      np.allclose(Vb, (Gab.T @ Va) / np.diag(Db)))

# all three families driven: plain block MVM
Vc = rng.normal(size=N)
Ib = Gab.T @ Va + Gbc @ Vc                             # b at virtual ground
print("2. all driven: I_b = [Gab^T  Gbc] [Va; Vc]  -> an N x 2N ordinary crossbar:",
      np.allclose(Ib, np.hstack([Gab.T, Gbc]) @ np.concatenate([Va, Vc])))

# ---------- 4. bilinear three-terminal element at each triple point ----------
# full rhombus of N^2 (a,b) crossings, 2N-1 lines in the c family
x, y = rng.normal(size=N), rng.normal(size=N)
Ic = np.zeros(2 * N - 1)
for i, j in itertools.product(range(N), repeat=2):
    Ic[i - j + N - 1] += x[i] * y[j]                   # unit-weight multiplier, k = i - j + const
print("4. difference indexing gives cross-correlation:",
      np.allclose(Ic, np.correlate(x, y, mode="full")))
Ic2 = np.zeros(2 * N - 1)
for i, j in itertools.product(range(N), repeat=2):
    Ic2[i + j] += x[i] * y[j]                          # one family renumbered in reverse
print("   sum indexing gives convolution (polynomial product):",
      np.allclose(Ic2, np.convolve(x, y)))

# gated two-terminal version: c line k sets every a-b conductance on its diagonal
h = rng.uniform(0.1, 1.0, 2 * N - 1)
W = np.array([[h[i - j + N - 1] for j in range(N)] for i in range(N)])
print("   2N-1 gate lines program a full Toeplitz matrix, rank:", np.linalg.matrix_rank(W),
      "| I_b = W^T Va is 'valid' correlation of h with Va:",
      np.allclose(W.T @ Va, np.correlate(h, Va, mode="valid")[::-1]))  # output index runs N-1-j
