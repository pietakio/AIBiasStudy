"""
Tri-grid (three-wire-family triangular crossbar) — property exploration.

Three wire families:
  a-lines: index i   (driven inputs, Rachel's pink/black from top-left)
  b-lines: index j   (readout at virtual ground, yellow)
  c-lines: index k   (second input / program / gate lines, green)
Concurrency constraint at a triple-junction node: k = i + j  (one convention
of i+j+k=const; any affine relabeling is equivalent).

We test three node models:
  MODEL DELTA: at each node, pairwise memristors a-b, c-b (delta legs into b).
  MODEL STAR : one floating center per node, three memristors to a, b, c.
  MODEL MESH : wires fused at nodes, resistors in wire SEGMENTS (Rachel's
               drawing reading #2) -> triangular resistive lattice (Laplace).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 8  # lines per family

# ----------------------------------------------------------------------
# TEST 1 — DELTA model, fused one-shot operation  I_b = A V_a + C V_c
# ----------------------------------------------------------------------
# devices g_ab(i,j) and g_cb(i,j) at node (i,j); node also lies on c-line k=i+j
g_ab = rng.uniform(0.1, 1.0, (N, N))
g_cb = rng.uniform(0.1, 1.0, (N, N))
Va = rng.normal(size=N)
Nc = 2 * N - 1                      # c-lines needed to cover the rhombus
Vc = rng.normal(size=Nc)

# circuit: b at virtual ground, so I_bj = sum_i [g_ab(i,j) Va_i + g_cb(i,j) Vc_{i+j}]
I_b = np.zeros(N)
for j in range(N):
    for i in range(N):
        I_b[j] += g_ab[i, j] * Va[i] + g_cb[i, j] * Vc[i + j]

# matrix form: A_{ji} = g_ab(i,j);  C_{jk} = g_cb(k-j, j) -- a "shifted" matrix
A = g_ab.T
C = np.zeros((N, Nc))
for j in range(N):
    for k in range(Nc):
        i = k - j
        if 0 <= i < N:
            C[j, k] = g_cb[i, j]
I_b_matrix = A @ Va + C @ Vc
print("TEST 1 (delta, fused two-input op): I_b = A Va + C Vc")
print("   max |circuit - matrix| =", np.max(np.abs(I_b - I_b_matrix)))
print("   C has banded/shift structure tied to A's device locations\n")

# ----------------------------------------------------------------------
# TEST 2 — geometric weight sharing: program ONE value per c-line
#          -> a->b map is forced Hankel -> native convolution
# ----------------------------------------------------------------------
h = rng.uniform(0.05, 1.0, Nc)          # one conductance value per green line
g_shared = np.array([[h[i + j] for j in range(N)] for i in range(N)])
x = rng.normal(size=N)
I_conv = g_shared.T @ x                  # hardware output
ref = np.correlate(h, x, mode="valid")   # ref[j] = sum_i h[j+i] x[i]
print("TEST 2 (weight sharing by geometry): I_b[j] = sum_i h[i+j] x[i]")
print("   max |hardware - np.correlate| =", np.max(np.abs(I_conv - ref)))
print("   kernel programmed with", Nc, "writes instead of", N * N, "\n")

# ----------------------------------------------------------------------
# TEST 3 — STAR model: floating center node -> normalization / gating
# ----------------------------------------------------------------------
# node center voltage v = (ga Va + gb Vb + gc Vc)/(ga+gb+gc); Vb=0 (virtual gnd)
# current into b-line j from node (i,j):  gb * v
ga = rng.uniform(0.1, 1.0, (N, N))
gb = rng.uniform(0.1, 1.0, (N, N))
gc = rng.uniform(0.1, 1.0, (N, N))

def star_Ib(Va, Vc, ga, gb, gc):
    I = np.zeros(N)
    for j in range(N):
        for i in range(N):
            s = ga[i, j] + gb[i, j] + gc[i, j]
            v = (ga[i, j] * Va[i] + gc[i, j] * Vc[i + j]) / s
            I[j] += gb[i, j] * v
    return I

# full nodal-analysis cross-check (solve each floating node exactly via KCL)
def star_Ib_nodal(Va, Vc, ga, gb, gc):
    I = np.zeros(N)
    for j in range(N):
        for i in range(N):
            # KCL at floating center: ga(Va-v)+gb(0-v)+gc(Vc-v)=0
            v = (ga[i, j] * Va[i] + gc[i, j] * Vc[i + j]) / (
                ga[i, j] + gb[i, j] + gc[i, j])
            I[j] += gb[i, j] * v
    return I

I_star = star_Ib(Va, Vc, ga, gb, gc)
print("TEST 3 (star node): output is a NORMALIZED bilinear mix")
print("   I_b[j] = sum_i gb*(ga Va + gc Vc)/(ga+gb+gc)   <- rational, not linear")

# gating demo: hold Va fixed, sweep a global scale on gc -> c modulates a->b gain
gains = []
sweep = np.linspace(0.01, 20, 60)
Va_fixed = np.ones(N)
for s in sweep:
    I_hi = star_Ib(Va_fixed, np.zeros(Nc), ga, gb, gc * s)
    gains.append(I_hi.sum())
gains = np.array(gains)
print("   c-conductance sweep changes a->b transfer by factor",
      round(gains.max() / gains.min(), 2), " (third family = per-node gate)\n")

# ----------------------------------------------------------------------
# TEST 4 — MESH model: resistors in wire segments -> Laplace solver
# ----------------------------------------------------------------------
M = 21  # nodes per side of rhombus
idx = lambda i, j: i * M + j
nbrs = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1)]  # triangular lattice
L = np.zeros((M * M, M * M))
for i in range(M):
    for j in range(M):
        for di, dj in nbrs:
            ii, jj = i + di, j + dj
            if 0 <= ii < M and 0 <= jj < M:
                L[idx(i, j), idx(i, j)] += 1.0
                L[idx(i, j), idx(ii, jj)] -= 1.0
boundary = {}
for t in range(M):
    boundary[idx(0, t)] = np.sin(np.pi * t / (M - 1))        # a-side driven
    boundary[idx(M - 1, t)] = 0.0
    boundary[idx(t, 0)] = 0.0
    boundary[idx(t, M - 1)] = -0.6 * np.sin(2 * np.pi * t / (M - 1))
free = [n for n in range(M * M) if n not in boundary]
V = np.zeros(M * M)
for n, val in boundary.items():
    V[n] = val
A_ff = L[np.ix_(free, free)]
rhs = -L[np.ix_(free, list(boundary))] @ np.array(list(boundary.values()))
V[free] = np.linalg.solve(A_ff, rhs)
print("TEST 4 (mesh): triangular resistive lattice relaxes to the discrete")
print("   harmonic solution -> analog Laplace/Poisson solver (6-fold isotropy)")

# ----------------------------------------------------------------------
# Figure
# ----------------------------------------------------------------------
fig, axes = plt.subplots(1, 3, figsize=(16, 5))

# panel 1: the tri-grid geometry, Rachel's colors
ax = axes[0]
P = lambda i, j: (j + 0.5 * i, -np.sqrt(3) / 2 * i)
n_show = 5
for i in range(n_show):   # b-lines (yellow): constant i
    (x0, y0), (x1, y1) = P(i, -0.7), P(i, n_show - 0.3)
    ax.plot([x0, x1], [y0, y1], color="gold", lw=5, alpha=0.75, zorder=1)
for j in range(n_show):   # a-lines (pink): constant j
    (x0, y0), (x1, y1) = P(-0.7, j), P(n_show - 0.3, j)
    ax.plot([x0, x1], [y0, y1], color="hotpink", lw=5, alpha=0.7, zorder=1)
for k in range(2 * n_show - 1):  # c-lines (green): constant i+j
    pts = [P(i, k - i) for i in range(n_show) if 0 <= k - i < n_show]
    lo, hi = pts[0], pts[-1]
    d = np.array([-0.5, -np.sqrt(3) / 2]) * 0.6  # true c-direction: (i+1, j-1)
    ax.plot([lo[0] - d[0], hi[0] + d[0]], [lo[1] - d[1], hi[1] + d[1]],
            color="limegreen", lw=5, alpha=0.7, zorder=1)
for i in range(n_show):
    for j in range(n_show):
        x, y = P(i, j)
        ax.plot(x, y, "ko", ms=7, zorder=3)
ax.set_title("tri-grid: node $\\Leftrightarrow$ $i+j+k=$ const\n(a pink, b yellow, c green)")
ax.set_aspect("equal"); ax.axis("off")

# panel 2: native convolution via per-c-line programming
ax = axes[1]
ax.stem(I_conv, linefmt="C0-", markerfmt="C0o", basefmt=" ", label="tri-grid currents $I_b$")
ax.plot(ref, "C3x", ms=11, mew=2.5, label="np.correlate(h, x)")
ax.set_title("weight sharing by geometry:\nkernel written once per green line ($O(N)$ writes)")
ax.set_xlabel("output line $j$"); ax.legend()

# panel 3: mesh mode = Laplace solver
ax = axes[2]
xs, ys, vs = [], [], []
for i in range(M):
    for j in range(M):
        x, y = P(i, j)
        xs.append(x); ys.append(y); vs.append(V[idx(i, j)])
sc = ax.tripcolor(xs, ys, vs, shading="gouraud", cmap="coolwarm")
plt.colorbar(sc, ax=ax, shrink=0.8)
ax.set_title("mesh mode: harmonic interpolation\n(analog PDE solver, Dirichlet-to-Neumann)")
ax.set_aspect("equal"); ax.axis("off")

plt.tight_layout()
plt.savefig("/home/rachel/AIWork/work/trigrid/trigrid_properties.png", dpi=130)
print("\nfigure saved -> trigrid_properties.png")
