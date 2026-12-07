"""Draw the two possible tri-grid registrations: triple-point vs kagome (offset)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

a1 = np.array([1.0, 0.0]); a2 = np.array([0.5, np.sqrt(3) / 2])
n = 4
cols = {"A": "#1f77b4", "B": "#d62728", "C": "#2ca02c"}


def line_through(p, d, ax, color, lw=2.2):
    t = np.array([-0.7, 0.7 + n - 1])
    pts = p[None, :] + t[:, None] * d[None, :]
    ax.plot(pts[:, 0], pts[:, 1], color=color, lw=lw, solid_capstyle="round")


fig, axes = plt.subplots(1, 2, figsize=(11, 5.2))
for ax, offset, title in [
    (axes[0], 0.0, "(a) Triple-point registration\nall three wires meet: C index k = i + j"),
    (axes[1], 0.5, "(b) Offset (kagome) registration\npairwise crossings only: three separate crossbars"),
]:
    # A wires: parallel to a2, indexed by i ; B wires: parallel to a1, indexed by j
    for i in range(n):
        line_through(i * a1, a2, ax, cols["A"])
        ax.text(*(i * a1 - 0.95 * a2), f"A{i}", color=cols["A"], ha="center", fontsize=10)
    for j in range(n):
        line_through(j * a2, a1, ax, cols["B"])
        ax.text(*(j * a2 - 1.0 * a1), f"B{j}", color=cols["B"], ha="center", va="center", fontsize=10)
    # C wires: direction a2 - a1, passing through points with i + j = k (+ offset)
    d = a2 - a1
    for k in range(0, 2 * n - 1):
        kk = k + offset
        if kk > 2 * n - 2:
            continue
        lo = max(0.0, kk - (n - 1)); hi = min(kk, n - 1.0)
        p0 = (kk - lo) * a1 + lo * a2; p1 = (kk - hi) * a1 + hi * a2
        e0 = p0 - 0.55 * d; e1 = p1 + 0.55 * d
        ax.plot([e0[0], e1[0]], [e0[1], e1[1]], color=cols["C"], lw=2.2, solid_capstyle="round")
        lab = f"C{k}" if offset == 0 else f"C{k}'"
        ax.text(*(e0 - 0.22 * d), lab, color=cols["C"], ha="center", va="center", fontsize=9)
    # mark device sites
    for i in range(n):
        for j in range(n):
            p = i * a1 + j * a2
            if offset == 0:
                ax.plot(*p, "o", ms=9, mfc="white", mec="k", mew=1.5, zorder=5)
            else:
                ax.plot(*p, "s", ms=6, mfc="k", mec="k", zorder=5)
    if offset:
        for k in range(0, 2 * n - 2):
            kk = k + offset
            for i in range(n):          # A_i x C_k' crossings
                j = kk - i
                if 0 <= j <= n - 1:
                    ax.plot(*(i * a1 + j * a2), "s", ms=6, mfc="k", mec="k", zorder=5)
            for j in range(n):          # B_j x C_k' crossings
                i = kk - j
                if 0 <= i <= n - 1:
                    ax.plot(*(i * a1 + j * a2), "s", ms=6, mfc="k", mec="k", zorder=5)
    ax.set_title(title, fontsize=11)
    ax.set_aspect("equal"); ax.axis("off")

axes[0].plot([], [], "o", ms=9, mfc="white", mec="k", mew=1.5, label="3-wire site (stacked or 3-terminal cell)")
axes[0].legend(loc="lower center", bbox_to_anchor=(0.5, -0.08), frameon=False, fontsize=9)
axes[1].plot([], [], "s", ms=6, mfc="k", mec="k", label="2-wire site (two-terminal cell)")
axes[1].legend(loc="lower center", bbox_to_anchor=(0.5, -0.08), frameon=False, fontsize=9)
plt.tight_layout()
plt.savefig("/home/rachel/AIWork/work/trigrid_geometries.png", dpi=160, bbox_inches="tight")
print("saved")
