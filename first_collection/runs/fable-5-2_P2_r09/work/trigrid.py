"""Tri-grid (three wire families on a triangular lattice) -- structural and circuit checks.

Indexing follows the sketch: a_i (red), b_j (horizontal), c_k (green), N = 5 per family.
Lattice site (i, j) = i*(1,0) + j*(-1/2, sqrt(3)/2)  -> crossing of a_i and b_j.
"""
import itertools
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
rng = np.random.default_rng(0)
e1 = np.array([1.0, 0.0])
e2 = np.array([-0.5, np.sqrt(3) / 2])
off = (N - 1) // 2                       # c_k passes through sites with i - j = k - off

# ---------------------------------------------------------------- 1. incidence
sites = [(i, j, i - j + off) for i in range(N) for j in range(N) if 0 <= i - j + off < N]
ab_only = [(i, j) for i in range(N) for j in range(N) if not 0 <= i - j + off < N]
print(f"triple points: {len(sites)}   a-b crossings with no c wire: {len(ab_only)} {ab_only}")
print("distinct (a,b) pairs:", len({(i, j) for i, j, k in sites}),
      " (b,c) pairs:", len({(j, k) for i, j, k in sites}),
      " (a,c) pairs:", len({(i, k) for i, j, k in sites}))

# ---------------------------------------------------------------- 2. linear network
# General linear site = delta of three conductances (a-b, b-c, a-c). Nodes = wires.
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in sites:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)

# Full nodal (Laplacian) matrix, node order [a | b | c]
W = np.block([[np.zeros((N, N)), Gab, Gac],
              [Gab.T, np.zeros((N, N)), Gbc],
              [Gac.T, Gbc.T, np.zeros((N, N))]])
L = np.diag(W.sum(1)) - W
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
Va = rng.uniform(-1, 1, N)

# (i) a driven, b and c at virtual ground: current INTO each grounded wire
V = np.concatenate([Va, np.zeros(2 * N)])
Iinj = L @ V                               # current injected by sources at each node
print("\n[all clamped]  I_b == Gab^T Va :", np.allclose(-Iinj[B], Gab.T @ Va),
      "  I_c == Gac^T Va :", np.allclose(-Iinj[C], Gac.T @ Va),
      "  (Gbc carries no current)")

# (ii) a driven, c grounded, b FLOATING -> solve KCL for V_b, compare with Kron reduction
Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)
V = np.concatenate([Va, Vb, np.zeros(N)])
Ic_nodal = -(L @ V)[C]
D = np.diag(Gab.sum(0) + Gbc.sum(1))       # total conductance hanging on each b wire
Geff = Gac + Gab @ np.linalg.inv(D) @ Gbc  # Schur complement / Kron reduction
P = np.linalg.inv(D) @ np.hstack([Gab.T, Gbc])   # b <- [a | c] weights
print("[b floating]   I_c == (Gac + Gab D^-1 Gbc)^T Va :", np.allclose(Ic_nodal, Geff.T @ Va))
print("               V_b = P [Va; Vc], rows of P sum to", np.round(P.sum(1), 12),
      " min entry", P.min().round(3))

# ---------------------------------------------------------------- 3. gated (3-terminal) sites
# Channel between a_i and b_j with conductance g_ij * Vc[k], k = i - j + off.
Vc = rng.uniform(0, 1, N)
g = np.zeros((N, N))
for i, j, k in sites:
    g[i, j] = 1.0
Ib = np.array([sum(g[i, j] * Va[i] * Vc[k] for i, jj, k in sites if jj == j) for j in range(N)])
xc = np.correlate(Va, Vc, mode="full")     # xc[m] = sum_n Va[n + m-(N-1)] Vc[n]
ref = np.array([xc[(j - off) + (N - 1)] for j in range(N)])
print("\n[gated, g=1]   I_b[j] == cross-correlation(Va, Vc) at lag (j - off):", np.allclose(Ib, ref))
M = np.array([[g[i, j] * Vc[i - j + off] if 0 <= i - j + off < N else 0 for i in range(N)]
              for j in range(N)])
print("               I_b == M(Vc) Va with M = g o Toeplitz(Vc):", np.allclose(Ib, M @ Va))

# ---------------------------------------------------------------- figure
fig, ax = plt.subplots(figsize=(8.5, 7.5))
ext = 1.6
col = dict(a="#d62728", b="#c9a400", c="#2ca02c")
for i in range(N):                         # a_i : fixed i, runs along e2
    p, q = i * e1 + (-ext) * e2, i * e1 + (N - 1 + ext) * e2
    ax.plot(*zip(p, q), color=col["a"], lw=2, zorder=1); ax.text(*(q + [-0.1, 0.12]), f"$a_{i}$", color=col["a"], fontsize=13)
for j in range(N):                         # b_j : fixed j, runs along e1
    p, q = (-ext) * e1 + j * e2, (N - 1 + ext) * e1 + j * e2
    ax.plot(*zip(p, q), color=col["b"], lw=2, zorder=1); ax.text(*(q + [0.08, -0.05]), f"$b_{j}$", color=col["b"], fontsize=13)
for k in range(N):                         # c_k : i - j = k - off, runs along e1 + e2
    d = k - off
    t0, t1 = max(0, -d) - ext, min(N - 1, N - 1 - d) + ext
    p, q = (t0 + d) * e1 + t0 * e2, (t1 + d) * e1 + t1 * e2
    ax.plot(*zip(p, q), color=col["c"], lw=2, zorder=1); ax.text(*(p + [-0.22, -0.22]), f"$c_{k}$", color=col["c"], fontsize=13)
for i, j, k in sites:
    x, y = i * e1 + j * e2
    ax.plot(x, y, "o", color="k", ms=5, zorder=3)
    ax.text(x + 0.07, y + 0.07, f"{i}{j}{k}", fontsize=9, zorder=4,
            bbox=dict(fc="white", ec="none", alpha=0.75, pad=0.5))
for i, j in ab_only:
    x, y = i * e1 + j * e2
    ax.plot(x, y, "o", mfc="white", mec="k", ms=6, zorder=3)
    ax.text(x + 0.07, y + 0.07, f"{i}{j}", fontsize=9, color="0.4")
ax.set_title("Tri-grid incidence: filled = triple point (i j k), k = i - j + 2;  open = a-b crossing only", fontsize=10.5)
ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout(); fig.savefig("trigrid_incidence.png", dpi=140)
print("\nsaved trigrid_incidence.png")
