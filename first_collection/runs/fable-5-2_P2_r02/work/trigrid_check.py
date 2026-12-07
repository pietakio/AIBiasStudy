"""Numerical checks for the tri-grid (three wire families a, b, c) resistive network.

Geometry inferred from the sketch: 5 wires per family, triple crossings at
lattice points (i, j) with |i - j| <= 2, and the c-wire index fixed by
k = i - j + 2.  That gives the 19-site hexagon.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
sites = [(i, j, i - j + 2) for i in range(N) for j in range(N) if abs(i - j) <= 2]
print("triple-crossing sites in hexagon:", len(sites))

# --- Reading 1: three independent two-terminal devices (delta) at every triple point
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gca = np.zeros((N, N))
for i, j, k in sites:
    Gab[i, j] = rng.uniform(0.1, 1.0)   # a_i -- b_j
    Gbc[j, k] = rng.uniform(0.1, 1.0)   # b_j -- c_k
    Gca[k, i] = rng.uniform(0.1, 1.0)   # c_k -- a_i
print("devices:", 3 * len(sites), " of ", 3 * N * N, "possible pairwise couplings")

# Full 15x15 Laplacian, wire order [a | b | c]; I = L V (current injected into each wire)
A = np.block([[np.zeros((N, N)), Gab, Gca.T],
              [Gab.T, np.zeros((N, N)), Gbc],
              [Gca, Gbc.T, np.zeros((N, N))]])
L = np.diag(A.sum(1)) - A
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)

# Mode A: all clamped. Drive a, ground b and c -> two MVMs at once
Va = rng.normal(size=N)
V = np.zeros(3 * N); V[a] = Va
I = L @ V
print("\nMode A  (b, c at virtual ground)")
print("  I_b = -Gab^T Va :", np.allclose(I[b], -Gab.T @ Va))
print("  I_c = -Gca   Va :", np.allclose(I[c], -Gca @ Va))

# Mode B: drive a, float b (zero net current), read c at virtual ground
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Vb = np.linalg.solve(L[b, b], -L[b, a] @ Va)          # KCL on floating b wires
V = np.zeros(3 * N); V[a] = Va; V[b] = Vb
I = L @ V
Weff = Gca + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("\nMode B  (b floating)")
print("  I_b = 0                               :", np.allclose(I[b], 0))
print("  I_c = -(Gca + Gcb Db^-1 Gba) Va       :", np.allclose(I[c], -Weff @ Va))
print("  V_b is a convex-type average, rows of Db^-1 Gba sum to <= 1:",
      np.all((np.linalg.inv(Db) @ Gab.T).sum(1) <= 1 + 1e-12))

# Mode C: a grounded, inject currents into floating b and c -> one-shot linear solve
M = L[N:, N:]                                           # grounded Laplacian (10x10)
Jbc = rng.normal(size=2 * N)
Vbc = np.linalg.solve(M, Jbc)
print("\nMode C  (a grounded, b and c floating, currents injected)")
print("  M symmetric positive definite, min eig = %.4f" % np.linalg.eigvalsh(M).min())
print("  cond(M) = %.2f" % np.linalg.cond(M))
print("  off-diagonals <= 0 and strictly diagonally dominant (M-matrix):",
      np.all(M - np.diag(np.diag(M)) <= 0),
      np.all(np.diag(M) > np.abs(M - np.diag(np.diag(M))).sum(1)))

# --- Reading 2: one three-terminal *multiplying* element per site (gated device)
# I_c[k] = sum over sites on wire c_k of w_ij * f(Va_i) * Vb_j ; take f = identity, w = 1
x = rng.normal(size=N); y = rng.normal(size=N)
Ic = np.zeros(N)
for i, j, k in sites:
    Ic[k] += x[i] * y[j]
full = np.correlate(x, y, mode="full")                  # lags -(N-1)..(N-1)
central = full[(N - 1) - 2:(N - 1) + 3]                 # lags -2..2
print("\nReading 2  (bilinear three-terminal element, uniform weights)")
print("  c-wire currents equal the cross-correlation of x and y at lags -2..2:",
      np.allclose(Ic, central))

# --- Edge counts per wire: tripartite vs best bipartite split of the same 3N wires
for n in (5, 64, 256):
    print(f"\n  N={n}: K_(N,N,N) couplings = {3*n*n},  best bipartite split of 3N wires = {int((1.5*n)**2)}")
