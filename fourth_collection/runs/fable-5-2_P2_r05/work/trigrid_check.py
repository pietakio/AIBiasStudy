"""Tri-grid crossbar: geometry and network checks for the 5+5+5 line layout in the sketch.

a_i : 120-degree lines (red), b_j : horizontal lines (yellow), c_k : 60-degree lines (green).
"""
import numpy as np

rng = np.random.default_rng(0)
n = 5
s3 = np.sqrt(3.0)

# ---------- 1. Geometry: which c-line passes through the crossing of a_i and b_j? ----------
# Lattice coordinates p = u*e1 + v*e2, e1=(1,0), e2=(1/2, sqrt3/2).
# Anchors taken from the sketch: R00 is the bottom-left hexagon corner, c2 passes through R00.
e1, e2 = np.array([1.0, 0.0]), np.array([0.5, s3 / 2])
def line(point, direction):            # returns (normal, offset) with normal.x = offset
    nrm = np.array([-direction[1], direction[0]])
    return nrm, nrm @ point
A = [line(i * e1, e2 - e1) for i in range(n)]          # a_i through (u=i, v=0), direction 120 deg
B = [line(j * e2, e1) for j in range(n)]               # b_j : v = j
C = [line((k - 2) * e1, e2) for k in range(n)]         # c_k through (u=k-2, v=0), direction 60 deg

triple = {}
for i in range(n):
    for j in range(n):
        p = np.linalg.solve(np.array([A[i][0], B[j][0]]), np.array([A[i][1], B[j][1]]))
        hits = [k for k in range(n) if abs(C[k][0] @ p - C[k][1]) < 1e-9]
        if hits:
            triple[(i, j)] = hits[0]
print("a-b crossings:", n * n, "| triple points (a,b,c coincide):", len(triple))
print("index rule k = i - j + 2 holds at every triple point:",
      all(k == i - j + 2 for (i, j), k in triple.items()))
print("devices on each c-line:", [sum(1 for k in triple.values() if k == kk) for kk in range(n)])
print("a-b crossings with no c-line:", sorted(set((i, j) for i in range(n) for j in range(n)) - set(triple)))

# ---------- 2. Case A: two-terminal (linear) devices, pairwise at each node ----------
Gab = rng.uniform(0.1, 1.0, (n, n))                    # all 25 a-b crossings
Gbc = np.zeros((n, n)); Gac = np.zeros((n, n))
for (i, j), k in triple.items():
    Gbc[j, k] = rng.uniform(0.1, 1.0)
    Gac[i, k] = rng.uniform(0.1, 1.0)

# full nodal analysis on the 15-node network: a driven, c clamped at 0 V, b floating
N = 3 * n
L = np.zeros((N, N))
def stamp(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i in range(n):
    for j in range(n):
        stamp(i, n + j, Gab[i, j])
for j in range(n):
    for k in range(n):
        if Gbc[j, k]: stamp(n + j, 2 * n + k, Gbc[j, k])
for i in range(n):
    for k in range(n):
        if Gac[i, k]: stamp(i, 2 * n + k, Gac[i, k])
Va = rng.uniform(-1, 1, n)
ia, ib, ic = slice(0, n), slice(n, 2 * n), slice(2 * n, 3 * n)
Vb = np.linalg.solve(L[ib, ib], -L[ib, ia] @ Va)       # KCL on floating b-lines (Vc = 0)
V = np.concatenate([Va, Vb, np.zeros(n)])
Ic_nodal = -(L @ V)[ic]                                # current delivered into the c virtual grounds
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Ic_formula = (Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va
print("\nCase A, b floating: I_c = (Gac^T + Gbc^T Db^-1 Gab^T) Va  ->  max err",
      np.abs(Ic_nodal - Ic_formula).max())
# all lines clamped: two simultaneous MVMs off one input vector
print("Case A, b and c clamped: I_b = Gab^T Va, I_c = Gac^T Va (Gbc carries no current)")
print("  Gac support (rows a_i, cols c_k):\n", (Gac > 0).astype(int))

# ---------- 3. Case B: three-terminal multiplying device at each triple point ----------
# I(a_i -> c_k) = w_ij * Va_i * Vb_j  (ideal gated conductance, b = gate line)
a = rng.uniform(-1, 1, n); b = rng.uniform(-1, 1, n); W = rng.uniform(0.1, 1.0, (n, n))
def trigrid(a, b, W, index):
    out = np.zeros(n)
    for (i, j), k in index.items():
        out[k] += W[i, j] * a[i] * b[j]
    return out
ones = np.ones((n, n))
Ic = trigrid(a, b, ones, triple)
ref = np.correlate(a, b, "full")[(n - 1) - 2:(n - 1) + 3]          # lags -2..+2
print("\nCase B, uniform weights: I_c == cross-correlation(a,b), lags -2..2 ->", np.allclose(Ic, ref))
Ic_rev = trigrid(a, b[::-1], ones, triple)
ref = np.convolve(a, b, "full")[2:7]
print("Case B, b applied in reversed order: I_c == central 5 of convolve(a,b) ->", np.allclose(Ic_rev, ref))
Icw = trigrid(a, b, W, triple)
M = np.diag(a) @ W @ np.diag(b)
print("Case B, programmed weights: I_c[k] == sum of diagonal (i-j = k-2) of diag(a) W diag(b) ->",
      np.allclose(Icw, [np.trace(M, offset=-(k - 2)) for k in range(n)]))
print("  centre line c2 reads the bilinear form  sum_i w_ii a_i b_i :", np.isclose(Icw[2], (np.diag(W) * a * b).sum()))

# cyclic closure: route c_k through the 6 leftover crossings (k = i - j + 2 mod 5)
cyc = {(i, j): (i - j + 2) % n for i in range(n) for j in range(n)}
Icc = trigrid(a, b, ones, cyc)
ref = np.real(np.fft.ifft(np.fft.fft(a) * np.conj(np.fft.fft(b))))   # circular correlation, lag l
print("Case B, cyclic wiring: I_c == circular correlation over Z_5 ->", np.allclose(Icc, np.roll(ref, 2)))
print("  devices per c-line (cyclic):", [sum(1 for k in cyc.values() if k == kk) for kk in range(n)])
