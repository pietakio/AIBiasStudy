"""Numerical checks for the three-family ("tri-grid") crossbar, N = 5 lines per family.

Indexing follows the sketch: R_ij sits on a_i and b_j; the c-line through it is k = i - j + 2.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N, OFF = 5, 2
kof = lambda i, j: i - j + OFF

# ---------- 1. geometry / counting ----------
triple = [(i, j, kof(i, j)) for i in range(N) for j in range(N) if 0 <= kof(i, j) < N]
print("triple points:", len(triple), "| a-b crossings with no c line:", N * N - len(triple))

# ---------- 2. linear two-terminal devices, full tripartite Laplacian ----------
# Every pair of non-parallel wires crosses once, so each block is a full N x N matrix.
Gab, Gbc, Gac = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))   # Gab[i,j], Gbc[j,k], Gac[i,k]
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(A.sum(1)) - A                      # I = L V  (current injected into each wire)
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
Va = rng.normal(size=N)

# (i) a driven, b and c at virtual ground: two MVMs at once
V = np.zeros(3 * N); V[a] = Va
I = L @ V
print("clamped: I_b = -Gab^T Va:", np.allclose(I[b], -Gab.T @ Va),
      "| I_c = -Gac^T Va:", np.allclose(I[c], -Gac.T @ Va))

# (ii) a driven, b floating, c at virtual ground: Schur complement (Kron reduction)
Vb = np.linalg.solve(L[b, b], -L[b, a] @ Va)   # KCL on the floating wires
V[b] = Vb
I = L @ V
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
M_eff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("floating b: I_c = -(Gac^T + Gbc^T Db^-1 Gab^T) Va:", np.allclose(I[c], -M_eff @ Va),
      "| I_b = 0:", np.allclose(I[b], 0))

# (iii) star (Y) junction with a hidden internal node == delta of three pairwise devices
ga, gb, gc = rng.uniform(0.1, 1.0, 3)
Ly = np.array([[ga, 0, 0, -ga], [0, gb, 0, -gb], [0, 0, gc, -gc], [-ga, -gb, -gc, ga + gb + gc]])
Lred = Ly[:3, :3] - np.outer(Ly[:3, 3], Ly[3, :3]) / Ly[3, 3]
s = ga + gb + gc
Ld = np.array([[ga*gb + ga*gc, -ga*gb, -ga*gc], [-ga*gb, ga*gb + gb*gc, -gb*gc],
               [-ga*gc, -gb*gc, ga*gc + gb*gc]]) / s
print("star == delta after eliminating internal node:", np.allclose(Lred, Ld))

# ---------- 3. bilinear (gated) three-terminal junctions at the triple points ----------
x, y = rng.normal(size=N), rng.normal(size=N)
Ic = np.zeros(N)
for i, j, k in triple:
    Ic[k] += x[i] * y[j]                       # unit weights, I_c[k] = sum_{i-j=k-2} a_i b_j
print("bilinear, sketch indexing  -> cross-correlation ('same'):",
      np.allclose(Ic, np.correlate(x, y, mode="same")))
print("bilinear, b numbered reversed -> convolution ('same'):   ",
      np.allclose(Ic, np.convolve(x, y[::-1], mode="same")))

# single-parameter symmetric junction, b and c grounded: same weights read along two projections
g = rng.uniform(0.1, 1.0, (N, N))
Ib = g.T @ x
Ic2 = np.zeros(N)
for i, j, k in triple:
    Ic2[k] += g[i, j] * x[i]
Gshear = np.zeros((N, N))
for i, j, k in triple:
    Gshear[k, i] = g[i, j]
print("c read-out = MVM with sheared copy of the same matrix:", np.allclose(Ic2, Gshear @ x))

# ---------- 4. figure: tri-grid redrawn as a square crossbar with diagonal wires ----------
fig, ax = plt.subplots(figsize=(5.6, 5.6))
cols = plt.cm.viridis(np.linspace(0.1, 0.9, N))
for i in range(N):
    ax.plot([i, i], [-0.6, N - 0.4], color="crimson", lw=1.2)
    ax.text(i, N - 0.25, f"$a_{i}$", ha="center", color="crimson")
for j in range(N):
    ax.plot([-0.6, N - 0.4], [j, j], color="goldenrod", lw=1.2)
    ax.text(N - 0.3, j, f"$b_{j}$", va="center", color="goldenrod")
for k in range(N):
    pts = sorted((i, j) for i, j, kk in triple if kk == k)
    (i0, j0), (i1, j1) = pts[0], pts[-1]
    ax.plot([i0 - 0.45, i1 + 0.45], [j0 - 0.45, j1 + 0.45], color=cols[k], lw=2.2)
    ax.text(i0 - 0.62, j0 - 0.72, f"$c_{k}$", color=cols[k], ha="center")
for i in range(N):
    for j in range(N):
        on = 0 <= kof(i, j) < N
        ax.plot(i, j, "o", ms=9, mfc="k" if on else "w", mec="k")
ax.set_title("Tri-grid sheared to a square crossbar:\n$c_k$ wires run along the diagonals $i-j=k-2$\n"
             "(filled = triple point, open = a–b crossing only)", fontsize=10)
ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout(); fig.savefig("trigrid_sheared.png", dpi=160)
print("saved trigrid_sheared.png")
