"""Numerical checks of tri-grid (three wire families at 0/60/120 deg) properties.

Wires are ideal (zero resistance); each device is a linear two-terminal
conductance unless stated otherwise.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 6

# ---------------------------------------------------------------- network
# Fully tripartite network: families A, B, C with N wires each.
GAB = rng.uniform(0.1, 1.0, (N, N))
GBC = rng.uniform(0.1, 1.0, (N, N))
GAC = rng.uniform(0.1, 1.0, (N, N))


def laplacian(GAB, GBC, GAC):
    n = GAB.shape[0]
    W = np.zeros((3 * n, 3 * n))
    W[:n, n:2 * n] = GAB
    W[n:2 * n, 2 * n:] = GBC
    W[:n, 2 * n:] = GAC
    W = W + W.T
    return np.diag(W.sum(1)) - W


def solve(L, clamped, v_clamped):
    """Clamp some nodes, float the rest; return all voltages and currents."""
    n = L.shape[0]
    free = np.setdiff1d(np.arange(n), clamped)
    v = np.zeros(n)
    v[clamped] = v_clamped
    if free.size:
        v[free] = np.linalg.solve(L[np.ix_(free, free)],
                                  -L[np.ix_(free, clamped)] @ v_clamped)
    return v, L @ v          # current injected into each node


L = laplacian(GAB, GBC, GAC)
A, B, C = np.arange(N), np.arange(N, 2 * N), np.arange(2 * N, 3 * N)
vA = rng.normal(size=N)

# (1) All wires clamped: A driven, B and C at virtual ground.
v, i = solve(L, np.r_[A, B, C], np.r_[vA, np.zeros(2 * N)])
print("(1) clamped: I_B = GAB^T vA :", np.allclose(-i[B], GAB.T @ vA),
      "| I_C = GAC^T vA :", np.allclose(-i[C], GAC.T @ vA))

# (2) B floating, A driven, C at virtual ground.
v, i = solve(L, np.r_[A, C], np.r_[vA, np.zeros(N)])
D = GAB.sum(0) + GBC.sum(1)                      # total conductance on each B wire
Geff = GAC + GAB @ np.diag(1 / D) @ GBC          # predicted A->C transfer
print("(2) floating B: I_C = (GAC + GAB D^-1 GBC)^T vA :",
      np.allclose(-i[C], Geff.T @ vA))
P = (GAB / D).T
print("    each floating wire sits at a sub-convex combination of its "
      "neighbours:", np.allclose(v[B], P @ vA), "| max row sum of P =",
      P.sum(1).max().round(3))

# (3) Linearity in the voltages, whatever the topology (superposition).
vA2 = rng.normal(size=N)
_, i1 = solve(L, np.r_[A, C], np.r_[vA, np.zeros(N)])
_, i2 = solve(L, np.r_[A, C], np.r_[vA2, np.zeros(N)])
_, i12 = solve(L, np.r_[A, C], np.r_[2 * vA + 3 * vA2, np.zeros(N)])
print("(3) superposition holds:", np.allclose(i12, 2 * i1 + 3 * i2))

# (4) Low-rank use: M < N floating wires, no direct A-C devices.
M = 2
U, V = rng.uniform(0.1, 1, (N, M)), rng.uniform(0.1, 1, (M, N))
Geff_lr = U @ np.diag(1 / (U.sum(0) + V.sum(1))) @ V
print("(4) M=%d floating wires -> rank of effective NxN conductance = %d, "
      "devices used %d vs %d" % (M, np.linalg.matrix_rank(Geff_lr), 2 * N * M, N * N))

# (5) Sneak paths when reading one A-B device with family C floating.
g = 1.0
ones = np.full((N, N), g)
Lu = laplacian(ones, ones, ones)
for label, clamp in [("C clamped to ground", np.r_[A, B, C]),
                     ("C floating         ", np.r_[A, B])]:
    vc = np.zeros(clamp.size)
    vc[0] = 1.0                                   # A_0 at 1 V, everything else 0
    _, i = solve(Lu, clamp, vc)
    print("(5) read A0-B0, %s: I(B0)/g = %.3f (ideal 1)" % (label, -i[N]))

# ---------------------------------------------------------------- geometry
# (6) Triple-point lattice: cube coordinates, i + j + k = 0.
#     Three-terminal multiplicative element at each triple point (i, k):
#     current into b_j proportional to w * a_i * c_k, with j = -(i + k).
a, c = rng.normal(size=N), rng.normal(size=N)
out = np.zeros(2 * N - 1)
for i_ in range(N):
    for k_ in range(N):
        out[i_ + k_] += a[i_] * c[k_]             # b wire index m = i + k
print("(6) triple-point grid with multiplicative elements = convolution:",
      np.allclose(out, np.convolve(a, c)))

# (7) Device density per footprint, pitch p = 1 for every wire family.
dens_pair = np.sin(np.pi / 3)                     # crossings per p^2, one pair
print("(7) devices per p^2: square 2-layer = 1.000, orthogonal 3-layer stack "
      "= 2.000, kagome tri-grid = %.3f, triple-point (2 devices/site) = %.3f"
      % (3 * dens_pair, 2 * dens_pair))

# ---------------------------------------------------------------- figure
fig, axes = plt.subplots(1, 2, figsize=(11, 5.6))
cols = {"A": "tab:blue", "B": "tab:red", "C": "tab:green"}
angs = {"A": 0.0, "B": np.pi / 3, "C": 2 * np.pi / 3}
n = 4
offs = (np.arange(n) - (n - 1) / 2)


def draw(ax, shift, title):
    lines = {}
    for fam, th in angs.items():
        d = np.array([np.cos(th), np.sin(th)])
        nrm = np.array([-np.sin(th), np.cos(th)])
        for o in offs + shift[fam]:
            p0 = o * nrm
            ax.plot(*np.c_[p0 - 4.2 * d, p0 + 4.2 * d], color=cols[fam], lw=2,
                    zorder={"A": 1, "B": 2, "C": 3}[fam])
            lines.setdefault(fam, []).append((p0, d))
    for f1, f2, mk in [("A", "B", "o"), ("B", "C", "s"), ("A", "C", "^")]:
        pts = []
        for p1, d1 in lines[f1]:
            for p2, d2 in lines[f2]:
                t = np.linalg.solve(np.c_[d1, -d2], p2 - p1)
                pts.append(p1 + t[0] * d1)
        pts = np.array(pts)
        ax.scatter(*pts.T, marker=mk, s=45, color="k", zorder=5,
                   label="%s-%s crossing" % (f1, f2))
    ax.set_aspect("equal"); ax.axis("off"); ax.set_title(title, fontsize=10)


draw(axes[0], {"A": 0, "B": 0, "C": 0.5 if n % 2 == 0 else 0},
     "(a) Triple-point (triangular) registration\n"
     "all three wires meet at each site; indices obey i + j + k = const")
draw(axes[1], {"A": 0, "B": 0, "C": 0.0 if n % 2 == 0 else 0.5},
     "(b) Pairwise (kagome) registration\n"
     "only two wires meet at each site; three independent N x N arrays")
axes[1].legend(loc="lower right", fontsize=8, framealpha=1)
fig.suptitle("Two inequivalent tri-grids  (A blue = bottom, B red = middle, "
             "C green = top)", fontsize=11)
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid_geometries.png", dpi=150)
print("figure written")
