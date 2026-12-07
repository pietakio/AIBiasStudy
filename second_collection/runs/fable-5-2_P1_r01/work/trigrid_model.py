"""Tri-grid memristor array: geometry + linear nodal analysis.

Three wire families A, B, C at 0/60/120 degrees over an N x N parallelogram.
Lattice coordinates (u, v):  A_i is the line u = i,  B_j is v = j,
C_k is u + v = k + s, where s is the registration offset:
    s = 0    -> all three wires meet at common points ("triple-point")
    s = 1/2  -> wires only cross pairwise ("kagome")
"""
import itertools
import numpy as np
import networkx as nx
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)


def crossings(N, s):
    """Return index lists of AB, AC, BC crossings inside the parallelogram."""
    lo, hi = -0.5, N - 0.5
    ks = range(-1, 2 * N)
    AB = [(i, j) for i in range(N) for j in range(N)]
    AC = [(i, k) for i in range(N) for k in ks if lo < k + s - i < hi]
    BC = [(j, k) for j in range(N) for k in ks if lo < k + s - j < hi]
    used_k = sorted({k for _, k in AC} | {k for _, k in BC})
    return AB, AC, BC, used_k


def build(N, s=0.5):
    AB, AC, BC, used_k = crossings(N, s)
    kidx = {k: n for n, k in enumerate(used_k)}
    NC = len(used_k)
    G_AB = np.zeros((N, N)); G_AC = np.zeros((N, NC)); G_BC = np.zeros((N, NC))
    for i, j in AB: G_AB[i, j] = rng.uniform(0.1, 1.0)
    for i, k in AC: G_AC[i, kidx[k]] = rng.uniform(0.1, 1.0)
    for j, k in BC: G_BC[j, kidx[k]] = rng.uniform(0.1, 1.0)
    return G_AB, G_AC, G_BC


def laplacian(G_AB, G_AC, G_BC):
    NA, NB = G_AB.shape; NC = G_AC.shape[1]
    W = np.zeros((NA + NB + NC,) * 2)
    a, b, c = slice(0, NA), slice(NA, NA + NB), slice(NA + NB, None)
    W[a, b] = G_AB; W[a, c] = G_AC; W[b, c] = G_BC
    W = W + W.T
    return np.diag(W.sum(1)) - W, W, (a, b, c)


def response(L, driven, floating):
    """Kron reduction: current injected at driven nodes = K @ V_driven."""
    Lss = L[np.ix_(driven, driven)]; Lsf = L[np.ix_(driven, floating)]
    Lff = L[np.ix_(floating, floating)]
    return Lss - Lsf @ np.linalg.solve(Lff, Lsf.T)


N = 6
G_AB, G_AC, G_BC = build(N, 0.5)
NC = G_AC.shape[1]
L, W, (a, b, c) = laplacian(G_AB, G_AC, G_BC)
idx = np.arange(L.shape[0]); A, B, C = idx[a], idx[b], idx[c]

print(f"--- geometry, N={N}, kagome registration ---")
print("wires A,B,C:", N, N, NC, " devices AB,AC,BC:",
      *(int((g > 0).sum()) for g in (G_AB, G_AC, G_BC)))
