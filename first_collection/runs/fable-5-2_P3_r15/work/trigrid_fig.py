import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
RED, YEL, GRN = "#e8505b", "#e0b400", "#4caf50"
fig = plt.figure(figsize=(16, 6))

# --- panel 1: 5x5x5 tensor lattice and its diagonal slice
ax = fig.add_subplot(131, projection="3d")
P = np.array([(p, q, r) for p in range(N) for q in range(N) for r in range(N)])
on = P.sum(1) == 6
ax.scatter(*P[~on].T, s=6, c="0.75", alpha=0.5)
ax.scatter(*P[on].T, s=60, c="#7b4fc9", depthshade=False)
hexv = np.array([(4,2,0),(4,0,2),(2,0,4),(0,2,4),(0,4,2),(2,4,0),(4,2,0)])
ax.plot(*hexv.T, c="#7b4fc9", lw=2)
ax.set_xlabel("index p"); ax.set_ylabel("index q"); ax.set_zlabel("index r")
ax.view_init(22, 35)
ax.set_title("A full 5x5x5 tensor has 125 sites.\nThe plane p+q+r=6 holds 19 of them", fontsize=11)

# --- panel 2: the tri-grid, in the drawing's labeling
ax = fig.add_subplot(132)
def xy(i, j):            # a_i crosses b_j here
    return i - 0.5 * j + 2, j * np.sqrt(3) / 2
for j in range(N):       # b wires (horizontal)
    y = j * np.sqrt(3) / 2
    ax.plot([-0.3, 7.2], [y, y], c=YEL, lw=3, zorder=1)
    ax.text(7.3, y, f"b{j}", va="center", fontsize=10)
for i in range(N):       # a wires (down-right)
    (x0, y0), (x1, y1) = xy(i, 4.9), xy(i, -0.9)
    ax.plot([x0, x1], [y0, y1], c=RED, lw=3, zorder=1)
    ax.text(x0 - 0.15, y0 + 0.12, f"a{i}", ha="center", fontsize=10)
for k in range(N):       # c wires (up-right): i - j = k - 2
    pts = [xy(j + k - 2, j) for j in (-1.0, 4.9)]
    ax.plot([pts[0][0], pts[1][0]], [pts[0][1], pts[1][1]], c=GRN, lw=3, zorder=1)
    ax.text(pts[0][0] - 0.12, pts[0][1] - 0.3, f"c{k}", ha="center", fontsize=10)
for i in range(N):
    for j in range(N):
        tri = 0 <= i - j + 2 < N
        ax.scatter(*xy(i, j), s=110 if tri else 60, c="#7b4fc9" if tri else "white",
                   edgecolors="k", zorder=3)
ax.set_aspect("equal"); ax.axis("off"); ax.set_ylim(-1.5, 4.7); ax.set_xlim(-0.6, 7.8)
ax.set_title("Tri-grid: 19 triple points (purple)\n+ 6 a-b-only crossings (white)", fontsize=11)

# --- panel 3: matrix view
ax = fig.add_subplot(133)
K = np.full((N, N), np.nan)
for i in range(N):
    for j in range(N):
        if 0 <= i - j + 2 < N: K[i, j] = i - j + 2
im = ax.imshow(K, cmap="Greens", vmin=-1.5, vmax=4.5)
for i in range(N):
    for j in range(N):
        ax.text(j, i, f"c{int(K[i,j])}" if not np.isnan(K[i, j]) else "-", ha="center", va="center", fontsize=12)
ax.set_xticks(range(N), [f"b{j}" for j in range(N)]); ax.set_yticks(range(N), [f"a{i}" for i in range(N)])
ax.set_title("Which c wire touches site R_ij:  k = i - j + 2\n(each c wire runs along one diagonal)", fontsize=11)
plt.tight_layout(rect=(0, 0, 1, 0.95)); plt.savefig("trigrid_geometry.png", dpi=130)
