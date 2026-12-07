"""Checks for the tri-grid (three wire families at 0/60/120 degrees) idea.

1. Pairwise-crossing ("kagome") version with ordinary two-terminal memristors:
   nodal analysis of the full network vs. the closed-form Schur-complement
   prediction when one wire family is left floating.
2. Triple-point ("triangular") version: which wires meet at each triple point,
   computed from the geometry, and what a multiplying three-terminal device
   at each point would sum onto the third family.
3. Star-delta: a passive triple point with three memristors on a shared node.
4. Device counts per wire for 2 vs 3 families.
5. Figure of both geometries.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5

# ---------- 1. kagome / tripartite network, ideal wires ----------
G_AB = rng.uniform(1, 100, (N, N)) * 1e-6   # siemens
G_BC = rng.uniform(1, 100, (N, N)) * 1e-6
G_AC = rng.uniform(1, 100, (N, N)) * 1e-6

W = np.block([
    [np.zeros((N, N)), G_AB,             G_AC],
    [G_AB.T,           np.zeros((N, N)), G_BC],
    [G_AC.T,           G_BC.T,           np.zeros((N, N))],
])
L = np.diag(W.sum(1)) - W                     # nodal admittance matrix
A, B, C = (slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N))

V_A = rng.uniform(-0.2, 0.2, N)

# (a) drive A, ground B and C: two matrix-vector products at once
V = np.zeros(3 * N); V[A] = V_A
I = L @ V                                     # current injected at each node
print("1a. B and C grounded")
print("   I_B == G_AB^T V_A :", np.allclose(-I[B], G_AB.T @ V_A))
print("   I_C == G_AC^T V_A :", np.allclose(-I[C], G_AC.T @ V_A))

# (b) drive A, ground C, float B (no net current into any B wire)
V_B = np.linalg.solve(L[B, B], -L[B, A] @ V_A)
V = np.zeros(3 * N); V[A] = V_A; V[B] = V_B
I = L @ V
D_B = np.diag(G_AB.sum(0) + G_BC.sum(1))      # total conductance on each B wire
M_eff = G_AC.T + G_BC.T @ np.linalg.inv(D_B) @ G_AB.T
print("1b. B floating, C grounded")
print("   max |I_B| (should be 0)          :", np.abs(I[B]).max())
print("   I_C == (G_CA + G_CB D^-1 G_BA) V :", np.allclose(-I[C], M_eff @ V_A))
print("   V_B is a weighted average of V_A :",
      np.allclose(V_B, (G_AB.T @ V_A) / np.diag(D_B)))
skip = np.linalg.norm(G_AC.T @ V_A)
prod = np.linalg.norm(G_BC.T @ np.linalg.inv(D_B) @ G_AB.T @ V_A)
print(f"   |skip term| / |product term|     : {skip / prod:.2f}")

# ---------- 2. triple-point geometry ----------
# Three families of lines with unit normals at 0, 60, 120 degrees from the
# y axis, chosen so that all three pass through common points.
e1 = np.array([1.0, 0.0])
e2 = np.array([0.5, np.sqrt(3) / 2])
def line_index(p):
    """Indices (a, b, c) of the family-A, -B, -C lines through point p."""
    m, n = np.linalg.solve(np.column_stack([e1, e2]), p)
    return m, n          # A_m: constant m, B_n: constant n, C: constant m+n

ok = True
for m in range(N):
    for n in range(N):
        p = m * e1 + n * e2
        # C lines run along e1 - e2; their index is the offset along the normal
        normal_c = np.array([np.sqrt(3) / 2, 0.5])
        c = (p @ normal_c) / (e1 @ normal_c)
        ok &= np.isclose(c, m + n)
print("2.  every triple point joins A_i, B_j, C_(i+j):", bool(ok))
print("    C wires needed for an N x N rhombus:", 2 * N - 1)

x = rng.uniform(0, 1, N)       # on A wires (e.g. gate voltages)
y = rng.uniform(0, 1, N)       # on B wires (e.g. drain voltages)
w = np.ones((N, N))            # device gain at each triple point
I_C = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        I_C[i + j] += w[i, j] * x[i] * y[j]   # ideal multiplying device
print("    uniform gains -> C currents == convolve(x, y):",
      np.allclose(I_C, np.convolve(x, y)))

# ---------- 3. passive triple point: star-delta ----------
ga, gb, gc = rng.uniform(1, 100, 3) * 1e-6
Ls = np.array([[ga, 0, 0, -ga], [0, gb, 0, -gb], [0, 0, gc, -gc],
               [-ga, -gb, -gc, ga + gb + gc]])
L_red = Ls[:3, :3] - np.outer(Ls[:3, 3], Ls[3, :3]) / Ls[3, 3]
s = ga + gb + gc
print("3.  star of (ga,gb,gc) == pairwise ga*gb/(ga+gb+gc):",
      np.allclose(-L_red[0, 1], ga * gb / s) and
      np.allclose(-L_red[0, 2], ga * gc / s) and
      np.allclose(-L_red[1, 2], gb * gc / s))

# ---------- 4. devices per wire ----------
n = 300
print(f"4.  {n} wires: 2 families -> {(n // 2) ** 2} crossings, "
      f"3 families -> {3 * (n // 3) ** 2} crossings")

# ---------- 5. figure ----------
fig, axes = plt.subplots(1, 2, figsize=(11, 5.2))
cols = {"A": "#c0392b", "B": "#2471a3", "C": "#1e8449"}
angles = {"A": 0.0, "B": 60.0, "C": 120.0}
R = 2.6

def draw(ax, offsets, title):
    lines = []
    for fam, ang in angles.items():
        d = np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang))])
        nrm = np.array([-d[1], d[0]])
        for k in range(-3, 4):
            c = (k + offsets[fam]) * np.sqrt(3) / 2
            p0 = c * nrm
            ax.plot(*np.column_stack([p0 - 4 * d, p0 + 4 * d]),
                    color=cols[fam], lw=2.2, alpha=0.85)
            lines.append((fam, nrm, c))
    pts = {}
    for a in range(len(lines)):
        for b in range(a + 1, len(lines)):
            fa, na, ca = lines[a]; fb, nb, cb = lines[b]
            if fa == fb:
                continue
            p = np.linalg.solve(np.array([na, nb]), np.array([ca, cb]))
            if np.abs(p).max() < R:
                pts.setdefault(tuple(np.round(p, 6)), set()).update({fa, fb})
    for p, fams in pts.items():
        ax.plot(*p, "o", ms=9 if len(fams) == 3 else 6,
                color="k" if len(fams) == 3 else "#666666", zorder=5)
    ax.set_xlim(-R, R); ax.set_ylim(-R, R)
    ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(title, fontsize=11)

draw(axes[0], {"A": 0, "B": 0, "C": 0.5},
     "Pairwise crossings (kagome)\ntwo wires per site, three N x N matrices")
draw(axes[1], {"A": 0, "B": 0, "C": 0},
     "Triple points (triangular)\nthree wires per site, A_i, B_j, C_(i+j)")
for fam, c in cols.items():
    axes[0].plot([], [], color=c, lw=2.2, label=f"family {fam}")
axes[0].legend(loc="lower left", fontsize=9, framealpha=0.95)
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid_geometries.png", dpi=140)
print("figure saved")
