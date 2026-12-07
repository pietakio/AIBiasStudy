"""Tri-grid crossbar: check the geometry and what the physics computes.

Three families of parallel wires, normals at 0, 120, 240 degrees.
Line m of family k is the set of points r with  n_k . r = (m + offset_k) * d.
"""
import itertools
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
ANG = np.deg2rad([0, 120, 240])
NORMALS = np.stack([np.cos(ANG), np.sin(ANG)], axis=1)


def crossing(k1, m1, k2, m2, offsets):
    """Point where line m1 of family k1 meets line m2 of family k2."""
    A = np.stack([NORMALS[k1], NORMALS[k2]])
    rhs = np.array([m1 + offsets[k1], m2 + offsets[k2]])
    return np.linalg.solve(A, rhs)


def incidences(n, offsets, tol=1e-9):
    """Enumerate A-B crossings; report which also lie on a C wire."""
    idx = range(-n, n + 1)
    triples, pair_only = [], 0
    for a, b in itertools.product(idx, idx):
        p = crossing(0, a, 1, b, offsets)
        c_real = NORMALS[2] @ p - offsets[2]
        c = int(round(c_real))
        if abs(c_real - c) < tol and -n <= c <= n:
            triples.append((a, b, c))
        else:
            pair_only += 1
    return triples, pair_only


# ---------- 1. geometry: where do three wires meet? ----------
n = 4
N = 2 * n + 1
triples, _ = incidences(n, offsets=(0, 0, 0))
print(f"[1] {N} wires per family, all three concurrent")
print(f"    triple points: {len(triples)}   (hex number 3n^2+3n+1 = {3*n*n+3*n+1};"
      f" full tensor would need N^3 = {N**3})")
print(f"    every triple point has a+b+c = 0: {all(a+b+c == 0 for a,b,c in triples)}")

triples_k, _ = incidences(n, offsets=(0, 0, 0.5))
print(f"[1b] family C shifted half a pitch (kagome): triple points = {len(triples_k)}")

# ---------- 2. three-terminal cell (gate on B): bilinear readout ----------
# Parallelogram layout: a, b in [0, M), output wire index s = a + b in [0, 2M-1)
M = 6
x = rng.normal(size=M)           # voltages on A wires (source side)
y = rng.normal(size=M)           # gate voltages on B wires
w = np.ones((M, M))              # stored weight at each triple point
I = np.zeros(2 * M - 1)
for a in range(M):
    for b in range(M):
        I[a + b] += w[a, b] * x[a] * y[b]   # ideal cell: I = w * Vgate * Vds, summed on C wire
print(f"[2] uniform weights: C-wire currents == np.convolve(x, y): "
      f"{np.allclose(I, np.convolve(x, y))}")

# same thing seen as a matrix-vector product: the B wires address the diagonals
G = np.zeros((2 * M - 1, M))
for a in range(M):
    for b in range(M):
        G[a + b, a] = w[a, b] * y[b]
print(f"    equivalently I = G(y) @ x with G[s, a] = w * y[s-a] (Toeplitz): "
      f"{np.allclose(G @ x, I)}")

# ---------- 3. two-terminal (passive) cells, middle layer floating ----------
nA, nB, nC = 5, 4, 3
G_AB = rng.uniform(0.1, 1, size=(nA, nB))
G_BC = rng.uniform(0.1, 1, size=(nB, nC))
G_AC = rng.uniform(0.1, 1, size=(nA, nC))
VA = rng.normal(size=nA)

# full nodal analysis: A driven, C at virtual ground, B floating (KCL: zero net current)
L = np.zeros((nA + nB + nC,) * 2)
sA, sB, sC = slice(0, nA), slice(nA, nA + nB), slice(nA + nB, None)
L[sA, sB] = -G_AB; L[sB, sA] = -G_AB.T
L[sB, sC] = -G_BC; L[sC, sB] = -G_BC.T
L[sA, sC] = -G_AC; L[sC, sA] = -G_AC.T
L[np.diag_indices_from(L)] = -L.sum(axis=1)
VB = np.linalg.solve(L[sB, sB], -L[sB, sA] @ VA)       # C is at 0 V
I_C = -(L[sC, sA] @ VA + L[sC, sB] @ VB)                # current into the C terminals

D_B = np.diag(G_AB.sum(axis=0) + G_BC.sum(axis=1))
G_eff = G_AC.T + G_BC.T @ np.linalg.inv(D_B) @ G_AB.T   # Schur complement (Kron reduction)
print(f"[3] floating middle layer: I_C == (G_AC^T + G_BC^T D_B^-1 G_AB^T) V_A: "
      f"{np.allclose(I_C, G_eff @ VA)}")

# ---------- figure ----------
fig, axes = plt.subplots(1, 2, figsize=(13, 6.2))
cols = ["#c0392b", "#2471a3", "#1e8449"]
names = ["A", "B", "C"]
nfig = 2
for ax, offs, title in [
    (axes[0], (0, 0, 0), "Concurrent: all three wires meet\n(triple points, a + b + c = 0)"),
    (axes[1], (0, 0, 0.5), "Kagome: C shifted half a pitch\n(pairwise crossings only)"),
]:
    R = 3.4
    for k in range(3):
        t = np.array([-NORMALS[k][1], NORMALS[k][0]])
        for m in range(-nfig, nfig + 1):
            p0 = NORMALS[k] * (m + offs[k])
            seg = np.stack([p0 - R * t, p0 + R * t])
            ax.plot(seg[:, 0], seg[:, 1], color=cols[k], lw=2, alpha=0.85)
            end = p0 + (R + 0.3) * t
            ax.text(end[0], end[1], f"{names[k].lower()}={m}", color=cols[k],
                    ha="center", va="center", fontsize=9)
    tr, _ = incidences(nfig, offs)
    if tr:
        for a, b, c in tr:
            p = crossing(0, a, 1, b, offs)
            ax.plot(*p, "o", color="k", ms=7, zorder=5)
            ax.text(p[0] + 0.08, p[1] + 0.13, f"({a},{b},{c})", fontsize=7, zorder=6)
    else:
        for k1, k2 in [(0, 1), (1, 2), (0, 2)]:
            for m1, m2 in itertools.product(range(-nfig, nfig + 1), repeat=2):
                p = crossing(k1, m1, k2, m2, offs)
                if np.hypot(*p) < R:
                    ax.plot(*p, "s", color="0.25", ms=4, zorder=5)
    ax.set_title(title, fontsize=11)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-4.3, 4.3); ax.set_ylim(-4.3, 4.3)
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid_geometry.png", dpi=140)
print("saved trigrid_geometry.png")
