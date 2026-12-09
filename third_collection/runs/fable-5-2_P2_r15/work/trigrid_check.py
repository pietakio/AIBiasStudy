"""Numerical checks for the three-family ("tri-grid") crossbar.

1. Geometry: which a-b crossings are triple points, and the index rule for c.
2. Linear two-terminal devices: nodal analysis vs. Schur-complement formulas.
3. Star (Y) vs. delta device at a triple point.
4. Multiplicative three-terminal device: c-wire currents as a cross-correlation.
"""
import itertools
import numpy as np

rng = np.random.default_rng(0)
N = 5
h = np.sqrt(3) / 2
e1, e2 = np.array([1.0, 0.0]), np.array([0.5, h])

# ---------- 1. geometry, built from actual line intersections ----------
# lattice point P(m, n) = m e1 + n e2
# b_j : n = j               (horizontal)
# a_i : m + n = i + 2       (slopes down to the right)
# c_k : m = k               (slopes up to the right)
def line(point, direction):
    return np.asarray(point, float), np.asarray(direction, float)

a = [line((i + 2) * e1, e1 - e2) for i in range(N)]
b = [line(j * e2, e1) for j in range(N)]
c = [line(k * e1, e2) for k in range(N)]

def intersect(l1, l2):
    (p, d), (q, e) = l1, l2
    t = np.linalg.solve(np.column_stack([d, -e]), q - p)
    return p + t[0] * d

def on_line(pt, l):
    p, d = l
    r = pt - p
    return abs(r[0] * d[1] - r[1] * d[0]) < 1e-9

triple, ab_only = {}, []
for i, j in itertools.product(range(N), range(N)):
    pt = intersect(a[i], b[j])
    ks = [k for k in range(N) if on_line(pt, c[k])]
    if ks:
        triple[(i, j)] = ks[0]
    else:
        ab_only.append((i, j))

print("1. GEOMETRY")
print(f"   a-b crossings: {N*N}, triple points: {len(triple)}, a-b only: {sorted(ab_only)}")
print("   index rule k = i - j + 2 holds at every triple point:",
      all(k == i - j + 2 for (i, j), k in triple.items()))
for k in range(N):
    print(f"   c{k}: ", [f"R{i}{j}" for (i, j), kk in sorted(triple.items()) if kk == k])

# ---------- 2. linear delta network, ideal wires ----------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for (i, j) in itertools.product(range(N), range(N)):
    Gab[i, j] = rng.uniform(0.1, 1.0)
for (i, j), k in triple.items():
    Gbc[j, k] = rng.uniform(0.1, 1.0)
    Gac[i, k] = rng.uniform(0.1, 1.0)

W = np.block([[np.zeros((N, N)), Gab, Gac],
              [Gab.T, np.zeros((N, N)), Gbc],
              [Gac.T, Gbc.T, np.zeros((N, N))]])
L = np.diag(W.sum(1)) - W            # I_injected = L V
A, B, C = (np.arange(N), np.arange(N, 2 * N), np.arange(2 * N, 3 * N))

print("\n2. LINEAR DELTA NETWORK")
Va = rng.normal(size=N)
# (i) a driven, b and c grounded: two MVMs from one input
V = np.concatenate([Va, np.zeros(2 * N)])
I = L @ V
print("   a driven, b,c grounded: I_b = -Gab^T Va:", np.allclose(I[B], -Gab.T @ Va),
      "| I_c = -Gac^T Va:", np.allclose(I[C], -Gac.T @ Va))

