"""Clean rendering of Rachel's tri-grid with the k = i + j fingerprint."""
import numpy as np
import matplotlib.pyplot as plt

N, K = 5, 9
s3 = np.sqrt(3) / 2
pos = lambda i, j: (i + j / 2, j * s3)  # node (i,j) on triangular lattice

fig, (ax, ax2) = plt.subplots(1, 2, figsize=(13.5, 6),
                              gridspec_kw={"width_ratios": [1.25, 1]})

RED, YEL, GRN = "#e0485a", "#d4a400", "#4a9e4a"

# wire families
for i in range(N):  # red a-lines: constant i, direction of increasing j (60°)
    (x0, y0), (x1, y1) = pos(i, -0.6), pos(i, N - 0.4)
    ax.plot([x0, x1], [y0, y1], color=RED, lw=2.4, zorder=1)
    ax.annotate(f"$V_{{a{i}}}$", pos(i, N - 0.4), textcoords="offset points",
                xytext=(2, 8), color=RED, fontsize=11, ha="center")
for j in range(N):  # yellow b-lines: horizontal
    (x0, y0), (x1, y1) = pos(-0.6, j), pos(N - 0.4, j)
    ax.plot([x0, x1], [y0, y1], color=YEL, lw=2.4, zorder=1)
    ax.annotate(f"$I_{{b{j}}}$", pos(N - 0.4, j), textcoords="offset points",
                xytext=(10, 0), color=YEL, fontsize=11, va="center")
for k in range(K):  # green c-lines: i + j = k, direction (1/2, -s3) (-60°)
    ii = [i for i in range(N) if 0 <= k - i < N]
    (x0, y0) = pos(ii[0] - 0.35, k - ii[0] + 0.35)
    (x1, y1) = pos(ii[-1] + 0.35, k - ii[-1] - 0.35)
    ax.plot([x0, x1], [y0, y1], color=GRN, lw=2.4, zorder=1)
    ax.annotate(f"$I_{{c{k}}}$", (x1, y1), textcoords="offset points",
                xytext=(0, -14), color=GRN, fontsize=10, ha="center")

# nodes
for i in range(N):
    for j in range(N):
        ax.plot(*pos(i, j), "o", color="#222", ms=6, zorder=3)

# highlight node (2,1): three wires, one triple junction
hi, hj = 2, 1
hx, hy = pos(hi, hj)
ax.plot(hx, hy, "o", ms=16, mfc="none", mec="#7b2d8b", mew=2.5, zorder=4)
ax.annotate("node $(i{=}2,\\ j{=}1)$\nlies on green line $k = i{+}j = 3$",
            (hx, hy), textcoords="offset points", xytext=(55, -52),
            fontsize=10.5, color="#7b2d8b",
            arrowprops=dict(arrowstyle="->", color="#7b2d8b"))

ax.set_title("Tri-grid: three wire families, triple junctions on $k=i+j$",
             fontsize=12)
ax.set_aspect("equal"); ax.axis("off")

# --- right panel: the convolution demo -----------------------------------
rng = np.random.default_rng(42)
_ = rng.uniform(0.1, 1.0, (N, N)); _ = rng.uniform(0.1, 1.0, (N, N))
_ = rng.uniform(0.1, 1.0, (N, N))
x = rng.uniform(0.0, 0.5, N)
h = rng.uniform(0.1, 1.0, N)
I_c = np.array([sum(h[k - i] * x[i] for i in range(N) if 0 <= k - i < N)
                for k in range(K)])
conv = np.convolve(x, h)
w = 0.38
ax2.bar(np.arange(K) - w / 2, I_c, w, color=GRN, label="green-line currents $I_c$")
ax2.bar(np.arange(K) + w / 2, conv, w, color="#999",
        label="np.convolve(x, h)")
ax2.set_xlabel("green line index $k$"); ax2.set_ylabel("current (a.u.)")
ax2.set_title("Geometry computes convolution:\n$I_c[k]=\\sum_{i+j=k} h_j x_i = (h*x)[k]$",
              fontsize=12)
ax2.legend(frameon=False)
ax2.spines[["top", "right"]].set_visible(False)

fig.tight_layout()
fig.savefig("trigrid.png", dpi=160, bbox_inches="tight")
print("saved trigrid.png")
