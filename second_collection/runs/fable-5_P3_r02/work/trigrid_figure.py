import numpy as np
import matplotlib.pyplot as plt

N = 6
PINK, GOLD, GREEN = "#e8637c", "#d9a60f", "#6ab04c"

# barycentric -> cartesian for triangle lattice points (i+j+k=N)
def xy(i, j, k):
    # place in an equilateral triangle
    x = j + 0.5 * k
    y = (np.sqrt(3) / 2) * k
    return x, y

fig, ax = plt.subplots(figsize=(9.5, 7.5))

# lines of constant i (family A, pink), constant j (B, gold), constant k (C, green)
for i in range(N + 1):
    p1, p2 = xy(i, N - i, 0), xy(i, 0, N - i)
    ax.plot(*zip(p1, p2), color=PINK, lw=2.5, alpha=0.85, zorder=1)
for j in range(N + 1):
    p1, p2 = xy(N - j, j, 0), xy(0, j, N - j)
    ax.plot(*zip(p1, p2), color=GOLD, lw=2.5, alpha=0.85, zorder=1)
for k in range(N + 1):
    p1, p2 = xy(N - k, 0, k), xy(0, N - k, k)
    ax.plot(*zip(p1, p2), color=GREEN, lw=2.5, alpha=0.85, zorder=1)

# triple points
for i in range(N + 1):
    for j in range(N + 1 - i):
        k = N - i - j
        ax.plot(*xy(i, j, k), "o", color="#2d2d2d", ms=6, zorder=3)

ax.annotate("family A (drive): $V_{a_i}$", xy=xy(3, 0, 3), xytext=(-2.6, 4.3),
            color=PINK, fontsize=12, fontweight="bold",
            arrowprops=dict(arrowstyle="->", color=PINK))
ax.annotate("family B (read): $I_{b_j}=\\sum G^{BA}_{ji}V_{a_i}$",
            xy=xy(0, 3, 3), xytext=(4.6, 4.9), color=GOLD, fontsize=12,
            fontweight="bold", arrowprops=dict(arrowstyle="->", color=GOLD))
ax.annotate("family C (read): $I_{c_k}=\\sum G^{CA}_{ki}V_{a_i}$",
            xy=xy(3, 3, 0), xytext=(4.4, -1.1), color=GREEN, fontsize=12,
            fontweight="bold", arrowprops=dict(arrowstyle="->", color=GREEN))
ax.annotate("triple point $(i,j,k)$:\n$i+j+k=N$\n$\\Delta$: 3 memristors (3 matrices)\n"
            "Y/gated: 3-terminal device\n$\\Rightarrow$ convolution of live inputs",
            xy=xy(2, 2, 2), xytext=(-3.1, 1.0), fontsize=10,
            bbox=dict(boxstyle="round,pad=0.4", fc="#fdf6e3", ec="#999"),
            arrowprops=dict(arrowstyle="->", color="#555"))

ax.set_title("Rachel's tri-grid: a tripartite crossbar\n"
             "one shot: $I_b=G^{BA}V_a$ and $I_c=G^{CA}V_a$ — or drive A&B, read "
             "$I_c=G^{CA}V_a+G^{CB}V_b$", fontsize=12)
ax.set_xlim(-3.4, 9.6); ax.set_ylim(-1.6, 6.3)
ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout()
fig.savefig("trigrid_architecture.png", dpi=160, bbox_inches="tight")
print("saved trigrid_architecture.png")
