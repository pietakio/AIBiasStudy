import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
e1 = np.array([1.0, 0.0])            # b-direction (horizontal, yellow)
e2 = np.array([0.5, np.sqrt(3)/2])   # a-direction (pink)
# c-direction (green) = e2 - e1; c-line k passes through nodes with i+j=k

fig, ax = plt.subplots(figsize=(10, 8))
ext = 0.9  # how far lines stick out past the grid

def P(i, j): return i*e1 + j*e2

# b-lines (horizontal, yellow) : constant j
for j in range(N):
    p0, p1 = P(-ext, j), P(N-1+ext, j)
    ax.plot(*zip(p0, p1), color="#f5c518", lw=5, alpha=0.5, zorder=1)
    ax.plot(*zip(p0, p1), color="k", lw=1.2, zorder=2)
    ax.annotate(f"$V_{{b{j}}}$", p1 + [0.15, 0], fontsize=12, va="center")
# a-lines (pink) : constant i
for i in range(N):
    p0, p1 = P(i, -ext), P(i, N-1+ext)
    ax.plot(*zip(p0, p1), color="#ff6b81", lw=5, alpha=0.5, zorder=1)
    ax.plot(*zip(p0, p1), color="k", lw=1.2, zorder=2)
    ax.annotate(f"$V_{{a{i}}}$", p1 + [-0.05, 0.15], fontsize=12, ha="center")
# c-lines (green) : i+j = k, k = 0..2N-2
for k in range(2*N-1):
    i0, i1 = max(0, k-(N-1)), min(N-1, k)      # node range on this diagonal
    q0 = P(i1, k-i1) + ext*(e1-e2); q1 = P(i0, k-i0) + ext*(e2-e1)
    hot = (k == 4)
    ax.plot(*zip(q0, q1), color="#2ecc71", lw=7 if hot else 4,
            alpha=0.85 if hot else 0.45, zorder=1)
    ax.plot(*zip(q0, q1), color="k", lw=1.2, zorder=2)
    ax.annotate(f"$I_{{c{k}}}$", q1 + [-0.28, 0.12], fontsize=11, ha="center",
                fontweight="bold" if hot else "normal",
                color="#1e8449" if hot else "k")
# nodes + devices
for i in range(N):
    for j in range(N):
        hot = (i + j == 4)
        ax.plot(*P(i, j), "o", ms=13 if hot else 8,
                color="#c0392b" if hot else "k", zorder=3)
        if hot:
            ax.annotate(f"$G_{{{i}{j}}}$", P(i,j) + [0.10, 0.12],
                        fontsize=11, color="#c0392b", fontweight="bold")

ax.annotate("$I_{c4}=\\sum_{i+j=4} G_{ij}\\,V_{ai}$ — the geometry itself\n"
            "performs the index bookkeeping of convolution",
            xy=P(2.0, 2.0), xytext=(4.6, 0.4), fontsize=12,
            arrowprops=dict(arrowstyle="->", color="#c0392b"), color="#c0392b")
ax.set_title("Tri-grid: a-lines (pink, drive) · b-lines (yellow, program/gate) · "
             "c-lines (green, read)\nEvery c-line collects exactly the nodes with "
             "$i+j=k$  →  native convolution", fontsize=12)
ax.set_aspect("equal"); ax.axis("off")
plt.tight_layout(); plt.savefig("tri_grid.png", dpi=150)
print("saved tri_grid.png")