print("G_AC sparsity pattern (rows = A_i, cols = C_k):")
print((G_AC > 0).astype(int))
g = nx.from_numpy_array(W)
print("bipartite?", nx.is_bipartite(g), " triangles:", sum(nx.triangles(g).values()) // 3)
g2 = nx.from_numpy_array(np.block([[np.zeros((N, N)), G_AB], [G_AB.T, np.zeros((N, N))]]))
print("2-layer crossbar: bipartite?", nx.is_bipartite(g2),
      " triangles:", sum(nx.triangles(g2).values()) // 3)

print("\n--- mode 1: drive A, virtual-ground B and C ---")
vA = rng.normal(size=N)
V = np.zeros(L.shape[0]); V[A] = vA
I = L @ V                       # current injected at each node
print("I_B == G_AB^T vA:", np.allclose(-I[B], G_AB.T @ vA),
      "  I_C == G_AC^T vA:", np.allclose(-I[C], G_AC.T @ vA))

print("\n--- mode 2: drive A, float B, virtual-ground C ---")
K = response(L, np.r_[A, C], B)
I_C = -(K @ np.r_[vA, np.zeros(NC)])[N:]
D_B = np.diag(G_AB.sum(0) + G_BC.sum(1))
M_eff = G_AC.T + G_BC.T @ np.linalg.inv(D_B) @ G_AB.T
print("I_C == (G_AC^T + G_BC^T D_B^-1 G_AB^T) vA:", np.allclose(I_C, M_eff @ vA))
print("rank of skip term, relay term:", np.linalg.matrix_rank(G_AC.T),
      np.linalg.matrix_rank(G_BC.T @ np.linalg.inv(D_B) @ G_AB.T))

print("\n--- mode 3: drive A, float B and C ---")
F = np.r_[B, C]
Lff = L[np.ix_(F, F)]
vF = np.linalg.solve(Lff, -L[np.ix_(F, A)] @ vA)
D = np.diag(np.diag(Lff)); P = np.linalg.inv(D) @ (D - Lff)   # B<->C hopping
src = np.linalg.inv(D) @ (-L[np.ix_(F, A)] @ vA)
acc, term, n = np.zeros_like(src), src.copy(), 0
while np.abs(term).max() > 1e-12:
    acc += term; term = P @ term; n += 1
print("L_FF diagonal?", np.allclose(Lff, D), " spectral radius of hop matrix:",
      round(float(np.abs(np.linalg.eigvals(P)).max()), 3))
print(f"Neumann series over B<->C bounces matches direct solve: {np.allclose(acc, vF)} ({n} terms)")
Lbb = L[np.ix_(B, B)]
print("for comparison, 1 floating layer: L_BB diagonal?", np.allclose(Lbb, np.diag(np.diag(Lbb))))

print("\n--- emulation by an ordinary 2-layer crossbar with row n tied to column n ---")
n = L.shape[0]
Gx = np.triu(W)                       # one device per edge in an n x n crossbar
Lx = np.zeros((2 * n, 2 * n))         # nodes: rows 0..n-1, cols n..2n-1
Wx = np.zeros((2 * n, 2 * n)); Wx[:n, n:] = Gx; Wx = Wx + Wx.T
g_tie = 1e9                           # the short between row n and column n
for m in range(n): Wx[m, n + m] += g_tie; Wx[n + m, m] += g_tie
Lx = np.diag(Wx.sum(1)) - Wx
drv = np.r_[A, C]
K3 = response(L, drv, B)
Kx_full = response(Lx, np.r_[drv, drv + n], np.r_[B, B + n])
h = len(drv)                          # row terminal + column terminal carry the node current together
Kx = Kx_full[:h, :h] + Kx_full[:h, h:] + Kx_full[h:, :h] + Kx_full[h:, h:]
print("max |K_trigrid - K_tied_crossbar| / max|K|:",
      f"{np.abs(K3 - Kx).max() / np.abs(K3).max():.1e}")
print(f"devices used: tri-grid {int((W > 0).sum() // 2)}, tied crossbar footprint {n}x{n} = {n * n} sites")

print("\n--- triple-point registration with a *multiplying* junction ---")
x, y = rng.normal(size=N), rng.normal(size=N)
I_k = np.zeros(2 * N - 1)
for i, j in itertools.product(range(N), range(N)):
    I_k[i + j] += x[i] * y[j]         # junction (i,j) sits on C wire k = i + j
print("C-wire currents == convolution of the two inputs:", np.allclose(I_k, np.convolve(x, y)))

# ---------------- figure: the two registrations ----------------
e1, e2 = np.array([1.0, 0.0]), np.array([0.5, np.sqrt(3) / 2])
xy = lambda u, v: u * e1 + v * e2
fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
n = 5
for ax, s, title in zip(axes, (0.0, 0.5),
                        ("Triple-point registration (C offset 0)\nall three wires meet at each site",
                         "Kagome registration (C offset 1/2)\nwires cross only in pairs")):
    lo, hi = -0.5, n - 0.5
    for i in range(n):
        p, q = xy(i, lo), xy(i, hi); ax.plot([p[0], q[0]], [p[1], q[1]], color="tab:blue", lw=2)
        p, q = xy(lo, i), xy(hi, i); ax.plot([p[0], q[0]], [p[1], q[1]], color="tab:red", lw=2)
    AB, AC, BC, used_k = crossings(n, s)
    for k in used_k:
        t = k + s
        u0, u1 = max(lo, t - hi), min(hi, t - lo)
        p, q = xy(u0, t - u0), xy(u1, t - u1)
        ax.plot([p[0], q[0]], [p[1], q[1]], color="tab:green", lw=2)
    pts = np.array([xy(i, j) for i, j in AB]); ax.scatter(*pts.T, c="purple", s=45, zorder=3, label="A-B")
    pts = np.array([xy(i, k + s - i) for i, k in AC]); ax.scatter(*pts.T, c="teal", s=45, marker="s", zorder=3, label="A-C")
    pts = np.array([xy(k + s - j, j) for j, k in BC]); ax.scatter(*pts.T, c="saddlebrown", s=45, marker="^", zorder=3, label="B-C")
    ax.set_title(title, fontsize=10); ax.set_aspect("equal"); ax.axis("off")
    ax.legend(loc="upper left", fontsize=8, title="junctions")
fig.text(0.5, 0.02, "blue = A wires, red = B wires, green = C wires", ha="center", fontsize=9)
fig.savefig("/home/rachel/AIWork/work/trigrid_registrations.png", dpi=140, bbox_inches="tight")
