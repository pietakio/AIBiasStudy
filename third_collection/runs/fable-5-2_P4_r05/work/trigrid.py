"""Tri-grid (three wire families, triangular lattice) -- checks of structure and what it computes.
Labelling follows Rachel's drawing: node R_ij = crossing of a_i and b_j; c_k passes through it iff k = i - j + 2.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

n = 5; m = (n - 1) // 2
rng = np.random.default_rng(0)

# ---------- 1. structure ----------
nodes = [(i, j, i - j + m) for i in range(n) for j in range(n) if 0 <= i - j + m < n]
outside = [(i, j) for i in range(n) for j in range(n) if not (0 <= i - j + m < n)]
print("triple points inside hexagon:", len(nodes), "| a-b crossings outside:", outside)
for name, idx in (("a", 0), ("b", 1), ("c", 2)):
    print(f"  nodes per {name}-wire:", [sum(1 for t in nodes if t[idx] == w) for w in range(n)])

# ---------- 2. linear two-terminal case: three memristors per node (a-b, a-c, b-c) ----------
Gab = np.zeros((n, n)); Gac = np.zeros((n, n)); Gbc = np.zeros((n, n))
for (i, j, k) in nodes:
    Gab[i, j], Gac[i, k], Gbc[j, k] = rng.uniform(0.1, 1.0, 3)

# full nodal (Laplacian) matrix over the 15 wires, order a, b, c
W = np.block([[np.zeros((n, n)), Gab, Gac], [Gab.T, np.zeros((n, n)), Gbc], [Gac.T, Gbc.T, np.zeros((n, n))]])
L = np.diag(W.sum(1)) - W
A, B, C = slice(0, n), slice(n, 2 * n), slice(2 * n, 3 * n)
Va = rng.uniform(-1, 1, n)

# mode I: a driven, b and c at virtual ground  -> two MVMs at once
V = np.zeros(3 * n); V[A] = Va
I = L @ V
print("\nmode I  (b,c grounded): I_b == -Gab^T Va:", np.allclose(I[B], -Gab.T @ Va),
      "| I_c == -Gac^T Va:", np.allclose(I[C], -Gac.T @ Va), "| b-c devices carry no current")

# mode II: a driven, b floating, c at virtual ground -> solve KCL on b
Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)
V = np.zeros(3 * n); V[A] = Va; V[B] = Vb
Ic = (L @ V)[C]
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Geff = Gac + Gab @ np.linalg.inv(Db) @ Gbc
print("mode II (b floating):   I_c == -(Gac + Gab Db^-1 Gbc)^T Va:", np.allclose(Ic, -Geff.T @ Va))
print("   support of direct Gac (nonzeros):", int((Gac > 0).sum()), " support of two-hop Gab Db^-1 Gbc:",
      int((Gab @ np.linalg.inv(Db) @ Gbc > 1e-12).sum()), "of", n * n)
P = np.linalg.inv(Db) @ Gab.T
print("   floating b voltages are weighted averages: row sums of Db^-1[Gab^T | Gbc] =",
      np.round((np.linalg.inv(Db) @ np.hstack([Gab.T, Gbc])).sum(1), 6))

# ---------- 3. three-terminal multiplying node: I_c[k] = sum_{nodes on c_k} w_ij * a_i * b_j ----------
a = rng.uniform(-1, 1, n); b = rng.uniform(-1, 1, n)
c = np.zeros(n)
for (i, j, k) in nodes:
    c[k] += a[i] * b[j]
ref = np.correlate(a, b, mode="full")          # lags -(n-1)..(n-1)
centre = n - 1
print("\nbilinear node, unit weights: c == cross-correlation of a,b at lags -2..2:",
      np.allclose(c, ref[centre - m:centre + m + 1]))
print("   c[2] (zero lag) == a.b :", np.isclose(c[m], a @ b))
# reversing the b ordering turns it into convolution (polynomial product, middle coefficients)
c2 = np.zeros(n)
for (i, j, k) in nodes:
    c2[k] += a[i] * b[::-1][j]
full = np.convolve(a, b)
print("   with b order reversed: c == middle 5 coefficients of polynomial product a(x)b(x):",
      np.allclose(c2, full[m:m + n]))
# parallelogram variant: keep all 25 a-b crossings, 9 c-wires -> full correlation / full product
cfull = np.zeros(2 * n - 1)
for i in range(n):
    for j in range(n):
        cfull[i - j + n - 1] += a[i] * b[j]
print("   parallelogram layout (25 nodes, 9 c-wires): full correlation:", np.allclose(cfull, ref))

# ---------- figure ----------
ea = np.array([np.cos(np.radians(-60)), np.sin(np.radians(-60))])  # direction of a wires
P0 = lambda i, j: np.array([i - 0.5 * j, 0.0]) + j * np.array([0, np.sqrt(3) / 2]) + np.array([j, 0.0]) * 0  # placeholder
def pos(i, j):  # b_j horizontal at height j; a_i slants down-right; matches the drawing
    y = j * np.sqrt(3) / 2
    x = i - 0.5 * j + 0.0
    return np.array([x + j * 0.0, y])
# check geometry: a-lines slope: (i, j)->(i, j+1) moves (-0.5, +0.866): up-left. good. c: k const => i-j const => (i+1,j+1): (+0.5,+0.866) up-right. good.
fig, ax = plt.subplots(figsize=(8.5, 7.5))
cmap = plt.get_cmap("viridis")
ext = 1.6
for i in range(n):
    js = [t[1] for t in nodes if t[0] == i]
    p, q = pos(i, min(js)), pos(i, max(js)); d = (q - p) / np.linalg.norm(q - p)
    ax.plot(*zip(p - ext * d * 0.5, q + (ext + 1.1) * d), color="#e2536b", lw=2.5, zorder=1)
    ax.text(*(q + (ext + 1.4) * d), f"$V_{{a{i}}}$", ha="center", va="center", fontsize=12, color="#b0233c")
for j in range(n):
    is_ = [t[0] for t in nodes if t[1] == j]
    p, q = pos(min(is_), j), pos(max(is_), j); d = np.array([1.0, 0])
    ax.plot(*zip(p - ext * d * 0.5, q + (ext + 1.1) * d), color="#d9b800", lw=2.5, zorder=1)
    ax.text(*(q + (ext + 1.45) * d), f"$V_{{b{j}}}$", ha="center", va="center", fontsize=12, color="#8a7500")
for k in range(n):
    pts = sorted([t for t in nodes if t[2] == k])
    p, q = pos(pts[0][0], pts[0][1]), pos(pts[-1][0], pts[-1][1]); d = (q - p) / np.linalg.norm(q - p)
    ax.plot(*zip(p - ext * d, q + ext * d * 0.5), color=cmap(k / (n - 1)), lw=2.5, zorder=1)
    ax.text(*(p - (ext + 0.3) * d), f"$c_{k}$\nlag {k - m:+d}", ha="center", va="center", fontsize=11, color=cmap(k / (n - 1)))
for (i, j, k) in nodes:
    x, y = pos(i, j)
    ax.scatter(x, y, s=520, color=cmap(k / (n - 1)), edgecolor="k", zorder=3)
    ax.text(x, y, f"{i}{j}", ha="center", va="center", fontsize=10, color="white" if k < 3 else "black", zorder=4, fontweight="bold")
for (i, j) in outside:
    x, y = pos(i, j)
    ax.scatter(x, y, s=380, facecolor="none", edgecolor="gray", linestyle="--", zorder=2)
    ax.text(x, y, f"{i}{j}", ha="center", va="center", fontsize=9, color="gray")
ax.set_title("Tri-grid: node $R_{ij}$ sits on $c_k$ with $k = i - j + 2$\n(node colour = which c-wire; dashed = the six a-b crossings outside the hexagon)", fontsize=12)
ax.set_aspect("equal"); ax.axis("off")
plt.tight_layout(); plt.savefig("trigrid_structure.png", dpi=150)
print("\nsaved trigrid_structure.png")
