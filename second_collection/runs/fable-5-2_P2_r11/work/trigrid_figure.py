"""Two registrations of a three-family wire grid: triple points vs. pairwise (kagome) crossings."""
import itertools
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ang = np.deg2rad([0.0, 120.0, 240.0])
normals = np.stack([np.cos(ang), np.sin(ang)], axis=1)
colors = ["#1f77b4", "#d62728", "#2ca02c"]
names = ["A", "B", "C"]
R, idx = 3.3, range(-6, 7)


def cross(a, ma, b, mb, delta):
    M = np.stack([normals[a], normals[b]])
    return np.linalg.solve(M, [ma + delta[a], mb + delta[b]])


fig, axes = plt.subplots(1, 2, figsize=(11, 6.6))
cases = [
    ("Aligned third layer: triple points\n"
     "one 3-terminal cell per point, $i+j+k=$ const", np.array([0.0, 0.0, 0.0])),
    ("Third layer shifted by half a pitch: pairwise crossings\n"
     "three 2-terminal device matrices $G^{AB}, G^{BC}, G^{CA}$", np.array([0.0, 0.0, 0.5])),
]
for ax, (title, delta) in zip(axes, cases):
    for f in range(3):
        t = np.array([-normals[f][1], normals[f][0]])
        for m in idx:
            x0 = normals[f] * (m + delta[f])
            if True:  # draw every wire; the axes limits clip the view
                ax.plot(*np.stack([x0 - 9 * t, x0 + 9 * t]).T, color=colors[f], lw=2.2,
                        label=f"family {names[f]}" if m == 0 else None, zorder=1 + f)
    triple = np.isclose(delta.sum() % 1.0, 0.0)
    if triple:
        pts = [cross(0, i, 1, j, delta) for i, j in itertools.product(idx, repeat=2)]
        ax.scatter(*np.array(pts).T, s=55, c="k", zorder=10, label="3-terminal cell")
    else:
        for (a, b), mk in zip([(0, 1), (1, 2), (2, 0)], ["o", "s", "^"]):
            pts = [cross(a, i, b, j, delta) for i, j in itertools.product(idx, repeat=2)]
            ax.scatter(*np.array(pts).T, s=38, c="k", marker=mk, zorder=10,
                       label=f"{names[a]}-{names[b]} device")
    ax.set_xlim(-R, R); ax.set_ylim(-R, R)
    ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(title, fontsize=11)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=3, fontsize=9, frameon=False)
fig.tight_layout(rect=(0, 0, 1, 0.97))
fig.savefig("trigrid_registrations.png", dpi=170)
print("saved")
