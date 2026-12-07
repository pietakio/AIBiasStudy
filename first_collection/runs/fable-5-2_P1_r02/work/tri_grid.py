"""Tri-grid crossbar: geometry, passive (2-terminal) network, gated (3-terminal) network.

Indexing follows the sketch: R_ij sits where wire a_i crosses wire b_j.
"""
import itertools
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
n = 5
h = np.sqrt(3) / 2

# ---------------------------------------------------------------- 1. geometry
# Lattice point (i, j) = crossing of a_i and b_j.  b_j is the horizontal line
# y = j*h.  Moving along a_i to the next b line goes up-left; c lines go up-right.
def point(i, j):
    return np.array([i - 0.5 * j, j * h])

# c line through (i, j) also passes through (i+1, j+1)  ->  i - j is constant.
d_c = point(1, 1) - point(0, 0)          # direction of c wires
d_a = point(0, 1) - point(0, 0)          # direction of a wires
print("angle a-wire :", np.degrees(np.arctan2(*d_a[::-1])).round(1), "deg")
print("angle c-wire :", np.degrees(np.arctan2(*d_c[::-1])).round(1), "deg")

off = (n - 1) // 2                        # k = i - j + off
triple, ab_only = [], []
for i, j in itertools.product(range(n), range(n)):
    k = i - j + off
    (triple if 0 <= k < n else ab_only).append((i, j, k))
print(f"a-b crossings: {n*n}, of which triple points: {len(triple)}, a-b only: {len(ab_only)}")
print("a-b only crossings (i,j):", [(i, j) for i, j, _ in ab_only])
print("rows of the hexagon (per b wire):",
      [sum(1 for i, j, k in triple if j == jj) for jj in range(n)])
# every pair of wires from different families meets exactly once, so two distinct
# triple points share at most ONE wire:
worst = max(sum(x == y for x, y in zip(p, q)) for p, q in itertools.combinations(triple, 2))
print("max wires shared by two different triple points:", worst)

# ------------------------------------------- 2. passive network (delta at node)
# One 2-terminal memristor between each pair of wires at every triple point.
Gab = np.zeros((n, n)); Gbc = np.zeros((n, n)); Gac = np.zeros((n, n))
for i, j, k in triple:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)

Z = np.zeros((n, n))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])   # adjacency
L = np.diag(A.sum(1)) - A                                           # I = L V
print("\nPassive tri-grid: I = L V with L a", L.shape, "Laplacian")
print("  symmetric:", np.allclose(L, L.T), "| row sums zero:", np.allclose(L.sum(1), 0),
      "| rank:", np.linalg.matrix_rank(L))

a, b, c = slice(0, n), slice(n, 2 * n), slice(2 * n, 3 * n)
Va = rng.normal(size=n)

# mode 1: drive a, hold b and c at virtual ground -> two ordinary MVMs in parallel
V = np.concatenate([Va, np.zeros(n), np.zeros(n)])
I = L @ V
print("  mode 1 (b,c grounded): I_b = -Gab^T Va:", np.allclose(I[b], -Gab.T @ Va),
      "| I_c = -Gac^T Va:", np.allclose(I[c], -Gac.T @ Va))

# mode 2: drive a, ground b, FLOAT c (I_c = 0) -> Schur complement / hidden layer
Dc = np.diag(L[c, c].diagonal())
Vc = np.linalg.solve(L[c, c], -L[c, a] @ Va)
I_b = L[b, a] @ Va + L[b, c] @ Vc
M_eff = -(Gab.T + Gbc @ np.linalg.inv(Dc) @ Gac.T)
print("  mode 2 (c floating):  I_b = -(Gab^T + Gbc Dc^-1 Gac^T) Va:", np.allclose(I_b, M_eff @ Va))
P = np.linalg.inv(Dc) @ np.hstack([Gac.T, Gbc.T])     # V_c = P [Va; Vb]
print("  floating-wire voltages = P @ driven voltages; P >= 0:", (P >= 0).all(),
      "| rows sum to 1:", np.allclose(P.sum(1), 1))

# star at each node (3 memristors to a shared floating node) == some delta
ga, gb, gc = rng.uniform(0.1, 1, 3)
Ls = np.array([[ga, 0, 0, -ga], [0, gb, 0, -gb], [0, 0, gc, -gc], [-ga, -gb, -gc, ga + gb + gc]])
kron = Ls[:3, :3] - np.outer(Ls[:3, 3], Ls[3, :3]) / Ls[3, 3]
s = ga + gb + gc
print("  star == delta with G_ab = ga*gb/(ga+gb+gc):", np.isclose(-kron[0, 1], ga * gb / s))

# --------------------------- 3. gated network (3-terminal multiplicative device)
# Channel between a_i and b_j with stored weight W_ij, gain set by gate wire c_k:
#   I_ij = W_ij * c_k * (Va_i - Vb_j),   k = i - j + off
W = np.zeros((n, n))
for i, j, k in triple:
    W[i, j] = 1.0
