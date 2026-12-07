"""Sanity checks for the tri-grid (three wire families at 60 degrees) idea.

1. Geometry: which (a_i, b_j, c_k) triples actually meet at a point?
2. Two-terminal devices between each pair of layers, middle layer floating:
   does the port response equal  G_ca + G_cb D^-1 G_ba ?
3. Three-terminal (gated) device at each triple point: does the c-layer
   read out the cross-correlation of the a and b voltage vectors?
"""
import itertools
import numpy as np

rng = np.random.default_rng(0)
N = 5

# ---------- 1. geometry ----------
# Lattice basis: b-lines horizontal, a-lines and c-lines at +-60 degrees.
e1 = np.array([1.0, 0.0])
e2 = np.array([0.5, np.sqrt(3) / 2])
# point p = u*e1 + v*e2 ; a_i: u = i ; b_j: v = j ; c_k: u - v = k - 2  (as labelled in the sketch)
triples, ab_only = [], []
for i, j in itertools.product(range(N), range(N)):
    k = i - j + 2
    (triples if 0 <= k < N else ab_only).append((i, j, k))
print(f"a-b crossings: {N*N}, triple points: {len(triples)}, a-b only: {len(ab_only)}")
print("a-b-only crossings (i,j):", [(i, j) for i, j, _ in ab_only])

# ---------- 2. two-terminal devices, B floating ----------
Gab = rng.uniform(0.1, 1, (N, N))   # [i, j]
Gbc = rng.uniform(0.1, 1, (N, N))   # [j, k]
Gac = rng.uniform(0.1, 1, (N, N))   # [i, k]
Va = rng.normal(size=N)

# Full nodal analysis: nodes = a(0..N-1), b(N..2N-1), c(2N..3N-1)
L = np.zeros((3 * N, 3 * N))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i, j in itertools.product(range(N), range(N)):
    add(i, N + j, Gab[i, j])
    add(N + i, 2 * N + j, Gbc[i, j])
    add(i, 2 * N + j, Gac[i, j])
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
Vc = np.zeros(N)                                   # c lines at virtual ground
Vb = np.linalg.solve(L[b, b], -(L[b, a] @ Va + L[b, c] @ Vc))   # KCL on floating b lines
Ic_nodal = -(L[c, a] @ Va + L[c, b] @ Vb + L[c, c] @ Vc)        # current into the c-line amplifiers

D = np.diag(Gab.sum(0) + Gbc.sum(1))               # total conductance hanging on each b line
M_eff = Gac.T + Gbc.T @ np.linalg.inv(D) @ Gab.T
print("\nB floating: max |I_c(nodal) - (G_ca + G_cb D^-1 G_ba) V_a| =",
      np.abs(Ic_nodal - M_eff @ Va).max())

# B grounded instead: two independent MVMs, G_bc is invisible
print("B grounded: I_b = G_ba V_a, I_c = G_ca V_a (G_bc carries no current)")

# ---------- 3. gated three-terminal device at each triple point ----------
# channel between a_i and c_k, gate on b_j, conductance = w_ij * Vb_j (ideal triode-like)
Va = rng.normal(size=N)
Vb = rng.normal(size=N)
Ic = np.zeros(N)
for i, j, k in triples:
    Ic[k] += 1.0 * Vb[j] * Va[i]                   # uniform weights w_ij = 1
full = np.correlate(Va, Vb, mode="full")           # lags -(N-1)..(N-1)
lags = np.arange(-(N - 1), N)
ref = np.array([full[lags == (k - 2)][0] for k in range(N)])
print("\nGated devices, uniform weights:")
print("  I_c          =", np.round(Ic, 6))
print("  xcorr(a,b)   =", np.round(ref, 6), " (lags -2..2)")
print("  max diff     =", np.abs(Ic - ref).max())
