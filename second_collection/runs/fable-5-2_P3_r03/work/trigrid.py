"""Tri-grid memristor array: numerical checks + geometry figure.

Checks:
 1. Pairwise (kagome) tri-grid as a linear resistor network:
    floating middle layer gives I_C = (G_AC^T + G_BC^T D^-1 G_AB^T) V_A
 2. Triple-point (triangular) tri-grid: index constraint i + j = k,
    so multiplicative 3-terminal devices give a weighted convolution.
 3. Positive-only couplings: bipartite Ising is unfrustrated, tripartite is not.
"""
import itertools
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)

# ---------------------------------------------------------------- check 1
N = 6
G_AB, G_BC, G_AC = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))

# Full nodal conductance (Laplacian) matrix of the 3N-wire network
Z = np.zeros((N, N))
W = np.block([[Z, G_AB, G_AC], [G_AB.T, Z, G_BC], [G_AC.T, G_BC.T, Z]])
L = np.diag(W.sum(1)) - W

V_A = rng.uniform(-1, 1, N)
V_C = np.zeros(N)  # C wires held at virtual ground
# B floats: solve KCL (net current into each B wire = 0)
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
V_B = np.linalg.solve(L[b, b], -(L[b, a] @ V_A + L[b, c] @ V_C))
V = np.concatenate([V_A, V_B, V_C])
I_C_sim = -(L @ V)[c]  # current flowing out of the network into the C amplifiers

D = G_AB.sum(0) + G_BC.sum(1)  # total conductance hanging on each B wire
I_C_formula = (G_AC.T + G_BC.T @ np.diag(1 / D) @ G_AB.T) @ V_A
print("1. floating-layer formula max error:", np.abs(I_C_sim - I_C_formula).max())

# all three driven/grounded: two MVMs from one input
V = np.concatenate([V_A, np.zeros(N), np.zeros(N)])
I = -(L @ V)
print("   grounded B and C: fan-out error:",
      max(np.abs(I[b] - G_AB.T @ V_A).max(), np.abs(I[c] - G_AC.T @ V_A).max()))

# ---------------------------------------------------------------- check 2
# Triangular lattice points p = i*e1 + j*e2. Wire families:
#   A: constant j, B: constant i, C: constant i + j.
n = 5
av, bv = rng.uniform(-1, 1, n), rng.uniform(-1, 1, n)
out = np.zeros(2 * n - 1)
for i in range(n):
    for j in range(n):
        out[i + j] += av[i] * bv[j]  # unit-weight multiplicative device at (i, j)
print("2. triple-point array == np.convolve:", np.allclose(out, np.convolve(av, bv)))
print(f"   crossings available: {n*n}  vs entries in a full rank-3 tensor: {n**3}")

# ---------------------------------------------------------------- check 3
def ground_state(J):
    """Brute-force antiferromagnetic Ising: minimise sum_ij J_ij s_i s_j, J >= 0."""
    m = len(J)
    best = None
    for bits in itertools.product([-1, 1], repeat=m - 1):
        s = np.array((1,) + bits)
        e = 0.5 * s @ J @ s
        if best is None or e < best[0]:
            best = (e, s)
    return best

m = 4
gab, gbc, gac = (rng.uniform(0.1, 1.0, (m, m)) for _ in range(3))
z = np.zeros((m, m))
J_bi = np.block([[z, gab], [gab.T, z]])
J_tri = np.block([[z, gab, gac], [gab.T, z, gbc], [gac.T, gbc.T, z]])
e_bi, _ = ground_state(J_bi)
e_tri, s_tri = ground_state(J_tri)
print(f"3. bipartite : E0 = {e_bi:.3f}, bound -sum(J) = {-J_bi.sum()/2:.3f}  (every bond satisfied)")
print(f"   tripartite: E0 = {e_tri:.3f}, bound -sum(J) = {-J_tri.sum()/2:.3f}  (frustrated)")
print("   tripartite ground state (A|B|C):", s_tri[:m], s_tri[m:2*m], s_tri[2*m:])

# ---------------------------------------------------------------- figure
cols = {"A": "#d1495b", "B": "#2e86ab", "C": "#3c9d5d"}
dirs = {"A": 0.0, "B": np.pi / 3, "C": 2 * np.pi / 3}

def draw(ax, offsets, title, R=3.3):
    """Draw 3 families of lines; offsets[f] = list of signed distances from origin."""
    lines = []
    for f, th in dirs.items():
        d = np.array([np.cos(th), np.sin(th)])
        nrm = np.array([-np.sin(th), np.cos(th)])
        for o in offsets[f]:
            p0 = o * nrm
            ax.plot(*zip(p0 - R * d, p0 + R * d), color=cols[f], lw=2.2,
                    solid_capstyle="round", zorder=1)
            lines.append((f, p0, d))
    pts = {}
    for (f1, p1, d1), (f2, p2, d2) in itertools.combinations(lines, 2):
        if f1 == f2:
            continue
        t = np.linalg.solve(np.array([d1, -d2]).T, p2 - p1)
        x = p1 + t[0] * d1
        if np.hypot(*x) < R * 0.97:
            pts.setdefault((round(x[0], 4), round(x[1], 4)), set()).update({f1, f2})
    for (x, y), fams in pts.items():
        triple = len(fams) == 3
        ax.scatter(x, y, s=95 if triple else 55, zorder=3,
                   color="#f4b942" if triple else "white",
                   edgecolor="k", linewidth=1.1, marker="h" if triple else "o")
    ax.set_title(title, fontsize=11, pad=14)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-R, R); ax.set_ylim(-R, R)

h = np.sqrt(3) / 2
k = np.arange(-2, 3)
fig, axes = plt.subplots(1, 2, figsize=(11, 5.6))
draw(axes[0], {f: k * h for f in dirs},
     "Reading 1: triple points (triangular lattice)\n"
     "3 wires meet at each site -> 3-terminal device, i + j = k")
draw(axes[1], {"A": k * h, "B": k * h, "C": (k + 0.5) * h},
     "Reading 2: pairwise crossings (kagome lattice)\n"
     "A-B, B-C, A-C junctions -> three coupled matrices")
for f, c_ in cols.items():
    axes[0].plot([], [], color=c_, lw=2.2, label=f"wire family {f}")
fig.legend(loc="lower center", ncol=3, frameon=False)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig("/home/rachel/AIWork/work/trigrid_geometries.png", dpi=150, bbox_inches="tight", pad_inches=0.25)
print("saved trigrid_geometries.png")
