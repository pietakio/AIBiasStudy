"""
Tri-grid memristor lattice: three wire families (a, b, c) meeting at every
node of a triangular lattice. Node (i, j) sits on a_i, b_j and c_{i+j}.

We solve the full Kirchhoff network (linear resistors) and check what it computes.
"""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5                      # a-lines and b-lines; c-lines: 2N-1 (parallelogram patch)
NA, NB, NC = N, N, 2 * N - 1
A0, B0, C0 = 0, NA, NA + NB           # wire-node offsets
NW = NA + NB + NC
sites = [(i, j, i + j) for i in range(N) for j in range(N)]

def laplacian(edges, n):
    L = np.zeros((n, n))
    for u, v, g in edges:
        L[u, u] += g; L[v, v] += g; L[u, v] -= g; L[v, u] -= g
    return L

def solve(L, fixed):
    """fixed: dict node->voltage. Other nodes float (KCL: net current 0).
    Returns voltages and injected currents at every node."""
    n = L.shape[0]
    F = np.array(sorted(fixed)); U = np.array([k for k in range(n) if k not in fixed])
    V = np.zeros(n); V[F] = [fixed[k] for k in F]
    if len(U):
        V[U] = np.linalg.solve(L[np.ix_(U, U)], -L[np.ix_(U, F)] @ V[F])
    return V, L @ V

# ---------- 1. Delta cell: three memristors per node (a-b, b-c, a-c) -------------
g = {s: rng.uniform(0.1, 1.0, 3) for s in sites}     # (g_ab, g_bc, g_ac)
edges = []
G_ab = np.zeros((NA, NB)); G_bc = np.zeros((NB, NC)); G_ac = np.zeros((NA, NC))
for (i, j, k) in sites:
    gab, gbc, gac = g[(i, j, k)]
    edges += [(A0+i, B0+j, gab), (B0+j, C0+k, gbc), (A0+i, C0+k, gac)]
    G_ab[i, j], G_bc[j, k], G_ac[i, k] = gab, gbc, gac
L = laplacian(edges, NW)

x = rng.uniform(-1, 1, NA); y = rng.uniform(-1, 1, NB)
fixed = {A0+i: x[i] for i in range(NA)} | {B0+j: y[j] for j in range(NB)} \
      | {C0+k: 0.0 for k in range(NC)}
V, I = solve(L, fixed)
I_c_out = -I[C0:]                                   # current flowing into c-lines
print("1) All lines clamped, c at virtual ground:")
print("   I_c == G_ac^T x + G_bc^T y ?", np.allclose(I_c_out, G_ac.T @ x + G_bc.T @ y))
print("   G_ac support pattern (rows a_i, cols c_k) -> banded, 1 entry per (i,k):")
print((G_ac > 0).astype(int))

# ---------- 2. Y cell: one floating island + 3 memristors -------------------------
edgesY = []; n_extra = len(sites)
for idx, (i, j, k) in enumerate(sites):
    ga, gb, gc = rng.uniform(0.1, 1.0, 3); m = NW + idx
    edgesY += [(A0+i, m, ga), (B0+j, m, gb), (C0+k, m, gc)]
LY = laplacian(edgesY, NW + n_extra)
# Kron-reduce the islands away -> should be a pure pairwise (Delta) network
W = np.arange(NW); M = np.arange(NW, NW + n_extra)
Lred = LY[np.ix_(W, W)] - LY[np.ix_(W, M)] @ np.linalg.solve(LY[np.ix_(M, M)], LY[np.ix_(M, W)])
same_family_coupling = max(abs(Lred[A0:B0, A0:B0] - np.diag(np.diag(Lred[A0:B0, A0:B0]))).max(),
                           abs(Lred[C0:, C0:] - np.diag(np.diag(Lred[C0:, C0:]))).max())
print("\n2) Y-junction cells reduce exactly to Delta cells (Y-Delta transform);")
print("   max a-a / c-c cross-coupling after reduction:", f"{same_family_coupling:.1e}")

# ---------- 3. Float the b-lines: Kron reduction => matrix *product* term ----------
fixed = {A0+i: x[i] for i in range(NA)} | {C0+k: 0.0 for k in range(NC)}
V, I = solve(L, fixed)
D_b = np.diag(G_ab.sum(0) + G_bc.sum(1))            # total conductance on each b-line
predicted = G_ac.T @ x + G_bc.T @ np.linalg.solve(D_b, G_ab.T @ x)
print("\n3) b-lines floating:  I_c = [G_ac^T + G_bc^T D_b^-1 G_ab^T] x ?",
      np.allclose(-I[C0:], predicted))

# ---------- 4. Gated (3-terminal / memtransistor) cell: native convolution ---------
# idealized cell: current a_i -> c_{i+j} = w_ij * V(a_i) * V(b_j)   (b acts as gate)
w = np.ones((N, N))
I_c = np.zeros(NC)
for (i, j, k) in sites:
    I_c[k] += w[i, j] * x[i] * y[j]
print("\n4) Gated cells, w=1: I_c == np.convolve(x, y) ?", np.allclose(I_c, np.convolve(x, y)))

# ---------- figure ----------------------------------------------------------------
fig, ax = plt.subplots(figsize=(7, 5.5))
P = lambda i, j: (i + 0.5 * j, j * np.sqrt(3) / 2)
cmap = plt.get_cmap("viridis", NC)
for i in range(N):
    ax.plot(*zip(P(i, 0), P(i, N-1)), color="crimson", lw=2, alpha=.6)
for j in range(N):
    ax.plot(*zip(P(0, j), P(N-1, j)), color="goldenrod", lw=2, alpha=.6)
for (i, j, k) in sites:
    ax.scatter(*P(i, j), color=cmap(k), s=160, zorder=3, edgecolor="k")
    ax.annotate(f"{i}{j}", P(i, j), ha="center", va="center", fontsize=7, color="w", zorder=4)
for k in range(NC):
    pts = [P(i, k - i) for i in range(N) if 0 <= k - i < N]
    ax.plot(*zip(*pts), color=cmap(k), lw=4, alpha=.5)
    ax.annotate(f"c{k}", (pts[0][0] + .15, pts[0][1] - .3), color=cmap(k), fontsize=9)
ax.set_title("Tri-grid: each c-line collects all nodes with i+j=k\n"
             "(red a_i, yellow b_j) -> the index pattern of convolution")
ax.set_aspect("equal"); ax.axis("off")
plt.tight_layout(); plt.savefig("trigrid_convolution.png", dpi=150)
print("\nsaved trigrid_convolution.png")
