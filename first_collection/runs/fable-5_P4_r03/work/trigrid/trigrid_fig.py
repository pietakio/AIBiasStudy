"""Clean rendering of Rachel's tri-grid, with the concurrency constraint highlighted."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
s3 = np.sqrt(3) / 2
def node(i, j):            # a_i ∧ c_j ; lies on b-line k=i+j (same y)
    return np.array([(i - j) * 0.5, (i + j) * s3])

fig, ax = plt.subplots(figsize=(9.5, 8))
ext = 0.9  # how far lines extend past the rhombus

# a-lines (constant i, direction of increasing j): color like her pink
for i in range(N):
    p0, p1 = node(i, -ext), node(i, N - 1 + ext)
    ax.plot(*zip(p0, p1), color="#e8537a", lw=2, zorder=1)
    ax.annotate(f"$a_{i}$ ($V_{{a{i}}}$)", node(i, -ext) + [0.06, -0.10],
                color="#c23", fontsize=11, ha="left")
# c-lines (constant j): green
for j in range(N):
    p0, p1 = node(-ext, j), node(N - 1 + ext, j)
    ax.plot(*zip(p0, p1), color="#3fa34d", lw=2, zorder=1)
    ax.annotate(f"$c_{j}$ ($V_{{c{j}}}$)", node(-ext, j) + [-0.33, -0.10],
                color="#2a7", fontsize=11)
# b-lines (constant k=i+j): horizontal, gold
K = 2 * N - 1
for k in range(K):
    y = k * s3
    xs = [node(i, k - i)[0] for i in range(N) if 0 <= k - i < N]
    ax.plot([min(xs) - 1.3, max(xs) + 1.3], [y, y], color="#e3b505", lw=3,
            alpha=0.85, zorder=0)
    ax.annotate(f"$b_{k}$:  $I_b[{k}]$", (max(xs) + 1.35, y), color="#9a7b00",
                fontsize=11, va="center")

# nodes
for i in range(N):
    for j in range(N):
        ax.plot(*node(i, j), "ko", ms=7, zorder=3)

# highlight one concurrency: a_3, c_1 -> b_4
hl = node(3, 1)
ax.plot(*hl, "o", ms=16, mfc="none", mec="#5533cc", mew=2.5, zorder=4)
ax.annotate("$a_3 \\wedge c_1 \\wedge b_4$\n$k=i+j$", hl + [0.14, 0.10],
            color="#5533cc", fontsize=12)

ax.set_title("Tri-grid: three wire families, concurrency  $k=i+j$\n"
             "every node sits on exactly one line of each family  →  "
             "the geometry *is* the convolution tensor  $T_{kij}=\\delta_{k,i+j}$",
             fontsize=12)
ax.set_aspect("equal"); ax.axis("off")
plt.tight_layout()
plt.savefig("trigrid.png", dpi=150, bbox_inches="tight")
print("saved trigrid.png")
