"""Draw the two possible tri-grid geometries: concurrent (triple points) and offset (kagome)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

n = 5
s = np.sqrt(3) / 2
cols = {"A": "#1f77b4", "B": "#d62728", "C": "#2ca02c"}


def pt(a, b):
    """Skewed lattice coordinates -> plane. A wires: a = const, B wires: b = const."""
    return np.array([a + 0.5 * b, s * b])


def draw(ax, shift, title):
    lo, hi = -0.6, n - 0.4
    for a in range(n):                                  # A family
        p, q = pt(a, lo), pt(a, hi)
        ax.plot(*zip(p, q), color=cols["A"], lw=2.5, zorder=1)
        ax.text(*(pt(a, lo) + [-0.1, -0.3]), f"A{a}", color=cols["A"], ha="center", fontsize=8)
    for b in range(n):                                  # B family
        p, q = pt(lo, b), pt(hi, b)
        ax.plot(*zip(p, q), color=cols["B"], lw=2.5, zorder=2)
        ax.text(*(pt(lo, b) + [-0.3, 0]), f"B{b}", color=cols["B"], ha="right", va="center", fontsize=8)
    for c in range(2 * n - 1):                          # C family: a + b = c + shift
        cc = c + shift
        a0, a1 = max(lo, cc - hi), min(hi, cc - lo)
        if a1 <= a0:
            continue
        p, q = pt(a0, cc - a0), pt(a1, cc - a1)
        ax.plot(*zip(p, q), color=cols["C"], lw=2.5, zorder=3)
        ax.text(*(q + [0.2, -0.2]), f"C{c}", color=cols["C"], ha="center", fontsize=8)
    for a in range(n):
        for b in range(n):
            if shift == 0:                              # one stacked site per triple point
                ax.plot(*pt(a, b), "o", color="k", ms=7, zorder=5)
            else:                                       # three distinct pairwise junctions
                ax.plot(*pt(a, b), "o", color="#9467bd", ms=6, zorder=5)
    if shift != 0:
        for c in range(2 * n - 1):
            cc = c + shift
            for a in range(n):                          # A-C junctions
                b = cc - a
                if lo < b < hi:
                    ax.plot(*pt(a, b), "s", color="#17becf", ms=6, zorder=5)
            for b in range(n):                          # B-C junctions
                a = cc - b
                if lo < a < hi:
                    ax.plot(*pt(a, b), "^", color="#ff7f0e", ms=6, zorder=5)
    ax.set_title(title, fontsize=10)
    ax.set_aspect("equal")
    ax.axis("off")


fig, axes = plt.subplots(1, 2, figsize=(12, 5.2))
draw(axes[0], 0, "Layout 1: concurrent (triangular lattice)\n"
     "all three wires meet at each site; wire C$_c$ visits sites with a + b = c")
draw(axes[1], 0.5, "Layout 2: offset (kagome lattice)\n"
     "only pairwise crossings: A-B (circle), A-C (square), B-C (triangle)")
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid_layouts.png", dpi=140)
print("saved")
