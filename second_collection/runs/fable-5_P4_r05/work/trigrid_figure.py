import numpy as np
import matplotlib.pyplot as plt

N = 5
e1 = np.array([1.0, 0.0])                      # along b-lines (gold)
e2 = np.array([0.5, np.sqrt(3) / 2])           # along a-lines (pink)
pos = lambda i, j: i * e1 + j * e2

PINK, GOLD, GREEN = "#e8536f", "#d4a017", "#5cb85c"
fig, ax = plt.subplots(figsize=(10, 8))

# b-lines (constant j, horizontal, gold)
for j in range(N):
    p0, p1 = pos(-0.9, j), pos(N - 0.1, j)
    ax.plot(*zip(p0, p1), color=GOLD, lw=5, alpha=0.55, zorder=1)
    ax.annotate(f"$V_{{b{j}}}$", p1 + [0.25, 0], color=GOLD, fontsize=13, va="center")

# a-lines (constant i, pink)
for i in range(N):
    p0, p1 = pos(i, -0.9), pos(i, N - 0.1)
    ax.plot(*zip(p0, p1), color=PINK, lw=5, alpha=0.55, zorder=1)
    ax.annotate(f"$V_{{a{i}}}$", p1 + [0.1, 0.3], color=PINK, fontsize=13, ha="center")

# c-lines (constant k=i+j, green)
for k in range(2 * N - 1):
    ii = [i for i in range(N) if 0 <= k - i < N]
    p0 = pos(ii[0] - 0.6, k - ii[0] + 0.6)
    p1 = pos(ii[-1] + 0.6, k - ii[-1] - 0.6)
    lw, al = (7, 0.9) if k == 4 else (5, 0.45)
    ax.plot(*zip(p0, p1), color=GREEN, lw=lw, alpha=al, zorder=1)
    lbl = p1 + [0.15, -0.35] if k <= 4 else p0 + [-0.5, 0.35]
    ax.annotate(f"$I_{{c{k}}}$", lbl, color=GREEN, fontsize=12, ha="left")

# thin black wires + nodes
for j in range(N):
    ax.plot(*zip(pos(-0.9, j), pos(N - 0.1, j)), color="k", lw=1.1, zorder=2)
for i in range(N):
    ax.plot(*zip(pos(i, -0.9), pos(i, N - 0.1)), color="k", lw=1.1, zorder=2)
for k in range(2 * N - 1):
    ii = [i for i in range(N) if 0 <= k - i < N]
    ax.plot(*zip(pos(ii[0] - 0.6, k - ii[0] + 0.6), pos(ii[-1] + 0.6, k - ii[-1] - 0.6)),
            color="k", lw=1.1, zorder=2)
for i in range(N):
    for j in range(N):
        hot = (i + j == 4)
        ax.plot(*pos(i, j), "o", ms=13 if hot else 9,
                color="#222" if not hot else GREEN, zorder=3)

ax.annotate("every node on this line has  $i+j=4$\n"
            r"$I_{c4}=\sum_{i+j=4} G_{ij}\,V_{a i}$  →  a convolution tap",
            xy=pos(3.0, 1.0), xytext=(5.4, 0.1), fontsize=13, color=GREEN,
            arrowprops=dict(arrowstyle="->", color=GREEN, lw=2))
ax.annotate("node $(i,j,k)$ touched by 3 wires,\nbut only 2 indices are free: $k=i+j$",
            xy=pos(0, 2), xytext=(-3.6, -0.9), fontsize=12,
            arrowprops=dict(arrowstyle="->", color="#444", lw=1.5,
                            connectionstyle="arc3,rad=0.25"))

ax.set_title("Rachel's tri-grid: rows, columns, and diagonals of one device array\n"
             "pink = inputs $V_a$ · gold = matrix readout $I_b$ · green = convolution readout $I_c$",
             fontsize=13)
ax.set_aspect("equal"); ax.axis("off")
plt.tight_layout()
plt.savefig("trigrid_annotated.png", dpi=160, bbox_inches="tight")
print("saved trigrid_annotated.png")
