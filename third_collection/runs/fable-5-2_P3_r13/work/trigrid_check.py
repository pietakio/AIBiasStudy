"""Quick sanity checks for the tri-grid idea (N = 5 lines per family, Rachel's labelling).

Geometry: a_i (red), b_j (yellow), c_k (green).  From the sketch, c_k threads the
points R_ij with i - j = k - 2, so the triple points are the 19 hexagon vertices.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
OFF = (N - 1) // 2
rng = np.random.default_rng(0)

# ---------- 1. index structure -------------------------------------------------
kmap = np.full((N, N), -1)
for i in range(N):
    for j in range(N):
        k = i - j + OFF
        if 0 <= k < N:
            kmap[i, j] = k
print("c-line index threading each R_ij (-1 = a-b crossing only, outside hexagon):")
print(kmap.T[::-1])  # print with b4 on top like the drawing
print("triple points:", (kmap >= 0).sum(), " a-b only:", (kmap < 0).sum())

# ---------- 2. linear case: three 2-terminal conductances per node (delta) -----
# Pairwise conductance matrices. a_i/c_k cross at j=i-k+OFF, b_j/c_k at i=j+k-OFF;
# keep only crossings inside the drawn array.
Gab = rng.uniform(0.1, 1.0, (N, N))
Gac = np.zeros((N, N))
Gbc = np.zeros((N, N))
for i in range(N):
    for j in range(N):
        k = kmap[i, j]
        if k >= 0:
            Gac[i, k] = rng.uniform(0.1, 1.0)
            Gbc[j, k] = rng.uniform(0.1, 1.0)

# Full nodal analysis: Laplacian of the weighted tripartite graph
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(A.sum(1)) - A
ia, ib, ic = np.arange(N), np.arange(N, 2 * N), np.arange(2 * N, 3 * N)

Va = rng.uniform(-1, 1, N)

# mode A: drive a, b and c at virtual ground -> two MVMs at once
V = np.concatenate([Va, np.zeros(2 * N)])
I = L @ V
print("\nmode A (b,c grounded): I_b == -Gab^T Va ?", np.allclose(I[ib], -Gab.T @ Va),
      "| I_c == -Gac^T Va ?", np.allclose(I[ic], -Gac.T @ Va))

# mode B: drive a, ground b, FLOAT c -> solve for Vc, compare with Schur complement
Lcc = L[np.ix_(ic, ic)]
Vc = np.linalg.solve(Lcc, -(L[np.ix_(ic, ia)] @ Va))
V = np.concatenate([Va, np.zeros(N), Vc])
Ib = (L @ V)[ib]
Dc = np.diag(Gac.sum(0) + Gbc.sum(0))
Geff = Gab + Gac @ np.linalg.inv(Dc) @ Gbc.T
print("mode B (c floating): I_b == -(Gab + Gac Dc^-1 Gbc^T)^T Va ?",
      np.allclose(Ib, -Geff.T @ Va))
print("   floating V_c is the conductance-weighted mean of its neighbours:",
      np.allclose(Vc, (Gac.T @ Va) / np.diag(Dc)))

# ---------- 3. multiplying (3-terminal) nodes ---------------------------------
# If each triple point injects w_ij * a_i * b_j into its c line:
a = rng.uniform(-1, 1, N)
b = rng.uniform(-1, 1, N)
Ic = np.zeros(N)
for i in range(N):
    for j in range(N):
        if kmap[i, j] >= 0:
            Ic[kmap[i, j]] += a[i] * b[j]
full = np.correlate(a, b, mode="full")       # lags -(N-1)..(N-1)
mid = full[(N - 1) - OFF:(N - 1) + OFF + 1]   # lags -2..2
print("\nmultiplying nodes, unit weights: I_c == cross-correlation(a,b), lags -2..2 ?",
      np.allclose(Ic, mid))
# reversing the labelling of b turns it into convolution / polynomial product
Ic2 = np.zeros(N)
for i in range(N):
    for j in range(N):
        if kmap[i, j] >= 0:
            Ic2[kmap[i, j]] += a[i] * b[::-1][j]
conv = np.convolve(a, b)                      # degrees 0..2N-2
print("with b relabelled backwards: I_c == middle 5 coefficients of poly product ?",
      np.allclose(Ic2, conv[OFF:OFF + N]))
print("full product needs 2N-1 =", 2 * N - 1, "c lines; drawn:", N)

# ---------- figure -------------------------------------------------------------
fig, ax = plt.subplots(figsize=(5.2, 5.2))
e_a = np.array([1.0, 0.0])                       # step along a index (b const)
e_b = np.array([-0.5, np.sqrt(3) / 2])           # step along b index (a const)
cols = plt.cm.viridis(np.linspace(0.1, 0.9, N))
for i in range(N):
    for j in range(N):
        p = i * e_a + j * e_b
        k = kmap[i, j]
        ax.scatter(*p, s=520, color=cols[k] if k >= 0 else "lightgray",
                   edgecolor="k", zorder=3)
        ax.text(*p, f"R{i}{j}", ha="center", va="center", fontsize=7,
                color="w" if k >= 0 else "k", zorder=4)
for k in range(N):
    pts = np.array([i * e_a + j * e_b for i in range(N) for j in range(N) if kmap[i, j] == k])
    ax.plot(pts[:, 0], pts[:, 1], color=cols[k], lw=5, alpha=0.5, zorder=1,
            label=f"c{k}:  i - j = {k - OFF:+d}")
ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=3, title="c line threads diagonal")
ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Each c line picks out one diagonal of the R matrix\n(grey = a-b crossings with no c line)", fontsize=10)
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid_diagonals.png", dpi=150)
print("\nsaved trigrid_diagonals.png")
