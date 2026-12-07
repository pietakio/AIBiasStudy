"""Draw the two ways three wire families can sit in a plane."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

COL = {"A": "#1f77b4", "B": "#d62728", "C": "#2ca02c"}
s3 = np.sqrt(3)
R = 3.3  # half-width of the drawn window


def draw_family(ax, angle_deg, offsets, color, label):
    t = np.deg2rad(angle_deg)
    d = np.array([np.cos(t), np.sin(t)])
    nrm = np.array([-np.sin(t), np.cos(t)])
    for k, off in enumerate(offsets):
        p0 = off * nrm
        pts = np.array([p0 - 10 * d, p0 + 10 * d])
        ax.plot(pts[:, 0], pts[:, 1], color=color, lw=2.2,
                label=label if k == 0 else None, zorder=1)


def crossings(a1, o1, a2, o2):
    out = []
    t1, t2 = np.deg2rad(a1), np.deg2rad(a2)
    n1 = np.array([-np.sin(t1), np.cos(t1)])
    n2 = np.array([-np.sin(t2), np.cos(t2)])
    M = np.array([n1, n2])
    for u in o1:
        for v in o2:
            p = np.linalg.solve(M, [u, v])
            if np.abs(p).max() < R:
                out.append(p)
    return np.array(out)


h = s3 / 2  # spacing between parallel wires for unit lattice constant
base = h * np.arange(-6, 7)
fig, axes = plt.subplots(1, 2, figsize=(12.5, 7.4))

for ax, shift, title in [
    (axes[0], 0.0, "(1) Triple points: all three wires meet\n"
                   "sites form a triangular lattice, third index = i + j"),
    (axes[1], h / 2, "(2) Offset third family: wires cross only in pairs\n"
                     "junctions form a kagome lattice, three separate matrices"),
]:
    draw_family(ax, 60, base, COL["A"], "family A  (index i)")
    draw_family(ax, 0, base, COL["B"], "family B  (index j)")
    draw_family(ax, 120, base + shift, COL["C"], "family C  (index k)")
    if shift == 0.0:
        p = crossings(60, base, 0, base)
        ax.scatter(p[:, 0], p[:, 1], s=70, color="k", zorder=3,
                   label="three-wire site")
    else:
        for (f1, o1, f2, o2, c, lab) in [
            (60, base, 0, base, "#7f3fbf", "A-B junction"),
            (0, base, 120, base + shift, "#b8860b", "B-C junction"),
            (60, base, 120, base + shift, "#008b8b", "A-C junction"),
        ]:
            p = crossings(f1, o1, f2, o2)
            ax.scatter(p[:, 0], p[:, 1], s=45, color=c, zorder=3, label=lab)
    ax.set_xlim(-R, R); ax.set_ylim(-R, R)
    ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(title, fontsize=11)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=2,
              fontsize=9, frameon=False)

fig.suptitle("Two geometries for a three-family wire grid", fontsize=14, y=0.99)
fig.tight_layout(rect=(0, 0.03, 1, 0.95))
fig.savefig("/home/rachel/AIWork/work/trigrid_geometries.png", dpi=150, bbox_inches="tight")
print("saved")
