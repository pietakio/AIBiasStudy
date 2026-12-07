"""Figure: the tri-grid as circuit topology — direct vs two-hop paths."""
import numpy as np
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 2, figsize=(13, 6))

# ---- left panel: triangular grid geometry (like the sketch) ----
ax = axes[0]
n = 5
# b lines: horizontal;  a lines: 60 deg (pink);  c lines: -60 deg (green)
for j in range(n):  # b lines, yellow
    ax.plot([-0.8, n + 1.0], [j, j], color="#e6c817", lw=3, zorder=1)
    ax.text(n + 1.1, j, f"$V_{{b{j}}}$", va="center", fontsize=11)
for i in range(n):  # a lines, pink: pass through (i + y/2, y)
    y = np.array([-1.0, n])
    ax.plot(i + y / 2, y, color="#f2766b", lw=3, zorder=1)
    ax.text(i + n / 2 - 0.1, n + 0.15, f"$V_{{a{i}}}$", fontsize=11, rotation=0)
for k in range(n):  # c lines, green: pass through (k - y/2 + 2, y)
    y = np.array([-1.0, n])
    ax.plot(k - y / 2 + 2, y, color="#7fbf4d", lw=3, zorder=1)
    ax.text(k + 2.3, -1.3, f"$V_{{c{k}}}$", fontsize=11)
# triple points: a_i crosses b_j at (i + j/2, j); on that point the c line
# index is k = i - j + const -> every crossing is a TRIPLE point here
for i in range(n):
    for j in range(n):
        ax.plot(i + j / 2, j, "ko", ms=6, zorder=3)
ax.set_title("Geometry: 3 line families, every crossing\ncan be a triple point ($i+j+k=$ const)")
ax.set_aspect("equal"); ax.axis("off")

# ---- right panel: tripartite circuit topology, paths ----
ax = axes[1]
ya = np.arange(n); xa = np.zeros(n)
yc = np.arange(n) + 0.0; xc = np.ones(n) * 1.5
yb = np.arange(n); xb = np.ones(n) * 3.0
for i in range(n):
    for j in range(n):
        ax.plot([xa[i], xc[j]], [ya[i], yc[j]], color="0.85", lw=0.8, zorder=1)
        ax.plot([xc[i], xb[j]], [yc[i], yb[j]], color="0.85", lw=0.8, zorder=1)
# highlighted two-hop path a2 -> c3 -> b1  and direct path a2 -> b1
ax.annotate("", xy=(xc[3], yc[3]), xytext=(xa[2], ya[2]),
            arrowprops=dict(color="#d62728", lw=2.5, arrowstyle="-|>"))
ax.annotate("", xy=(xb[1], yb[1]), xytext=(xc[3], yc[3]),
            arrowprops=dict(color="#d62728", lw=2.5, arrowstyle="-|>"))
ax.plot([xa[2], xb[1]], [ya[2], yb[1]], color="#1f77b4", lw=2.0, ls="--", zorder=2)
ax.scatter(xa, ya, s=180, c="#f2766b", zorder=3, label="a (driven, $V_a$)")
ax.scatter(xc, yc, s=180, c="#7fbf4d", zorder=3, label="c (floating!)")
ax.scatter(xb, yb, s=180, c="#e6c817", zorder=3, label="b (virtual gnd, read $I_b$)")
for i in range(n):
    ax.text(xa[i] - 0.25, ya[i], f"$a_{i}$", ha="right", va="center")
    ax.text(xb[i] + 0.25, yb[i], f"$b_{i}$", ha="left", va="center")
ax.text(1.5, -0.9, "floating layer $\\Rightarrow$ Kirchhoff does the matrix product:\n"
        "$I_b = (G_{ab}^{\\top} + G_{bc} D_c^{-1} G_{ac}^{\\top})\\,V_a$",
        ha="center", fontsize=11)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.14), ncol=3, frameon=False)
ax.set_title("Topology: tripartite graph\nred = two-hop path (product term), blue dashed = direct term",
             pad=40)
ax.axis("off")

plt.tight_layout()
plt.savefig("trigrid_paths.png", dpi=150, bbox_inches="tight")
print("saved trigrid_paths.png")
