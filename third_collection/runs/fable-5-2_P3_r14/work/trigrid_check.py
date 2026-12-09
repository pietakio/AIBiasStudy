"""Quick sanity checks for the tri-grid idea (5 wires per family, as in the sketch).

Labelling taken from the drawing: R_ij sits where a_i crosses b_j,
and the green c-lines run through R00-R11-R22-R33-R44 etc., i.e. along i - j = const.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
off = N // 2  # c_k collects the points with i - j = k - off

# ---------- 1. geometry: which (i, j) crossings also have a c-line? ----------
triple = [(i, j, i - j + off) for i in range(N) for j in range(N) if 0 <= i - j + off < N]
double = [(i, j) for i in range(N) for j in range(N) if not 0 <= i - j + off < N]
print(f"a-b crossings: {N*N}, triple points: {len(triple)}, a-b only: {len(double)}")
print("a-b-only crossings (outside the hexagon):", ["R%d%d" % p for p in double])
print("points per c-line:", [sum(1 for t in triple if t[2] == k) for k in range(N)])

# ---------- 2. multiplying 3-terminal device at every triple point ----------
a, b = rng.normal(size=N), rng.normal(size=N)
c = np.zeros(N)
for i, j, k in triple:
    c[k] += a[i] * b[j]  # unit weights
print("\nbilinear tri-grid output :", np.round(c, 6))
print("np.correlate(a,b,'same') :", np.round(np.correlate(a, b, "same"), 6))
print("np.convolve(a,b[::-1],'same'):", np.round(np.convolve(a, b[::-1], "same"), 6))

# same thing seen as a matrix acting on a, with entries set live by b
T = np.zeros((N, N))
for i, j, k in triple:
    T[k, i] = b[j]
print("\nmatrix seen by a (entries are b-values; constant along diagonals = Toeplitz):")
print(np.round(T, 2))
print("b =", np.round(b, 2))

# ---------- 3. plain 2-terminal memristors, pairwise, middle family floating ----------
Gab, Gbc, Gac = (rng.uniform(0.1, 1.0, size=(N, N)) for _ in range(3))
n = 3 * N
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
W = np.zeros((n, n))
W[A, B], W[B, C], W[A, C] = Gab, Gbc, Gac
W = W + W.T
L = np.diag(W.sum(1)) - W  # nodal conductance matrix (graph Laplacian)

Va = rng.normal(size=N)
# c held at 0 V (virtual ground), a driven, b floating -> solve KCL on b
Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)
V = np.concatenate([Va, Vb, np.zeros(N)])
Ic_direct = -(L @ V)[C]  # current flowing into the c-line amplifiers

Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Ic_formula = (Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va
print("\nfloating-b check, max |direct - formula| =", np.abs(Ic_direct - Ic_formula).max())
print("each floating b-wire sits at a weighted average of its neighbours:",
      np.allclose(Vb, (Gab.T @ Va) / np.diag(Db)))
