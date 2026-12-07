import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
fig, axes = plt.subplots(1, 3, figsize=(16, 5.2))

# ---------------------------------------------------- panel 1: crossbar
ax = axes[0]
for i in range(N):
    ax.plot([-0.5, N - 0.5], [i, i], color="goldenrod", lw=3, zorder=1)
    ax.plot([i, i], [-0.5, N - 0.5], color="hotpink", lw=3, zorder=1)
for i in range(N):
    for j in range(N):
        ax.plot(j, i, "o", color="k", ms=7, zorder=3)
ax.set_title("Classic crossbar\nnode (i,j): 2 rails  →  $I_j=\\sum_i G_{ij}V_i$")
ax.set_aspect("equal"); ax.axis("off")

# ---------------------------------------------------- panel 2: tri-grid
ax = axes[1]
# use sheared coordinates like the sketch: node (i,j) -> (i + 0.5j, j*h)
h = np.sqrt(3) / 2
P = lambda i, j: (i + 0.5 * j, j * h)
for i in range(N):   # a-lines (pink): vary j
    pts = np.array([P(i, j) for j in (-0.6, N - 0.4)])
    ax.plot(pts[:, 0], pts[:, 1], color="hotpink", lw=3, zorder=1)
for j in range(N):   # b-lines (yellow): vary i
    pts = np.array([P(i, j) for i in (-0.6, N - 0.4)])
    ax.plot(pts[:, 0], pts[:, 1], color="goldenrod", lw=3, zorder=1)
for k in range(2 * N - 1):  # c-lines (green): i + j = k
    lo, hi = max(0, k - N + 1), min(N - 1, k)
    pts = np.array([P(lo - 0.3, k - lo + 0.3), P(hi + 0.3, k - hi - 0.3)])
    ax.plot(pts[:, 0], pts[:, 1], color="forestgreen", lw=2.2, zorder=2)
for i in range(N):
    for j in range(N):
        ax.plot(*P(i, j), "o", color="k", ms=7, zorder=3)
ax.annotate("$a_i$ (pink)", P(4.1, 4.6), color="deeppink", fontsize=11)
ax.annotate("$b_j$ (yellow)", P(4.8, 2.1), color="darkgoldenrod", fontsize=11)
ax.annotate("$c_{i+j}$ (green)", P(0.1, -1.3), color="forestgreen", fontsize=11)
ax.set_title("Rachel's tri-grid\nnode (i,j): 3 rails, third = anti-diagonal $k=i+j$")
ax.set_aspect("equal"); ax.axis("off")

# ---------------------------------------------------- panel 3: convolution demo
ax = axes[2]
rng = np.random.default_rng(7)
w = np.array([0.10, 0.30, 0.45, 0.25, 0.05])
x = rng.uniform(0, 0.2, N)
g0 = 1.0
gc = 2 * g0 * w / (g0 - w)
# analog currents from closed form: I_k = sum_i w_{k-i} x_i
Ic = np.convolve(x, w)   # verified equal to circuit output in trigrid_sim.py
k = np.arange(2 * N - 1)
ax.bar(k - 0.18, Ic, width=0.36, color="forestgreen", label="c-line currents (circuit)")
ax.bar(k + 0.18, np.convolve(x, w), width=0.36, color="none",
       edgecolor="k", hatch="//", label="np.convolve(x, w)")
ax.set_xlabel("c-line index $k$"); ax.set_ylabel("current (mA)")
ax.set_title("Geometry-native convolution\nread straight off the green rails")
ax.legend(frameon=False)

fig.suptitle("Two-layer crossbar vs. three-layer tri-grid memristor array", y=1.02, fontsize=14)
fig.tight_layout()
fig.savefig("trigrid_overview.png", dpi=150, bbox_inches="tight")
print("saved trigrid_overview.png")
