import numpy as np
import matplotlib.pyplot as plt

n = 5
# axial coords: node (i,j) at i*u + j*v
u = np.array([1.0, 0.0])
v = np.array([np.cos(np.pi / 3), np.sin(np.pi / 3)])

fig, axes = plt.subplots(1, 2, figsize=(13.5, 6.2))

# ---- left: the tri-grid, Rachel's highlighter colors ----
ax = axes[0]
pink, gold, green = "#f2528c", "#e0b400", "#52b848"
ext = 0.65
for i in range(n):   # A lines: constant i, direction v (pink)
    p0 = i * u - ext * v; p1 = i * u + (n - 1 + ext) * v
    ax.plot(*zip(p0, p1), color=pink, lw=3, alpha=0.85, zorder=1)
    ax.annotate(f"$a_{i}$ ($Va_{i}$)", p1 + 0.22 * v / np.linalg.norm(v),
                color=pink, ha="center", fontsize=10)
for j in range(n):   # B lines: constant j, direction u (gold)
    p0 = j * v - ext * u; p1 = j * v + (n - 1 + ext) * u
    ax.plot(*zip(p0, p1), color=gold, lw=3, alpha=0.9, zorder=1)
    ax.annotate(f"$b_{j}$", p1 + [0.25, 0], color="#a08000", va="center", fontsize=10)
w_hat = (v - u) / np.linalg.norm(v - u)  # C lines: constant k=i+j (green)
for k in range(2 * n - 1):
    pts = [(i * u + j * v) for i in range(n) for j in range(n) if i + j == k]
    top, bot = pts[0], pts[-1]               # +w end, -w end
    p_top = top + ext * w_hat                # extend OUTWARD past both ends
    p_bot = bot - ext * w_hat
    ax.plot(*zip(p_bot, p_top), color=green, lw=3, alpha=0.85, zorder=1)
    ax.annotate(f"$c_{k}$", p_bot - 0.28 * w_hat, color=green,
                ha="center", va="center", fontsize=10)
for i in range(n):
    for j in range(n):
        p = i * u + j * v
        ax.plot(*p, "o", color="k", ms=7, zorder=3)
ax.annotate("every node: $i+j=k$\n(the convolution constraint)",
            (0.98, 0.03), xycoords="axes fraction", ha="right", fontsize=11,
            style="italic")
ax.set_title("Tri-grid: three concurrent line families", fontsize=12)
ax.set_aspect("equal"); ax.axis("off")

# ---- right: convolution demo on the c-lines ----
ax = axes[1]
rng = np.random.default_rng(7)
x = rng.uniform(-1, 1, n); y = rng.uniform(-1, 1, n)
z = np.convolve(x, y)
k = np.arange(2 * n - 1)
ax.bar(k - 0.18, z, width=0.36, color=green, label=r"tri-grid $I_{c_k}$")
ax.plot(k + 0.18, z, "o", color="k", ms=6, label="np.convolve(x, y)")
ax.axhline(0, color="gray", lw=0.8)
ax.set_xticks(k); ax.set_xticklabels([f"$c_{kk}$" for kk in k])
ax.set_ylabel("output current (a.u.)")
ax.set_title("Active nodes (gate on A): $I_{c_k} \\propto \\sum_{i+j=k} x_i\\,y_j$\n"
             "= live convolution of two electrical inputs", fontsize=12)
ax.legend(frameon=False)

fig.suptitle("Rachel's triangular memristor grid — geometry is the algebra", fontsize=14)
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid_analysis.png", dpi=150, bbox_inches="tight")
print("saved trigrid_analysis.png")
