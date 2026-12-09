import numpy as np
import matplotlib.pyplot as plt

N = 5  # lines per family, indices 0..4; triple points satisfy i+j+k = N-1
u = np.array([1.0, 0.0])
v = np.array([0.5, np.sqrt(3) / 2])

fig, ax = plt.subplots(figsize=(9, 8))

pink, gold, green = "#f4647e", "#d8a500", "#58b858"

# Triple points: p = i*u + j*v  with i,j >= 0, i+j <= N-1  (k = N-1-i-j)
pts = {(i, j): i * u + j * v for i in range(N) for j in range(N) if i + j <= N - 1}

ext = 0.9  # how far lines extend beyond the device region

# family a: constant i  -> direction v   (pink)
for i in range(N):
    p0 = i * u - ext * v
    p1 = i * u + (N - 1 - i + ext) * v
    ax.plot(*zip(p0, p1), color=pink, lw=3, alpha=0.85, zorder=1)
    ax.annotate(f"$a_{i}$ ($V_{{a{i}}}$)", p1 + 0.12 * v, color=pink,
                ha="center", fontsize=11, fontweight="bold")

# family b: constant j  -> direction u   (gold)
for j in range(N):
    p0 = j * v - ext * u
    p1 = j * v + (N - 1 - j + ext) * u
    ax.plot(*zip(p0, p1), color=gold, lw=3, alpha=0.9, zorder=1)
    ax.annotate(f"$b_{j}$ ($I_{{b{j}}}$)", p1 + 0.3 * u, color=gold,
                ha="left", va="center", fontsize=11, fontweight="bold")

# family c: constant k  -> direction (v - u)   (green)
w = v - u
for k in range(N):
    start = (N - 1 - k) * u
    p0 = start - ext * w
    p1 = start + (N - 1 - k + ext) * w
    ax.plot(*zip(p0, p1), color=green, lw=3, alpha=0.85, zorder=1)
    ax.annotate(f"$c_{k}$ ($I_{{c{k}}}$)", p1 + 0.25 * w + np.array([-0.1, 0.05]),
                color=green, ha="right", fontsize=11, fontweight="bold")

# devices at triple points
for (i, j), p in pts.items():
    k = N - 1 - i - j
    ax.plot(*p, "o", ms=13, mfc="#222222", mec="white", mew=1.5, zorder=3)
    ax.annotate(f"{i}{j}{k}", p + np.array([0.09, 0.09]), fontsize=8.5,
                color="#333333", zorder=4)

ax.annotate("device $(i,j,k)$ exists where all three wires meet:\n"
            r"$i + j + k = N-1$  (here $=4$)",
            xy=(0.03, 0.025), xycoords="axes fraction", fontsize=12,
            bbox=dict(boxstyle="round,pad=0.45", fc="#fdf6e3", ec="#999999"))

ax.set_title("Tri-grid crossbar: three wire families on a triangular lattice\n"
             "(drive any family, sense or float the other two)", fontsize=13)
ax.set_aspect("equal")
ax.axis("off")
plt.tight_layout()
plt.savefig("/home/rachel/AIWork/work/tri_grid.png", dpi=160,
            bbox_inches="tight", facecolor="white")
print("saved tri_grid.png")
