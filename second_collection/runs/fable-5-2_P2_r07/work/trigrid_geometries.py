"""Draw the two possible three-family wire arrangements side by side."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ang = np.deg2rad([90.0, 210.0, 330.0])          # wire normals, 120 deg apart
NORM = np.stack([np.cos(ang), np.sin(ang)], axis=1)
COL = ["#1f77b4", "#d62728", "#2ca02c"]
LAB = ["A (bottom)", "B (middle)", "C (top)"]
R = 3.3


def draw(ax, offsets, title):
    lines = []
    for f in range(3):
        nrm = NORM[f]
        d = np.array([-nrm[1], nrm[0]])
        for m in range(-3, 4):
            c = m + offsets[f]
            if abs(c) > R:
                continue
            h = np.sqrt(R**2 - c**2)
            p0, p1 = c * nrm - h * d, c * nrm + h * d
            ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color=COL[f], lw=2.2,
                    zorder=1 + f, label=LAB[f] if m == -3 or (m == -2 and abs(-3 + offsets[f]) > R) else None)
            lines.append((f, c))
    seen = set()
    for a in range(len(lines)):
        for b in range(a + 1, len(lines)):
            (f1, c1), (f2, c2) = lines[a], lines[b]
            if f1 == f2:
                continue
            p = np.linalg.solve(np.stack([NORM[f1], NORM[f2]]), [c1, c2])
            key = tuple(np.round(p, 6))
            if np.hypot(*p) < R - 0.15 and key not in seen:
                seen.add(key)
                ax.plot(*p, "o", ms=6, mfc="white", mec="k", mew=1.2, zorder=10)
    ax.set_title(title, fontsize=11)
    ax.set_aspect("equal")
    ax.set_xlim(-R, R)
    ax.set_ylim(-R, R)
    ax.axis("off")
    return len(seen)


fig, axes = plt.subplots(1, 2, figsize=(11, 5.8))
n1 = draw(axes[0], (0, 0, 0),
          "(a) Aligned: triangular lattice\n"
          "every crossing is a TRIPLE point  A$_i$, B$_j$, C$_k$ with $i+j+k=0$")
n2 = draw(axes[1], (0, 0, 0.5),
          "(b) Offset by half a pitch: kagome lattice\n"
          "only PAIRWISE crossings  A-B, B-C, A-C")
handles, labels = axes[0].get_legend_handles_labels()
uniq = dict(zip(labels, handles))
fig.legend(uniq.values(), uniq.keys(), loc="lower center", ncol=3, frameon=False)
fig.suptitle("Two ways three wire families at 60° can intersect", fontsize=13)
fig.tight_layout(rect=(0, 0.05, 1, 0.96))
fig.savefig("trigrid_geometries.png", dpi=160)
print("device sites drawn:", n1, "(aligned),", n2, "(offset)")