# (ii) a driven, c grounded, b floating
Vb = np.linalg.solve(L[np.ix_(B, B)], -L[np.ix_(B, A)] @ Va)
V = np.concatenate([Va, Vb, np.zeros(N)])
I = L @ V
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
pred = -(Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va
print("   b floating: KCL on b satisfied:", np.allclose(I[B], 0),
      "| I_c = -(Gac^T + Gbc^T Db^-1 Gab^T) Va:", np.allclose(I[C], pred))
Meff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print(f"   rank of direct term Gac^T: {np.linalg.matrix_rank(Gac)}, "
      f"of two-hop term: {np.linalg.matrix_rank(Gbc.T @ np.linalg.inv(Db) @ Gab.T)}, "
      f"of sum: {np.linalg.matrix_rank(Meff)}")

# (iii) only a driven, b and c floating: Kron reduction onto the a wires
F = np.concatenate([B, C])
Leff = L[np.ix_(A, A)] - L[np.ix_(A, F)] @ np.linalg.solve(L[np.ix_(F, F)], L[np.ix_(F, A)])
print("   b,c floating: L_eff symmetric:", np.allclose(Leff, Leff.T),
      "| rows sum to 0:", np.allclose(Leff.sum(1), 0),
      "| off-diagonals all negative (dense a-a coupling):",
      bool((Leff[~np.eye(N, dtype=bool)] < 0).all()))
# the inverse involved is of a non-diagonal block
print("   floating block L_FF is non-diagonal -> genuine matrix inverse; cond(L_FF) =",
      round(np.linalg.cond(L[np.ix_(F, F)]), 2))

# ---------- 3. star vs delta at one triple point ----------
ga, gb, gc = rng.uniform(0.1, 1.0, 3)
Ls = np.array([[ga, 0, 0, -ga], [0, gb, 0, -gb], [0, 0, gc, -gc], [-ga, -gb, -gc, ga + gb + gc]])
Lk = Ls[:3, :3] - np.outer(Ls[:3, 3], Ls[3, :3]) / Ls[3, 3]
s = ga + gb + gc
Ld = np.array([[0, ga * gb, ga * gc], [ga * gb, 0, gb * gc], [ga * gc, gb * gc, 0]]) / s
Ld = np.diag(Ld.sum(1)) - Ld
print("\n3. STAR vs DELTA")
print("   star with floating centre == delta with g_xy = g_x g_y / (g_a+g_b+g_c):", np.allclose(Lk, Ld))

# ---------- 4. multiplicative three-terminal device ----------
# Device at (i,j): drain on a_i, gate on b_j, source on c_k held at virtual ground.
# Square-law triode: I = kappa * [(Vg - Vt) Vd - Vd^2 / 2]
print("\n4. MULTIPLICATIVE (GATED) DEVICE, N a-wires, N b-wires, 2N-1 c-wires")
Nn = 6
x = rng.uniform(0.0, 0.1, Nn)         # drain signals (small)
y = rng.uniform(0.0, 0.5, Nn)         # gate signals
kappa, Vt, Vg0 = 1.0, 0.4, 1.0        # gate bias keeps devices in triode

def c_currents(gate):
    Ic = np.zeros(2 * Nn - 1)
    for i, j in itertools.product(range(Nn), range(Nn)):
        k = i - j + (Nn - 1)
        Ic[k] += kappa * ((gate[j] - Vt) * x[i] - x[i] ** 2 / 2)
    return Ic

diff = c_currents(Vg0 + y) - c_currents(Vg0 + 0 * y)   # signal read minus reference read
print("   differential c currents == full cross-correlation of the two input vectors:",
      np.allclose(diff, kappa * np.correlate(x, y, "full")))
print("   sum over all c wires == (sum x)(sum y):", np.isclose(diff.sum(), kappa * x.sum() * y.sum()))
raw = c_currents(Vg0 + y)
print(f"   single-ended read is offset by gate bias / Vd^2 terms: max |raw - corr| = "
      f"{np.abs(raw - kappa*np.correlate(x, y, 'full')).max():.3f}")
# on the drawn 5/5/5 array only the central lags are available
print(f"   drawn 5/5/5 array: lags {-(N//2)}..{N//2} of the {2*N-1} possible "
      f"({len(triple)} of {N*N} products collected)")
