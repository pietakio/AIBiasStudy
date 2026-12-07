"""Draw the two candidate tri-grid geometries (assumed; sketch not yet seen)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
a1 = np.array([1.0, 0.0])
a2 = np.array([0.5, np.sqrt(3) / 2])
P = lambda i, j: i * a1 + j * a2
cA, cB, cC = "#1f77b4", "#d62728", "#2ca02c"
e = 0.45  # line overhang

def seg(ax, p, q, color, label=None, at=None):
    d = (q - p) / np.linalg.norm(q - p)
    p2, q2 = p - e * d, q + e * d
    ax.plot(*zip(p2, q2), color=color, lw=2, solid_capstyle="round", zorder=1)
    if label:
        pos = p2 - 0.28 * d if at is None else at
        ax.text(*pos, label, color=color, ha="center", va="center", fontsize=9)

fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.6))
for ax, off, title in [
    (axes[0], 0.0, "(a) Coincident: triple points, $k=i+j$\n"
                   "$N^2$ junctions on $N+N+(2N-1)$ wires"),
    (axes[1], 0.5, "(b) Offset (kagome): pairwise crossings only\n"
                   "three sheared crossbars $G^{AB}, G^{BC}, G^{AC}$"),
]:
    for i in range(N):   # A_i: constant i, runs along a2
        seg(ax, P(i, 0), P(i, N - 1), cA, f"$A_{i}$")
    for j in range(N):   # B_j: constant j, runs along a1
        seg(ax, P(0, j), P(N - 1, j), cB, f"$B_{j}$")
    # C lines: i + j = k + off, run along a1 - a2
    ks = range(2 * N - 1) if off == 0 else range(2 * N - 2)
    for k in ks:
        s = k + off
        lo, hi = max(0, s - (N - 1)), min(N - 1, s)
        p, q = P(hi, s - hi), P(lo, s - lo)
        if np.allclose(p, q):           # corner lines: give them some length
            d = (a2 - a1) * 0.01
            p, q = p - d, q + d
        seg(ax, p, q, cC, f"$C_{{{k}}}$")
    if off == 0:
        pts = np.array([P(i, j) for i in range(N) for j in range(N)])
        ax.scatter(*pts.T, s=55, c="k", zorder=3)
    else:
        ab = np.array([P(i, j) for i in range(N) for j in range(N)])
        ax.scatter(*ab.T, s=40, c="k", zorder=3, label="A-B crossing")
        ac, bc = [], []
        for k in ks:
            s = k + off
            for i in range(N):          # A_i meets C at j = s - i
                if 0 <= s - i <= N - 1: ac.append(P(i, s - i))
            for j in range(N):          # B_j meets C at i = s - j
                if 0 <= s - j <= N - 1: bc.append(P(s - j, j))
        ax.scatter(*np.array(ac).T, s=40, marker="s", c="purple", zorder=3,
                   label="A-C crossing")
        ax.scatter(*np.array(bc).T, s=40, marker="^", c="darkorange", zorder=3,
                   label="B-C crossing")
        ax.legend(loc="upper left", fontsize=8, frameon=False)
    ax.set_title(title, fontsize=11)
    ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout()
fig.savefig("trigrid_geometries.png", dpi=160)
