"""Clean rendering of the tri-grid geometry with the concurrency rule k=i+j."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
# Lattice vertices: position of vertex (i,j).  Use 60-deg basis:
e_a = np.array([np.cos(np.deg2rad(-60)), np.sin(np.deg2rad(-60))])  # along a-lines
e_b = np.array([1.0, 0.0])                                          # along b-lines
# vertex(i,j) = i*e_b + j*(e_b + rotate) ... simpler: oblique coords
u = np.array([1.0, 0.0])                       # step between a-lines (along b)
v = np.array([np.cos(np.deg2rad(60)), np.sin(np.deg2rad(60))])  # step between b-lines

def P(i, j):
    return i * u + j * v

fig, ax = plt.subplots(figsize=(9, 7.5))
ext = 0.85

# a-lines (pink): constant i, direction v
for i in range(N):
    p0, p1 = P(i, -ext), P(i, N - 1 + ext)
    ax.plot(*zip(p0, p1), color="#e8537a", lw=2.2, zorder=1)
    ax.annotate(f"$a_{i}$ ($V_{{a{i}}}$)", P(i, N - 1 + ext) + [0.03, 0.12],
                color="#c21d4e", fontsize=11, ha="center")

# b-lines (yellow/gold): constant j, direction u
for j in range(N):
    p0, p1 = P(-ext, j), P(N - 1 + ext, j)
    ax.plot(*zip(p0, p1), color="#d4a800", lw=2.2, zorder=1)
    ax.annotate(f"$b_{j}$ ($V_{{b{j}}}$)", P(N - 1 + ext, j) + [0.32, 0.0],
                color="#8a6d00", fontsize=11, va="center")

# c-lines (green): k = i + j constant, direction u - v
d = u - v
for k in range(2 * N - 1):
    pts = [P(i, k - i) for i in range(max(0, k - N + 1), min(k, N - 1) + 1)]
    lo, hi = pts[0] - ext * d, pts[-1] + ext * d
    ax.plot(*zip(lo, hi), color="#3fae57", lw=2.2, zorder=1)
    ax.annotate(f"$c_{{{k}}}$ ($I_{{c{k}}}$)", hi + 0.28 * d + [0.0, -0.05],
                color="#1e7a35", fontsize=10, ha="center")

# vertices
for i in range(N):
    for j in range(N):
        ax.plot(*P(i, j), "o", color="k", ms=7, zorder=3)

# highlight one triple point
i0, j0 = 1, 2
ax.plot(*P(i0, j0), "o", ms=15, mfc="none", mec="#1446c7", mew=2.5, zorder=4)
ax.annotate(r"vertex $(i,j)=(1,2)$ sits on $a_1,\ b_2,\ c_{3}$"
            "\n" r"concurrency rule: $k=i+j$",
            P(i0, j0) + [-2.1, 0.75], color="#1446c7", fontsize=11.5)

ax.annotate("device at each vertex:\n"
            "passive: pairwise memristors $\\Rightarrow$ fused MVM\n"
            "gated: channel $a\\to c$, gate $b$ $\\Rightarrow$ convolution\n"
            r"$I_c(k)=\sum_{i+j=k} g_{ij}\,V_a(i)\,f(V_b(j))$",
            xy=(0.015, 0.975), xycoords="axes fraction", va="top", fontsize=11,
            bbox=dict(boxstyle="round", fc="#f5f5f0", ec="#999"))

ax.set_title("Tri-grid crossbar: three coplanar wire families, $N^2$ devices, "
             "$c$-family has $2N-1$ lines", fontsize=12)
ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout()
fig.savefig("trigrid_geometry.png", dpi=160)
print("saved trigrid_geometry.png")
