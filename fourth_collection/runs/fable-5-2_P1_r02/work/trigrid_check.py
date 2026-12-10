"""Sanity checks for the tri-grid (three wire families on a triangular lattice).

Labelling follows the sketch: R_ij sits where a_i crosses b_j, and the c-wire
through that point is c_k with k = i - j + (n-1)/2  (c-wires run along the
diagonals of the a-b matrix).
"""
import numpy as np

rng = np.random.default_rng(0)
n = 5
off = (n - 1) // 2


def k_of(i, j):
    return i - j + off


# ---------- 1. geometry -------------------------------------------------
triple = [(i, j) for i in range(n) for j in range(n) if 0 <= k_of(i, j) < n]
pair_only = [(i, j) for i in range(n) for j in range(n) if not 0 <= k_of(i, j) < n]
print(f"1. a-b crossings: {n*n}, triple points: {len(triple)}, a-b only: {pair_only}")

# ---------- 2. passive delta model: three 2-terminal devices per site ----
Gab = np.zeros((n, n))  # [i, j]
Gbc = np.zeros((n, n))  # [j, k]
Gca = np.zeros((n, n))  # [k, i]
for i, j in triple:
    k = k_of(i, j)
    Gab[i, j], Gbc[j, k], Gca[k, i] = rng.uniform(0.1, 1.0, 3)

# full nodal matrix, node order: a(0..n-1), b, c
Z = np.zeros((n, n))
A = np.block([[Z, Gab, Gca.T], [Gab.T, Z, Gbc], [Gca, Gbc.T, Z]])
Y = np.diag(A.sum(1)) - A
a, b, c = slice(0, n), slice(n, 2 * n), slice(2 * n, 3 * n)

Va = rng.uniform(-1, 1, n)

# (i) b and c held at virtual ground: two matrix-vector products at once
V = np.zeros(3 * n); V[a] = Va
I = Y @ V  # current flowing INTO the network at each node
print("2a. I_b = -Gab^T Va :", np.allclose(I[b], -Gab.T @ Va),
      "| I_c = -Gca Va :", np.allclose(I[c], -Gca @ Va))

# (ii) b floating (no current), c grounded: solve for Vb, read I_c
Vb = np.linalg.solve(Y[b, b], -Y[b, a] @ Va)
V = np.zeros(3 * n); V[a] = Va; V[b] = Vb
Ic = (Y @ V)[c]
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Geff = Gca + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("2b. floating b: I_c = -(Gca + Gbc^T Db^-1 Gab^T) Va :", np.allclose(Ic, -Geff @ Va))
print("    hidden-layer voltages are a weighted average, |Vb|max/|Va|max =",
      round(abs(Vb).max() / abs(Va).max(), 3))

# ---------- 3. star (one floating node per site) == delta ----------------
ga, gb, gc = rng.uniform(0.1, 1.0, (3, len(triple)))
m = len(triple)
N = 3 * n + m
As = np.zeros((N, N))
for s, (i, j) in enumerate(triple):
    k = k_of(i, j)
    for wire, g in ((i, ga[s]), (n + j, gb[s]), (2 * n + k, gc[s])):
        As[wire, 3 * n + s] = As[3 * n + s, wire] = g
Ys = np.diag(As.sum(1)) - As
ext, inn = slice(0, 3 * n), slice(3 * n, N)
Ykron = Ys[ext, ext] - Ys[ext, inn] @ np.linalg.solve(Ys[inn, inn], Ys[inn, ext])
Ad = np.zeros((3 * n, 3 * n))
for s, (i, j) in enumerate(triple):
    k = k_of(i, j)
    S = ga[s] + gb[s] + gc[s]
    for (p, q, g) in ((i, n + j, ga[s] * gb[s] / S),
                      (n + j, 2 * n + k, gb[s] * gc[s] / S),
                      (2 * n + k, i, gc[s] * ga[s] / S)):
        Ad[p, q] += g; Ad[q, p] += g
Yd = np.diag(Ad.sum(1)) - Ad
print("3. star sites Kron-reduce to delta sites (Y-Delta):", np.allclose(Ykron, Yd))

# ---------- 4. three-terminal (gated) devices ----------------------------
# a = drain (small signal), b = source at virtual ground, c = gate.
# Square-law triode: I = beta * ((Vg - VT) * Vd - Vd^2 / 2)
beta, VT = 1.0, 0.4
sig = rng.uniform(-0.05, 0.05, n)        # live signal on a-wires
ker = rng.uniform(-0.3, 0.3, n)          # live "kernel" on c-wires (about a bias)
bias = 1.0


def read_b(vg):
    out = np.zeros(n)
    for i, j in triple:
        out[j] += beta * ((vg[k_of(i, j)] - VT) * sig[i] - sig[i] ** 2 / 2)
    return out


Ib = read_b(bias + ker) - read_b(np.full(n, bias))   # reference subtraction
full = np.correlate(sig, ker, mode="full")           # lags -(n-1)..(n-1)
# I_b[j] = sum_i sig[i] * ker[i - j + off]  -> lag = j - off
expect = np.array([full[(n - 1) + (j - off)] for j in range(n)])
print("4. gated tri-grid, b-currents == cross-correlation(a, c):", np.allclose(Ib, beta * expect))
print("   I_b      =", np.round(Ib, 5))
print("   corr(a,c)=", np.round(expect, 5))

# one-hot gate pattern = shift of the input
for kk in range(n):
    onehot = np.zeros(n); onehot[kk] = 1.0
    out = np.zeros(n)
    for i, j in triple:
        out[j] += onehot[k_of(i, j)] * sig[i]
    shifted = np.array([sig[j + kk - off] if 0 <= j + kk - off < n else 0 for j in range(n)])
    assert np.allclose(out, shifted)
print("   one-hot gate on c_k routes a_i -> b_(i-k+off): shift register / router OK")
