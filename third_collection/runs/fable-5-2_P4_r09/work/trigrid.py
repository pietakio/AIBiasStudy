"""Tri-grid (three wire families a, b, c on a triangular lattice) -- checks.

Indexing taken from Rachel's drawing: R_ij sits where a_i crosses b_j,
and wire c_k passes through that point when k = i - j + m, m = (N-1)/2.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
m = (N - 1) // 2

# ---------------------------------------------------------------- geometry
triple = [(i, j, i - j + m) for i in range(N) for j in range(N) if 0 <= i - j + m < N]
ab_only = [(i, j) for i in range(N) for j in range(N) if not 0 <= i - j + m < N]
print("== geometry, N =", N)
print("triple points (a,b,c all meet):", len(triple))
print("a-b crossings with no c wire  :", len(ab_only), ab_only)
print("pairwise crossings in total   :", 3 * N * N,
      "=", len(triple), "x3 +", 3 * len(ab_only))

# ------------------------------------------- 1. linear two-terminal devices
# A memristor at every pairwise crossing: Gab[i,j], Gbc[j,k], Gac[i,k].
Gab, Gbc, Gac = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))


def laplacian(Gab, Gbc, Gac):
    Z = np.zeros((N, N))
    A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
    return np.diag(A.sum(1)) - A


L = laplacian(Gab, Gbc, Gac)
ia, ib, ic = (np.arange(N) + s * N for s in range(3))


def solve(Va):
    """Drive a with Va, hold c at virtual ground, let b float. Return (Vb, Ic)."""
    Vb = np.linalg.solve(L[np.ix_(ib, ib)], -L[np.ix_(ib, ia)] @ Va)
    V = np.concatenate([Va, Vb, np.zeros(N)])
    return Vb, -(L @ V)[ic]          # current flowing into the c amplifiers


Va = rng.normal(size=N)
Vb, Ic = solve(Va)
D = np.diag(Gab.sum(0) + Gbc.sum(1))         # total conductance on each b wire
W_eff = Gac.T + Gbc.T @ np.linalg.inv(D) @ Gab.T
print("\n== 1. linear devices, b floating")
print("nodal solve vs  (Gac^T + Gbc^T D^-1 Gab^T) Va :",
      np.allclose(Ic, W_eff @ Va))
V2 = rng.normal(size=N)
print("superposition holds (still linear in V)       :",
      np.allclose(solve(Va + V2)[1], Ic + solve(V2)[1]))
print("b voltages are weighted averages, inside input range:",
      bool(Vb.min() >= min(Va.min(), 0) and Vb.max() <= max(Va.max(), 0)))

# ------------------------------------- 2. three-terminal multiplying nodes
# Each triple point: channel between a_i and c_k, gated by b_j.
a, b = rng.normal(size=N), rng.normal(size=N)
out = np.zeros(N)
for i, j, k in triple:
    out[k] += a[i] * b[j]
print("\n== 2. multiplying node, unit weights")
print("c currents == cross-correlation of a and b (lags -m..m):",
      np.allclose(out, np.correlate(a, b, "full")[N - 1 - m:N + m]))

# Relabel b backwards -> i + j' = const + k -> convolution / polynomial product
out2 = np.zeros(N)
for i, j, k in triple:
    out2[k] += a[i] * b[::-1][j]
print("b reversed -> middle coefficients of polynomial product :",
      np.allclose(out2, np.convolve(a, b)[m:m + N]))

# Roles are interchangeable: put the kernel on c, read b.
kern = rng.normal(size=N)
T = np.array([[kern[i - j + m] if 0 <= i - j + m < N else 0.0
               for i in range(N)] for j in range(N)])
outb = np.zeros(N)
for i, j, k in triple:
    outb[j] += a[i] * kern[k]
print("kernel on c, read b -> banded Toeplitz matrix times a   :",
      np.allclose(outb, T @ a))
print("that Toeplitz matrix (each c wire is one diagonal):")
print(np.round(T, 2))

# ----------------------------- 3. how bilinear is a real transistor node?
# Square-law triode FET, source on c (0 V), drain on a_i, gate on b_j:
#   I = beta * ((Vg - Vt) * Vd - Vd^2 / 2)
beta, Vt, B0 = 1.0, 0.4, 1.2
a_s = 0.05 * a / abs(a).max()          # small drain signals
b_s = 0.20 * b / abs(b).max()          # gate signals around bias B0


def fet_out(gate):
    o = np.zeros(N)
    for i, j, k in triple:
        o[k] += beta * ((gate[j] - Vt) * a_s[i] - a_s[i] ** 2 / 2)
    return o


ideal = np.zeros(N)
for i, j, k in triple:
    ideal[k] += beta * a_s[i] * b_s[j]
single = fet_out(B0 + b_s)
diff = (fet_out(B0 + b_s) - fet_out(B0 - b_s)) / 2
print("\n== 3. triode-FET node (ideal square law)")
print("single-ended error / signal :", np.abs(single - ideal).max() / np.abs(ideal).max())
print("differential (+-b) error    :", np.abs(diff - ideal).max())
