"""Tri-grid memristor array: quick checks of two readings of the idea.

Variant K ("kagome"): three wire families offset so they cross pairwise.
    -> 3 N^2 two-terminal devices, complete tripartite graph K_{N,N,N}.
Variant T ("triple point"): three families concurrent at lattice sites.
    -> N^2 sites, third wire index is forced to be c = a + b.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5

# ---------- Variant K: nodal analysis of the tripartite network ----------
Gab = rng.uniform(0.1, 1.0, (N, N))   # device between wire a_i and b_j
Gac = rng.uniform(0.1, 1.0, (N, N))
Gbc = rng.uniform(0.1, 1.0, (N, N))

# Full 3N x 3N conductance (Laplacian) matrix, node order [A | B | C]
W = np.block([[np.zeros((N, N)), Gab, Gac],
              [Gab.T, np.zeros((N, N)), Gbc],
              [Gac.T, Gbc.T, np.zeros((N, N))]])
L = np.diag(W.sum(1)) - W
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)

Va = rng.normal(size=N)

# Mode 1: drive A, ground B and C  -> two independent mat-vecs
V = np.concatenate([Va, np.zeros(N), np.zeros(N)])
I = L @ V                                   # current injected at each node
assert np.allclose(-I[B], Gab.T @ Va) and np.allclose(-I[C], Gac.T @ Va)

# Mode 2: drive A, FLOAT B (no net current), ground C
#   solve L_BB Vb = -L_BA Va   (KCL at floating nodes)
Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)
V = np.concatenate([Va, Vb, np.zeros(N)])
Ic_sim = -(L @ V)[C]
Db = np.diag(Gab.sum(0) + Gbc.sum(1))       # total conductance on each B wire
M_eff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
assert np.allclose(Ic_sim, M_eff @ Va)
print("Mode 2 OK: I_C = (Gac^T + Gbc^T Db^-1 Gab^T) V_A   [skip path + normalised 2-hop path]")
assert np.allclose(L[B, B], Db)             # L_BB diagonal: B wires don't touch each other

# Is it still linear in the inputs?  (superposition)
Va2 = rng.normal(size=N)
assert np.allclose(M_eff @ (Va + 2 * Va2), M_eff @ Va + 2 * M_eff @ Va2)
print("...and still linear in V (superposition holds), as it must for ohmic devices")

# Device counts / sneak paths
print(f"Devices: bipartite crossbar N^2 = {N*N};  tri-grid 3N^2 = {3*N*N} on 3N = {3*N} wires")

# ---------- Variant T: triple points force c = a + b ----------
x = rng.normal(size=N)
y = rng.normal(size=N)
T = rng.uniform(0.1, 1.0, (N, N))           # one 3-terminal weight per site
out = np.zeros(2 * N - 1)
for a in range(N):
    for b in range(N):
        out[a + b] += T[a, b] * x[a] * y[b]   # multiplicative (gated) device
# with uniform weights the array IS a discrete convolution / polynomial product
out_u = np.zeros(2 * N - 1)
for a in range(N):
    for b in range(N):
        out_u[a + b] += x[a] * y[b]
assert np.allclose(out_u, np.convolve(x, y))
print("Variant T OK: uniform gated devices -> third-layer currents = np.convolve(x, y)")
print(f"   third family needs 2N-1 = {2*N-1} wires, exactly the length of a full convolution")

# ---------- Picture of the two variants ----------
fig, axes = plt.subplots(1, 2, figsize=(11, 5.2))
cols = ["#d1495b", "#2e86ab", "#3c9d5d"]
dirs = [np.deg2rad(0), np.deg2rad(60), np.deg2rad(120)]
h = np.sqrt(3) / 2
for ax, offset, title in [(axes[0], 0.0, "Variant T: triple points\n(one site touches all 3 layers, c = a + b)"),
                          (axes[1], 1 / 3, "Variant K: offset / kagome\n(3 pairwise crossbars: A-B, B-C, A-C)")]:
    lines = []
    for f, th in enumerate(dirs):
        d = np.array([np.cos(th), np.sin(th)])
        n = np.array([-np.sin(th), np.cos(th)])
        for k in range(-3, 4):
            off = (k + (offset if f == 2 else 0.0)) * h
            p = n * off
            ax.plot(*zip(p - 4 * d, p + 4 * d), color=cols[f], lw=2.2, alpha=0.85, zorder=1)
            lines.append((f, p, d))
    pts = []
    for i in range(len(lines)):
        for j in range(i + 1, len(lines)):
            f1, p1, d1 = lines[i]; f2, p2, d2 = lines[j]
            if f1 == f2:
                continue
            t = np.linalg.solve(np.column_stack([d1, -d2]), p2 - p1)
            q = p1 + t[0] * d1
            if np.hypot(*q) < 2.6:
                pts.append(q)
    pts = np.unique(np.round(pts, 6), axis=0)
    ax.scatter(pts[:, 0], pts[:, 1], s=55, color="k", zorder=3)
    ax.set_xlim(-3, 3); ax.set_ylim(-3, 3); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(title, fontsize=11)
fig.suptitle("Two ways three wire families can meet (dots = device sites)", fontsize=12)
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid_variants.png", dpi=140)
print("saved trigrid_variants.png")
