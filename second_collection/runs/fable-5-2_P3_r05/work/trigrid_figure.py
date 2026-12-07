import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
e1 = np.array([1.0, 0.0]); e2 = np.array([0.5, np.sqrt(3) / 2])
P = lambda a, b: a * e1 + b * e2          # vertex (a, b) of the rhombus patch
cA, cB, cK = "#c0392b", "#2471a3", "#1e8449"
fig, axes = plt.subplots(1, 2, figsize=(13, 6.2))

def draw(ax, offset):
    pad = 0.45
    for a in range(N):                     # A family: fixed a
        p, q = P(a, -pad), P(a, N - 1 + pad)
        ax.plot(*zip(p, q), color=cA, lw=2.2, zorder=1)
        ax.text(*(p - [0.12, 0.22]), f"a={a}", color=cA, ha="center", fontsize=9)
    for b in range(N):                     # B family: fixed b
        p, q = P(-pad, b), P(N - 1 + pad, b)
        ax.plot(*zip(p, q), color=cB, lw=2.2, zorder=1)
        ax.text(*(p - [0.32, 0.0]), f"b={b}", color=cB, ha="right", va="center", fontsize=9)
    for k in range(2 * N - 1):             # K family: fixed a + b = k (shifted if offset)
        s = k + offset
        a0, a1 = max(0, k - (N - 1)), min(N - 1, k)
        p, q = P(a1 + pad + offset / 2, s - a1 - pad - offset / 2), P(a0 - pad + offset / 2, s - a0 + pad - offset / 2)
        ax.plot(*zip(p, q), color=cK, lw=2.2, zorder=1)
        ax.text(*(p + [0.16, -0.16]), f"k={k}", color=cK, fontsize=9)
    if not offset:
        for a in range(N):
            for b in range(N):
                ax.plot(*P(a, b), "o", color="k", ms=8, zorder=3)
    else:
        for a in range(N):
            for b in range(N):
                ax.plot(*P(a, b), "o", color="#7d3c98", ms=5, zorder=3)      # A-B crossings
    ax.set_aspect("equal"); ax.axis("off")

draw(axes[0], 0)
axes[0].set_title("Coincident: three wires through every vertex\n"
                  "vertex (a, b) lies on exactly one third-family wire, k = a + b\n"
                  f"{N}+{N}+{2*N-1} wires, {N*N} triple points", fontsize=11)
draw(axes[1], 0.5)
axes[1].set_title("Offset (kagome): wires only ever cross in pairs\n"
                  "three separate matrices: A-B, B-K, K-A\n"
                  "(purple dots = A-B crossings; the other two sets sit beside them)", fontsize=11)
plt.tight_layout(); plt.savefig("trigrid_geometries.png", dpi=140)
