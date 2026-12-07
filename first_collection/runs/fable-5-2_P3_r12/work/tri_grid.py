"""Tri-grid memristor lattice: geometry + three operating modes.

Labelling follows Rachel's sketch: R_ij sits where wire a_i crosses wire b_j.
The c-wire through that point has index k = i - j + 2 (if 0 <= k <= 4).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
OFF = 2
rng = np.random.default_rng(7)


def c_index(i, j):
    k = i - j + OFF
    return k if 0 <= k < N else None


pts = [(i, j, c_index(i, j)) for i in range(N) for j in range(N)]
triple = [(i, j, k) for i, j, k in pts if k is not None]
print(f"a-b crossings: {len(pts)},  triple points (a,b,c): {len(triple)}")

# ---- conductances: a 'delta' of three memristors at every triple point ----
Gab = rng.uniform(0.1, 1.0, (N, N))          # all 25 a-b crossings
Gac = np.zeros((N, N))
Gbc = np.zeros((N, N))
for i, j, k in triple:
    Gac[i, k] = rng.uniform(0.1, 1.0)
    Gbc[j, k] = rng.uniform(0.1, 1.0)
print("a-c pairs that meet:", int((Gac > 0).sum()), " b-c pairs that meet:", int((Gbc > 0).sum()))
print("sparsity pattern of G_ac (rows a_i, cols c_k):")
print((Gac > 0).astype(int))

# ---- full nodal analysis: weighted Laplacian of the tripartite graph ----
A = np.block([[np.zeros((N, N)), Gab, Gac],
              [Gab.T, np.zeros((N, N)), Gbc],
              [Gac.T, Gbc.T, np.zeros((N, N))]])
L = np.diag(A.sum(1)) - A
ia, ib, ic = np.arange(N), np.arange(N, 2 * N), np.arange(2 * N, 3 * N)


def solve(fixed, Vfixed, floating):
    """Voltages on 'fixed' wires given; 'floating' wires carry zero net current."""
    V = np.zeros(3 * N)
    V[fixed] = Vfixed
    if len(floating):
        V[floating] = np.linalg.solve(L[np.ix_(floating, floating)],
                                      -L[np.ix_(floating, fixed)] @ Vfixed)
    return V, L @ V          # I = current flowing from each source into its wire


Va = rng.uniform(-1, 1, N)

# Mode 1: drive a, hold b and c at virtual ground
fixed = np.concatenate([ia, ib, ic])
V, I = solve(fixed, np.concatenate([Va, np.zeros(2 * N)]), np.array([], int))
print("\nMode 1 (drive a; b, c at virtual ground)")
print("  I_b == Gab^T Va :", np.allclose(-I[ib], Gab.T @ Va))
print("  I_c == Gac^T Va :", np.allclose(-I[ic], Gac.T @ Va))

# Mode 2: drive a, ground c, let b float
fixed = np.concatenate([ia, ic])
V, I = solve(fixed, np.concatenate([Va, np.zeros(N)]), ib)
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
M_eff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("\nMode 2 (drive a; c grounded; b floating)")
print("  V_b == Db^-1 Gab^T Va (convex-ish average):", np.allclose(V[ib], np.linalg.inv(Db) @ Gab.T @ Va))
print("  I_c == (Gac^T + Gbc^T Db^-1 Gab^T) Va     :", np.allclose(-I[ic], M_eff @ Va))
print("  share of I_c carried by the two-hop a->b->c path:",
      np.round(np.linalg.norm(Gbc.T @ np.linalg.inv(Db) @ Gab.T @ Va) / np.linalg.norm(-I[ic]), 3))

# Mode 3: a three-terminal multiplicative device at each triple point.
# Channel between b_j and a_i, gated by c_k:  I = g * Vc[k] * (Vb[j] - Va[i]), a at virtual ground.
x = rng.uniform(0, 1, N)      # on the b wires
y = rng.uniform(0, 1, N)      # on the c wires (gates)
Ia = np.zeros(N)
Ib_corr = np.zeros(N)
for i, j, k in triple:
    Ia[i] += 1.0 * y[k] * x[j]          # read on a: inputs on b and c
    Ib_corr[j] += 1.0 * y[k] * x[i]     # read on b: inputs on a (x) and c (y)
print("\nMode 3 (gated three-terminal device, uniform weights)")
print("  read on a == np.convolve(x, y, 'same')        :", np.allclose(Ia, np.convolve(x, y, "same")))
print("  read on b == np.correlate(y, x, 'same')[::-1] :", np.allclose(Ib_corr, np.correlate(y, x, "same")[::-1]))

# polynomial-multiplication sanity check with integers
p, q = np.array([1, 2, 0, 3, 1]), np.array([2, 0, 1, 1, 4])
out = np.zeros(N)
for i, j, k in triple:
    out[i] += p[j] * q[k]
print("  middle 5 coefficients of p(x)*q(x):", out.astype(int), "| numpy:", np.convolve(p, q)[2:7])

# ---- picture of the index map ----
s3 = np.sqrt(3) / 2
pos = lambda i, j: (i - j / 2, j * s3)
fig, ax = plt.subplots(figsize=(9, 7.5))
ext = 1.3
for i in range(N):   # a wires (red)
    (x0, y0), (x1, y1) = pos(i, 0), pos(i, N - 1)
    d = np.array([x1 - x0, y1 - y0]) / (N - 1)
    ax.plot([x0 - ext * d[0], x1 + ext * d[0]], [y0 - ext * d[1], y1 + ext * d[1]], color="#e4572e", lw=2.5, zorder=1)
    ax.text(x1 + (ext + .25) * d[0], y1 + (ext + .25) * d[1], f"$V_{{a{i}}}$", color="#e4572e", ha="center", fontsize=12)
for j in range(N):   # b wires (gold)
    (x0, y0), (x1, y1) = pos(0, j), pos(N - 1, j)
    ax.plot([x0 - ext, x1 + ext], [y0, y1], color="#e0a800", lw=2.5, zorder=1)
    ax.text(x1 + ext + .3, y1, f"$V_{{b{j}}}$", color="#b58900", va="center", fontsize=12)
for k in range(N):   # c wires (green)
    m = [(i, j) for i, j, kk in triple if kk == k]
    (x0, y0), (x1, y1) = pos(*m[0]), pos(*m[-1])
    d = np.array([0.5, s3])
    ax.plot([x0 - ext * d[0], x1 + ext * d[0]], [y0 - ext * d[1], y1 + ext * d[1]], color="#2a9d4a", lw=2.5, zorder=1)
    ax.text(x0 - (ext + .3) * d[0], y0 - (ext + .3) * d[1], f"$V_{{c{k}}}$", color="#2a9d4a", ha="center", fontsize=12)
for i, j, k in pts:
    px, py = pos(i, j)
    if k is None:
        ax.scatter(px, py, s=330, color="white", edgecolor="#888", zorder=3)
        ax.text(px, py, f"{i}{j}", ha="center", va="center", fontsize=8, color="#555", zorder=4)
    else:
        ax.scatter(px, py, s=520, color="#3d3a5c", zorder=3)
        ax.text(px, py, f"{i}{j}|{k}", ha="center", va="center", fontsize=7.5, color="white", zorder=4)
ax.set_title("Tri-grid index map: dark = triple point  'ij|k'  with  k = i - j + 2\n"
             "white = a-b crossing only (no c wire)", fontsize=12)
ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout()
fig.savefig("tri_grid_index_map.png", dpi=130)
print("\nsaved tri_grid_index_map.png")
