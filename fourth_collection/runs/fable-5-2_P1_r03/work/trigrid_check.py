"""Sanity checks for the tri-grid (three wire families at 60 degrees) idea.
Labels follow the sketch: a_i (red), b_j (yellow, horizontal), c_k (green), i,j,k in 0..4.
"""
import numpy as np
from itertools import product

rng = np.random.default_rng(0)
N = 5

# ---------- 1. Geometry: which wires actually meet? ----------
# Lattice basis: stepping +1 in i moves along a b-wire, +1 in j moves along an a-wire.
e_i = np.array([1.0, 0.0])
e_j = np.array([-0.5, np.sqrt(3) / 2])        # a-wires run upper-left -> lower-right
pt = lambda i, j: i * e_i + j * e_j
# c-wires run lower-left -> upper-right, direction e_i + e_j rotated... find it from the sketch:
# c0 passes through R02, R13, R24  -> direction pt(1,1)-pt(0,0)
d_c = pt(1, 1) - pt(0, 0)
n_c = np.array([-d_c[1], d_c[0]])             # normal to c-wires
offs = {k: n_c @ pt(k, 2) for k in range(N)}   # c_k passes through R_{k,2}... check below
triples, orphans = [], []
for i, j in product(range(N), repeat=2):
    hit = [k for k in range(N) if abs(n_c @ pt(i, j) - offs[k]) < 1e-9]
    (triples if hit else orphans).append((i, j, hit[0] if hit else None))
print("a-b crossings:", N * N, "| with a c-wire through them:", len(triples), "| without:", len(orphans))
print("index rule k = i - j + 2 holds at every triple point:", all(k == i - j + 2 for i, j, k in triples))
print("orphan a-b crossings (no c-wire):", [f"R{i}{j}" for i, j, _ in orphans])
print("nodes per b-wire:", [sum(1 for i, j, k in triples if j == jj) for jj in range(N)])

mask = np.zeros((N, N), bool)
for i, j, k in triples:
    mask[i, j] = True
kof = lambda i, j: i - j + 2

# ---------- 2. Two-terminal devices on every wire pair at each triple point ----------
Gab = np.zeros((N, N)); Gac = np.zeros((N, N)); Gbc = np.zeros((N, N))
for i, j, k in triples:
    Gab[i, j], Gac[i, k], Gbc[j, k] = rng.uniform(0.1, 1.0, 3)
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(A.sum(1)) - A                     # 15x15 nodal conductance matrix
ia, ib, ic = np.arange(0, 5), np.arange(5, 10), np.arange(10, 15)

Va = rng.normal(size=N)
# (a) b and c both at virtual ground: two independent MVMs from one input
V = np.zeros(15); V[ia] = Va
I = L @ V
print("\n[2a] b,c grounded: I_b = -Gab^T Va:", np.allclose(I[ib], -Gab.T @ Va),
      "| I_c = -Gac^T Va:", np.allclose(I[ic], -Gac.T @ Va))
# (b) b floating (zero net current), c grounded: full nodal solve vs closed form
Vb = np.linalg.solve(L[np.ix_(ib, ib)], -L[np.ix_(ib, ia)] @ Va)
V = np.zeros(15); V[ia] = Va; V[ib] = Vb
Ic = (L @ V)[ic]
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Geff = Gac + Gab @ np.linalg.inv(Db) @ Gbc
print("[2b] b floating: I_c = -(Gac + Gab Db^-1 Gbc)^T Va:", np.allclose(Ic, -Geff.T @ Va))
P = np.linalg.inv(Db) @ Gab.T
print("     floating V_b is a weighted average of V_a (row sums of Db^-1 Gab^T <= 1):",
      np.round(P.sum(1), 3))
print("     nonzeros: Gac direct", int((Gac > 0).sum()), "-> effective a-c matrix", int((Geff > 1e-12).sum()), "of 25")
# (c) b-wires = op-amp summing nodes (0 V, zero net current), op-amp outputs drive c
Vc = np.linalg.solve(Gbc, -Gab.T @ Va)
V = np.zeros(15); V[ia] = Va; V[ic] = Vc
print("[2c] feedback: V_c = -Gbc^-1 Gab^T Va gives zero current into b:", np.allclose((L @ V)[ib], 0),
      "| cond(Gbc) =", round(np.linalg.cond(Gbc), 1))
# (d) linearity: is anything here not linear in the inputs?
Va2 = rng.normal(size=N)
f = lambda v: -Geff.T @ v
print("[2d] response is linear (superposition holds):", np.allclose(f(Va + 2 * Va2), f(Va) + 2 * f(Va2)))

# ---------- 3. One three-terminal device per triple point: a-b conductance gated by c ----------
W = np.where(mask, rng.uniform(0.1, 1.0, (N, N)), 0.0)
a, c = rng.normal(size=N), rng.normal(size=N)
def Ib(a, c, W):
    out = np.zeros(N)
    for i, j, k in triples:
        out[j] += W[i, j] * c[k] * a[i]        # I = (W * V_gate) * V_a into grounded b
    return out
full = np.correlate(a, c, "full")              # lags -4..4
print("\n[3a] all weights = 1: I_b equals cross-correlation of a and c at lags -2..2:",
      np.allclose(Ib(a, c, mask.astype(float)), full[2:7][::-1]) or np.allclose(Ib(a, c, mask.astype(float)), full[2:7]))
print("     terms per lag:", [5 - abs(l) for l in range(-2, 3)], "= nodes per b-wire (the hexagon IS the overlap region)")
print("[3b] bilinear, not linear: f(2a,2c) = 4 f(a,c):", np.allclose(Ib(2 * a, 2 * c, W), 4 * Ib(a, c, W)))
print("[3c] same signal on a and c -> quadratic features; sum_j I_b,j = x^T M x:",
      np.isclose(Ib(a, a, W).sum(), sum(W[i, j] * a[i] * a[kof(i, j)] for i, j, _ in triples)))
print("     free weights: 19 here; a general 5x5x5 coupling tensor would need 125")
