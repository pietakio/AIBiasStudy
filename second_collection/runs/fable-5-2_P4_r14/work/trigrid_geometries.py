import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

cols = {"A": "#c0392b", "B": "#2471a3", "C": "#1e8449"}
angles = {"A": 0, "B": 60, "C": 120}
n = 4

def lines(offset_C):
    out = []
    for fam, ang in angles.items():
        t = np.deg2rad(ang)
        d, nrm = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)])
        for i in range(-n, n + 1):
            s = (i + (offset_C if fam == "C" else 0)) * np.sqrt(3) / 2
            out.append((fam, nrm * s, d))
    return out

def crossings(ls):
    pts = []
    for i, (f1, p1, d1) in enumerate(ls):
        for f2, p2, d2 in ls[i + 1:]:
            if f1 == f2:
                continue
            M = np.array([d1, -d2]).T
            s = np.linalg.solve(M, p2 - p1)
            pts.append((p1 + s[0] * d1, f1 + f2))
    return pts

fig, axes = plt.subplots(1, 2, figsize=(12, 6.2))
titles = ["Coincident (triangular lattice)\nall three wires meet at every node:  a + b = c\n"
          "N$^2$ triple points, one 3-terminal device each",
          "Offset (kagome lattice)\nwires only ever cross in pairs\n"
          "3N$^2$ two-terminal devices: G$_{AB}$, G$_{BC}$, G$_{AC}$"]
pair_col = {"AB": "#7d3c98", "BC": "#117a65", "AC": "#b9770e"}
for ax, off, title in zip(axes, [0.0, 0.5], titles):
    ls = lines(off)
    for fam, p, d in ls:
        ax.plot(*np.array([p - 6 * d, p + 6 * d]).T, color=cols[fam], lw=2.2, alpha=0.85, zorder=1)
    for pt, pair in crossings(ls):
        if np.hypot(*pt) < 2.9:
            if off == 0:
                ax.scatter(*pt, s=95, color="k", zorder=3)
            else:
                ax.scatter(*pt, s=60, color=pair_col[pair], edgecolor="k", lw=0.6, zorder=3)
    ax.set_xlim(-3.1, 3.1); ax.set_ylim(-3.1, 3.1); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(title, fontsize=12)
h = [plt.Line2D([], [], color=c, lw=3, label=f"layer {f}") for f, c in cols.items()]
h += [plt.Line2D([], [], marker="o", ls="", color=c, markeredgecolor="k", label=f"{p} device")
      for p, c in pair_col.items()]
h += [plt.Line2D([], [], marker="o", ls="", color="k", label="triple point")]
fig.legend(handles=h, loc="lower center", ncol=7, frameon=False, fontsize=10)
fig.tight_layout(rect=(0, 0.05, 1, 0.96))
fig.savefig("/home/rachel/AIWork/work/trigrid_geometries.png", dpi=140)
