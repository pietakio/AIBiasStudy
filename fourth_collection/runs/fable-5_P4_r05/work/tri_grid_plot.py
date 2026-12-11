import numpy as np
import matplotlib.pyplot as plt

N, OFF = 5, 2
u = np.array([1.0, 0.0])                 # along c-lines
v = np.array([0.5, np.sqrt(3) / 2])      # along a-lines
P = lambda i, j: i * u + j * v           # vertex = a_i × c_j crossing

fig, ax = plt.subplots(figsize=(9, 7))
pad = 1.2
for i in range(N):   # a-lines (red-ish, like Richard's highlighter)
    p0, p1 = P(i, -pad), P(i, N - 1 + pad)
    ax.plot(*zip(p0, p1), color="#e8707a", lw=2.5, zorder=1)
    ax.annotate(f"$a_{i}$", P(i, N - 1 + pad) + [0, .15], color="#c43a46",
                ha="center", fontsize=11)
for j in range(N):   # c-lines (green)
    p0, p1 = P(-pad, j), P(N - 1 + pad, j)
    ax.plot(*zip(p0, p1), color="#7ac36a", lw=2.5, zorder=1)
    ax.annotate(f"$c_{j}$", P(-pad, j) + [-.3, 0], color="#3a7a2a",
                ha="center", fontsize=11)
for k in range(N):   # b-lines (yellow), through i + j = k + OFF
    s = k + OFF
    ts = np.array([-pad, N - 1 + pad])
    pts = [t * u + (s - t) * v for t in ts]
    ax.plot(*zip(*pts), color="#e6c229", lw=3.0, zorder=1)
    ax.annotate(f"$b_{k}$", pts[1] + np.array([.35, 0]), color="#a08000",
                ha="center", fontsize=11)

triple, double = [], []
for i in range(N):
    for j in range(N):
        (triple if 0 <= i + j - OFF < N else double).append(P(i, j))
triple, double = np.array(triple), np.array(double)

# shade the hexagonal triple-coverage region (convex hull of triple points)
from scipy.spatial import ConvexHull
h = ConvexHull(triple)
ax.fill(triple[h.vertices, 0], triple[h.vertices, 1],
        color="#b0a090", alpha=0.35, zorder=0)

ax.scatter(*double.T, s=45, color="#999999", zorder=3,
           label="2 wires only (pair devices)")
ax.scatter(*triple.T, s=90, color="#222222", zorder=3,
           label="triple point:  $i+j=k+2$")
ax.set_title("Tri-grid: triple points obey  $i+j-k=\\mathrm{const}$ "
             "→ hexagonal region → convolution index structure")
ax.legend(loc="lower right")
ax.set_aspect("equal"); ax.axis("off")
plt.tight_layout()
plt.savefig("tri_grid.png", dpi=140)
print("saved tri_grid.png")
