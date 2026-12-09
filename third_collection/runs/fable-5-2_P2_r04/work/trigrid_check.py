"""Numerical checks for a three-family (a, b, c) triangular crossbar.

Indexing follows the sketch: R_ij is the crossing of a_i and b_j, and the
c-line through that point is c_k with k = i - j + (N-1)/2.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
OFF = (N - 1) // 2
rng = np.random.default_rng(0)

# ---------- 1. geometry / counting ----------
triple = [(i, j, i - j + OFF) for i in range(N) for j in range(N)
          if 0 <= i - j + OFF < N]
print(f"wires: {3*N}")
print(f"a-b crossings: {N*N}, of which triple points: {len(triple)}, "
      f"pair-only: {N*N - len(triple)}")
print("devices per wire (a-b devices on each a-line):",
      [sum(1 for t in triple if t[0] == i) for i in range(N)])

# ---------- 2. linear two-terminal devices, delta at each triple point ----------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gca = np.zeros((N, N))
for i, j, k in triple:
    Gab[i, j], Gbc[j, k], Gca[k, i] = rng.uniform(0.1, 1.0, 3)

# nodal admittance matrix of the 15-terminal network, ordering [a, b, c]
A = np.block([[np.zeros((N, N)), Gab, Gca.T],
              [Gab.T, np.zeros((N, N)), Gbc],
              [Gca, Gbc.T, np.zeros((N, N))]])
Y = np.diag(A.sum(1)) - A
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)

Va = rng.normal(size=N)

# (i) drive a, hold b and c at virtual ground: two MVMs from one input
V = np.zeros(3 * N); V[a] = Va
I = Y @ V
print("\n(i) b,c grounded:  I_b == -Gab^T Va :", np.allclose(I[b], -Gab.T @ Va),
      "|  I_c == -Gca Va :", np.allclose(I[c], -Gca @ Va))

# (ii) drive a, ground c, FLOAT b  -> Schur complement / Kron reduction
Db = np.diag(Y[b, b].diagonal())
Vb = np.linalg.solve(Y[b, b], -Y[b, a] @ Va)          # I_b = 0, V_c = 0
V = np.zeros(3 * N); V[a] = Va; V[b] = Vb
I = Y @ V
G_eff = Gca + Gbc.T @ np.linalg.inv(Db) @ Gab.T        # direct + two-hop path
print("(ii) b floating:   I_c == -(Gca + Gbc^T Db^-1 Gab^T) Va :",
      np.allclose(I[c], -G_eff @ Va))
P = np.linalg.inv(Db) @ np.hstack([Gab.T, Gbc])
print("     V_b is a convex combination of driven voltages; row sums of P:",
      np.round(P.sum(1), 12))
print("     rank(direct term) =", np.linalg.matrix_rank(Gca),
      "| rank(two-hop term) =", np.linalg.matrix_rank(Gbc.T @ np.linalg.inv(Db) @ Gab.T))

# (iii) the same network is reproduced by an ordinary 2-layer crossbar when
#       nothing floats: [b;c] outputs from a inputs is a plain N x 2N array
print("(iii) no floating layer -> equivalent to a", f"{N}x{2*N}", "bipartite crossbar")

# ---------- 3. three-terminal multiplicative device at each triple point ----------
# I(c_k) = sum_{i-j = k-OFF} w_ij a_i b_j
x = rng.normal(size=N); y = rng.normal(size=N)
W = np.ones((N, N))
Ic = np.zeros(N)
for i, j, k in triple:
    Ic[k] += W[i, j] * x[i] * y[j]
full = np.correlate(x, y, mode="full")                 # lags -(N-1)..(N-1)
central = full[(N - 1) - OFF:(N - 1) + OFF + 1]
print("\n(iv) multiplicative 3-terminal cells, unit weights:")
print("     c-line currents == central lags of cross-correlation(a, b):",
      np.allclose(Ic, central))
print("     centre line c_%d == inner product <a,b>:" % OFF, np.isclose(Ic[OFF], x @ y))
print(f"     lags covered: {N} of {2*N-1}; all lags need {2*N-1} c-lines")
print(f"     independent weights: {len(triple)} (planar) vs {N**3} for a full rank-3 tensor")

# ---------- 4. figure: triple-point lattice vs. offset (kagome) lattice ----------
def xy(u, v):
    return u - v / 2.0, v * np.sqrt(3) / 2.0

fig, axes = plt.subplots(1, 2, figsize=(13, 6.2))
for ax, delta, title in [
    (axes[0], 0.0, "Coincident lattice: 19 three-wire junctions\n(three-terminal cell, or Y / $\\Delta$ of two-terminal cells)"),
    (axes[1], 0.5, "c-family offset by half a pitch (kagome):\nevery junction is an ordinary two-wire cross-point"),
]:
    lo, hi = -1.6, N + 0.6
    for i in range(N):
        p, q = xy(i, lo), xy(i, hi)
        ax.plot([p[0], q[0]], [p[1], q[1]], color="#d62728", lw=1.6, zorder=1)
        ax.text(*xy(i, hi + 0.25), f"$a_{i}$", color="#d62728", ha="center", fontsize=11)
    for j in range(N):
        p, q = xy(lo + j / 2 - 1, j), xy(hi + j / 2 + 1, j)
        ax.plot([p[0], q[0]], [p[1], q[1]], color="#c9a400", lw=1.6, zorder=1)
        ax.text(q[0] + 0.15, q[1], f"$b_{j}$", color="#8a7000", va="center", fontsize=11)
    for k in range(N):
        s = k - OFF + delta                       # u - v = s
        p, q = xy(lo + s, lo), xy(hi + s, hi)
        ax.plot([p[0], q[0]], [p[1], q[1]], color="#2ca02c", lw=1.6, zorder=1)
        ax.text(p[0] - 0.12, p[1] - 0.22, f"$c_{k}$", color="#2ca02c", ha="center", fontsize=11)
    if delta == 0.0:
        for i in range(N):
            for j in range(N):
                k = i - j + OFF
                px, py = xy(i, j)
                if 0 <= k < N:
                    ax.scatter(px, py, s=70, color="k", zorder=3)
                    ax.text(px + 0.09, py + 0.09, f"{i}{j}", fontsize=8, zorder=4)
                else:
                    ax.scatter(px, py, s=45, facecolor="w", edgecolor="k", zorder=3)
    else:
        for i in range(N):
            for j in range(N):
                ax.scatter(*xy(i, j), s=32, color="#8c564b", zorder=3)          # a-b
        for i in range(N):
            for k in range(N):
                ax.scatter(*xy(i, i - (k - OFF + delta)), s=32, color="#1f77b4", zorder=3)  # a-c
        for j in range(N):
            for k in range(N):
                ax.scatter(*xy(j + (k - OFF + delta), j), s=32, color="#7f7f7f", zorder=3)  # b-c
        ax.scatter([], [], s=32, color="#8c564b", label="a-b cross-point")
        ax.scatter([], [], s=32, color="#1f77b4", label="a-c cross-point")
        ax.scatter([], [], s=32, color="#7f7f7f", label="b-c cross-point")
        ax.legend(loc="lower right", fontsize=9, framealpha=0.95)
    ax.set_title(title, fontsize=11)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-4.2, 6.6); ax.set_ylim(-2.0, 5.4)
fig.tight_layout()
fig.savefig("trigrid_geometry.png", dpi=160)
print("\nsaved trigrid_geometry.png")
