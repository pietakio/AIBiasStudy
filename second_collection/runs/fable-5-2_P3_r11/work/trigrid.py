"""Tri-grid crossbar: geometry figure + numerical checks.

Three wire families A, B, C at 0/60/120 degrees.
  Variant 1 (triple-point): all three wires meet at every node -> node (i, j, k) with k = i + j.
  Variant 2 (kagome): C family shifted half a pitch -> only pairwise crossings A-B, B-C, A-C.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
a1 = np.array([1.0, 0.0])
a2 = np.array([0.5, np.sqrt(3) / 2])
COL = {"A": "#d1495b", "B": "#2e86ab", "C": "#3c9d5d"}


def xy(i, j):
    return i * a1 + j * a2


def segment(family, idx, n):
    """End points of wire `idx` of a family, clipped to the hexagon |i|,|j|,|i+j| <= n."""
    pad = 0.45
    if family == "A":      # constant i, runs along a2
        j0, j1 = max(-n, -n - idx), min(n, n - idx)
        return xy(idx, j0 - pad), xy(idx, j1 + pad)
    if family == "B":      # constant j, runs along a1
        i0, i1 = max(-n, -n - idx), min(n, n - idx)
        return xy(i0 - pad, idx), xy(i1 + pad, idx)
    # C: constant i + j = idx, runs along a1 - a2
    i0, i1 = max(-n, idx - n), min(n, idx + n)
    return xy(i0 - pad, idx - i0 + pad), xy(i1 + pad, idx - i1 - pad)


def cross(s1, s2):
    """Intersection point of two wire segments, or None."""
    p, r = s1[0], s1[1] - s1[0]
    q, t = s2[0], s2[1] - s2[0]
    den = r[0] * t[1] - r[1] * t[0]
    u = ((q - p)[0] * t[1] - (q - p)[1] * t[0]) / den
    v = ((q - p)[0] * r[1] - (q - p)[1] * r[0]) / den
    return p + u * r if (0 <= u <= 1 and 0 <= v <= 1) else None


def draw(ax, n, shift, title):
    segs = {}
    for fam, z in (("A", 1), ("B", 2), ("C", 3)):
        idxs = np.arange(-n, n + 1).astype(float)
        if fam == "C" and shift:
            idxs = idxs[:-1] + shift
        segs[fam] = [segment(fam, idx, n) for idx in idxs]
        for p, q in segs[fam]:
            ax.plot([p[0], q[0]], [p[1], q[1]], color=COL[fam], lw=2.2, zorder=z,
                    solid_capstyle="round")
    pairs = [("A", "B", "#7b4b94"), ("A", "C", "#b5651d"), ("B", "C", "#1b7f79")]
    if not shift:
        pairs = [("A", "B", "k")]
    for f, g, col in pairs:
        P = np.array([x for s1 in segs[f] for s2 in segs[g] if (x := cross(s1, s2)) is not None])
        ax.scatter(P[:, 0], P[:, 1], s=40, color=col, zorder=5,
                   label=f"{f}-{g} device" if shift else "A-B-C triple point")
    ax.legend(loc="lower left", fontsize=8, frameon=False)
    ax.set_title(title, fontsize=11)
    ax.set_aspect("equal")
    ax.axis("off")


fig, axes = plt.subplots(1, 2, figsize=(11, 6.2))
draw(axes[0], 3, 0.0, "Variant 1: triple points\nwires A$_i$, B$_j$, C$_k$ meet only where k = i + j")
draw(axes[1], 3, 0.5, "Variant 2: kagome (C shifted half a pitch)\nonly pairwise crossings, three separate matrices")
for fam, x in zip("ABC", (0.40, 0.50, 0.60)):
    fig.text(x, 0.03, f"layer {fam}", color=COL[fam], ha="center", fontsize=11, weight="bold")
fig.tight_layout(rect=(0, 0.06, 1, 0.97))
fig.savefig("trigrid_geometries.png", dpi=160)

# ---------------------------------------------------------------------------
# Check 1: passive tri-grid with the middle layer floating (kagome variant).
# Drive A with voltages, hold C at virtual ground, let B float, read currents at C.
nA, nB, nC = 6, 4, 5
G_AB = rng.uniform(0.1, 1.0, (nA, nB))
G_BC = rng.uniform(0.1, 1.0, (nB, nC))
G_AC = rng.uniform(0.1, 1.0, (nA, nC))

N = nA + nB + nC
W_adj = np.zeros((N, N))
A, B, C = slice(0, nA), slice(nA, nA + nB), slice(nA + nB, N)
W_adj[A, B], W_adj[B, C], W_adj[A, C] = G_AB, G_BC, G_AC
W_adj += W_adj.T
L = np.diag(W_adj.sum(1)) - W_adj          # Kirchhoff (Laplacian) matrix

vA = rng.normal(size=nA)
vB = np.linalg.solve(L[B, B], -L[B, A] @ vA)   # zero net current into each floating B wire
I_C = -(L[C, A] @ vA + L[C, B] @ vB)           # current collected by the grounded C wires

D_B = np.diag(G_AB.sum(0) + G_BC.sum(1))
W_eff = G_AC.T + G_BC.T @ np.linalg.inv(D_B) @ G_AB.T
print("Check 1  floating-middle tri-grid == G_AC^T + G_BC^T D_B^-1 G_AB^T :",
      np.allclose(I_C, W_eff @ vA))
print("         all entries of the effective matrix positive:", bool((W_eff > 0).all()))
print("         rank of the via-B path:", np.linalg.matrix_rank(G_BC.T @ np.linalg.inv(D_B) @ G_AB.T),
      "(= number of B wires,", nB, ")")
print("         B wire voltages lie inside the range of the A voltages:",
      bool(vB.min() >= min(vA.min(), 0) and vB.max() <= max(vA.max(), 0)))

# Check 2: triple-point variant with a multiplying three-terminal node.
# Node (i, j) puts a current w_ij * a_i * b_j on wire C_{i+j}.
n = 7
a, b = rng.normal(size=n), rng.normal(size=n)
I = np.zeros(2 * n - 1)
for i in range(n):
    for j in range(n):
        I[i + j] += a[i] * b[j]
print("Check 2  C-wire currents == convolution / polynomial product of a and b:",
      np.allclose(I, np.convolve(a, b)))

# Check 3: triple-point variant, C wires used as gates.
# A gate voltage c_k on wire C_k rescales every device along that diagonal.
G = rng.uniform(0.1, 1.0, (n, n))
c = rng.uniform(0.0, 1.0, 2 * n - 1)
hankel = c[np.add.outer(np.arange(n), np.arange(n))]
x = rng.normal(size=n)
y = np.array([sum(G[i, j] * c[i + j] * x[j] for j in range(n)) for i in range(n)])
print("Check 3  gated read-out == (G * Hankel(c)) @ x :", np.allclose(y, (G * hankel) @ x))
