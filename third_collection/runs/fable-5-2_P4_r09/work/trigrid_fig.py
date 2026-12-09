import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N, m = 5, 2
RED, YEL, GRN = "#e8505b", "#d4a900", "#3aa655"
fig, axes = plt.subplots(1, 2, figsize=(13, 6.2))

def draw(ax, P, title):
    """P(i, j) -> xy of the a_i / b_j crossing; c_k runs along i - j = k - m."""
    ext = 1.3
    for i in range(N):
        p, q = np.array(P(i, -ext)), np.array(P(i, N - 1 + ext))
        ax.plot(*zip(p, q), color=RED, lw=2.5, zorder=1)
        ax.text(*q, f"a{i}", color=RED, ha="center", va="center", fontsize=11,
                bbox=dict(fc="white", ec="none", pad=1))
    for j in range(N):
        p, q = np.array(P(-ext, j)), np.array(P(N - 1 + ext, j))
        ax.plot(*zip(p, q), color=YEL, lw=2.5, zorder=1)
        ax.text(*q, f"b{j}", color=YEL, ha="center", va="center", fontsize=11,
                bbox=dict(fc="white", ec="none", pad=1))
    for k in range(N):
        d = k - m                       # i - j = d
        t0, t1 = -ext - 0.9, N - 1 + ext + 0.9
        lo = (max(t0, t0 + d), max(t0, t0 + d) - d)
        hi = (min(t1, t1 + d), min(t1, t1 + d) - d)
        p, q = np.array(P(*lo)), np.array(P(*hi))
        ax.plot(*zip(p, q), color=GRN, lw=2.5, zorder=1)
        ax.text(*p, f"c{k}", color=GRN, ha="center", va="center", fontsize=11,
                bbox=dict(fc="white", ec="none", pad=1))
    for i in range(N):
        for j in range(N):
            tri = 0 <= i - j + m < N
            x, y = P(i, j)
            ax.scatter(x, y, s=330 if tri else 200, zorder=3,
                       color="#333" if tri else "white", edgecolor="#333", lw=1.2)
            ax.text(x, y, f"{i}{j}", color="white" if tri else "#333",
                    ha="center", va="center", fontsize=8, zorder=4)
    ax.set_title(title, fontsize=12)
    ax.set_aspect("equal"); ax.axis("off")

# triangular layout as in the drawing: a runs down-right, b horizontal, c up-right
tri = lambda i, j: (i - 0.5 * j, j * np.sqrt(3) / 2)
sq = lambda i, j: (i, j)
draw(axes[0], tri, "Tri-grid as drawn: 19 triple points (filled) + a-b-only crossings (open)")
draw(axes[1], sq, "Same wiring, sheared: an ordinary crossbar whose diagonals are the c wires")
fig.suptitle("Node R$_{ij}$ sits on wire c$_k$ with k = i − j + 2", fontsize=13)
fig.tight_layout()
fig.savefig("trigrid_geometry.png", dpi=130)
