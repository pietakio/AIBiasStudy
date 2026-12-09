import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

N = 5
fig, ax = plt.subplots(figsize=(8, 7))
# Node (i,j) placed on a sheared (triangular) lattice
P = lambda i, j: (i + 0.5 * j, j * np.sqrt(3) / 2)

for i in range(N):   # a-lines (red): constant i
    ax.plot(*zip(P(i, -0.7), P(i, N - 0.3)), color="crimson", lw=3, alpha=0.75, zorder=1)
    ax.annotate(f"$V_{{a{i}}}$", P(i, N - 0.3), xytext=(0, 8), textcoords="offset points",
                ha="center", color="crimson", fontsize=11)
for j in range(N):   # b-lines (gold): constant j
    ax.plot(*zip(P(-0.7, j), P(N - 0.3, j)), color="goldenrod", lw=3, alpha=0.75, zorder=1)
    ax.annotate(f"$I_{{b{j}}}$", P(N - 0.3, j), xytext=(10, 0), textcoords="offset points",
                va="center", color="darkgoldenrod", fontsize=11)
for k in range(2 * N - 1):  # c-lines (green): i + j = k
    pts = [P(i, k - i) for i in range(N) if 0 <= k - i < N]
    lo, hi = pts[0], pts[-1]
    ext = lambda p, q, t: (p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]))
    a, b = (ext(lo, hi, -0.35), ext(hi, lo, -0.35)) if len(pts) > 1 else \
           ((lo[0] - 0.35, lo[1] + 0.35 * np.sqrt(3)/2 * 2), (lo[0] + 0.35, lo[1] - 0.35))
    ax.plot(*zip(a, b), color="yellowgreen", lw=3, alpha=0.85, zorder=1)
    ax.annotate(f"$I_{{c{k}}}$", b, xytext=(4, -12), textcoords="offset points",
                ha="center", color="olivedrab", fontsize=10)
for i in range(N):
    for j in range(N):
        ax.plot(*P(i, j), "o", color="k", ms=7, zorder=3)

ax.set_title("Tri-grid crossbar: junction $(i,j)$ lies on $c$-rail $k=i+j$\n"
             r"$\Rightarrow\ I_c[k] = \sum_{i+j=k} G_{ij} V_a[i]$  (convolution by geometry)")
ax.set_aspect("equal"); ax.axis("off"); plt.tight_layout()
plt.savefig("/home/rachel/AIWork/work/trigrid/trigrid.png", dpi=150)
print("saved")