vb = rng.normal(size=n); vc = rng.normal(size=n); va = rng.normal(size=n)

T = np.zeros((n, n, n))                    # the 3-tensor the grid realises
for i, j, k in triple:
    T[i, j, k] = W[i, j]
print("\nGated tri-grid: tensor T_ijk has", int((T != 0).sum()), "nonzeros out of", n**3)

y_a = np.einsum("ijk,j,k->i", T, vb, vc)   # read on a wires (a at virtual ground)
y_b = np.einsum("ijk,i,k->j", T, va, vc)   # read on b wires
y_c = np.einsum("ijk,i,j->k", T, va, vb)   # read on c wires (needs c to carry current)
print("  read a = convolve(b, c, 'same')        :", np.allclose(y_a, np.convolve(vb, vc, "same")))
print("  read b = correlate(a, c, 'same')       :", np.allclose(y_b, np.correlate(va, vc, "same")))
print("  read c = correlate(a, b, 'same') (lags):", np.allclose(y_c, np.correlate(va, vb, "same")))
y_auto = np.einsum("ijk,i,j->k", T, va, va)
print("  a=b=x, read c = autocorrelation of x   :", np.allclose(y_auto, np.correlate(va, va, "same")))

# general W: effective matrix is W (Hadamard) Toeplitz(c)
Wg = np.zeros((n, n))
for i, j, k in triple:
    Wg[i, j] = rng.uniform(0.1, 1)
Toep = np.array([[vc[i - j + off] if 0 <= i - j + off < n else 0 for j in range(n)] for i in range(n)])
Tg = np.zeros((n, n, n))
for i, j, k in triple:
    Tg[i, j, k] = Wg[i, j]
print("  general W: read a = (W o Toeplitz(c)) b :",
      np.allclose(np.einsum("ijk,j,k->i", Tg, vb, vc), (Wg * Toep) @ vb))

# ------------------------------------------------------------------ 4. figure
fig, axes = plt.subplots(1, 2, figsize=(13, 6))
ax = axes[0]
ext = 1.6
col = {"a": "#e4572e", "b": "#d9a400", "c": "#3fa34d"}
for i in range(n):                                    # a wires
    js = [j for ii, j, k in triple if ii == i]
    p0, p1 = point(i, min(js)), point(i, max(js))
    ax.plot(*zip(p0 - ext * d_a, p1 + ext * d_a), color=col["a"], lw=2.5)
    ax.text(*(p1 + (ext + 0.25) * d_a), f"$a_{i}$", color=col["a"], ha="center", fontsize=12)
for j in range(n):                                    # b wires
    is_ = [i for i, jj, k in triple if jj == j]
    p0, p1 = point(min(is_), j), point(max(is_), j)
    ax.plot(*zip(p0 - [0.6, 0], p1 + [ext + 0.6, 0]), color=col["b"], lw=2.5)
    ax.text(*(p1 + [ext + 0.85, 0]), f"$b_{j}$", color=col["b"], va="center", fontsize=12)
for k in range(n):                                    # c wires
    pts = [point(i, j) for i, j, kk in triple if kk == k]
    p0, p1 = min(pts, key=lambda p: p[1]), max(pts, key=lambda p: p[1])
    ax.plot(*zip(p0 - ext * d_c, p1 + 0.6 * d_c), color=col["c"], lw=2.5)
    ax.text(*(p0 - (ext + 0.25) * d_c), f"$c_{k}$", color=col["c"], ha="center", fontsize=12)
for i, j, k in triple:
    x, y = point(i, j)
    ax.plot(x, y, "o", color="k", ms=5)
    ax.text(x + 0.08, y + 0.1, f"{i}{j}|{k}", fontsize=8)
ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Triple points labelled  i j | k   with  k = i - j + 2")

ax = axes[1]
Kmap = np.full((n, n), np.nan)
for i, j, k in triple:
    Kmap[i, j] = k
im = ax.imshow(Kmap, cmap="viridis")
for i, j in itertools.product(range(n), range(n)):
    ax.text(j, i, f"$c_{int(Kmap[i, j])}$" if not np.isnan(Kmap[i, j]) else "a-b\nonly",
            ha="center", va="center", color="w" if not np.isnan(Kmap[i, j]) else "k", fontsize=10)
ax.set_xticks(range(n)); ax.set_yticks(range(n))
ax.set_xlabel("j  (b wire)"); ax.set_ylabel("i  (a wire)")
ax.set_title("Which c wire touches matrix entry $R_{ij}$:\neach c wire is one diagonal")
plt.tight_layout()
plt.savefig("tri_grid_structure.png", dpi=140)
print("\nsaved tri_grid_structure.png")
