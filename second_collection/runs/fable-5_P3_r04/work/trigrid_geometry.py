"""Sketch the two tri-grid variants: kagome (pairwise crossings) vs
triangular lattice (triple points)."""
import numpy as np
import matplotlib.pyplot as plt

def lines(ax, angle_deg, offsets, color, label):
    th = np.radians(angle_deg)
    d = np.array([np.cos(th), np.sin(th)])      # line direction
    nrm = np.array([-np.sin(th), np.cos(th)])   # normal
    for i, c in enumerate(offsets):
        p0 = c * nrm - 3.5 * d
        p1 = c * nrm + 3.5 * d
        ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color=color, lw=2,
                label=label if i == 0 else None, alpha=0.85)

def crossings(angs_offs):
    """all pairwise intersection points of a line arrangement"""
    pts = []
    L = []
    for ang, offs in angs_offs:
        th = np.radians(ang)
        n = np.array([-np.sin(th), np.cos(th)])
        for c in offs:
            L.append((n, c))  # line: n.x = c
    for i in range(len(L)):
        for j in range(i + 1, len(L)):
            A = np.array([L[i][0], L[j][0]])
            if abs(np.linalg.det(A)) < 1e-9:
                continue
            p = np.linalg.solve(A, [L[i][1], L[j][1]])
            if np.max(np.abs(p)) < 2.6:
                pts.append(p)
    return np.array(pts)

fig, axes = plt.subplots(1, 2, figsize=(12.5, 6))
s = 1.0
offs = np.arange(-2, 3) * s

# --- Variant 1: kagome (offset third family -> pairwise crossings only) ---
ax = axes[0]
cfg1 = [(0, offs), (60, offs), (120, offs + s/2)]
lines(ax, 0,   cfg1[0][1], 'tab:red',   'family A')
lines(ax, 60,  cfg1[1][1], 'tab:blue',  'family B')
lines(ax, 120, cfg1[2][1], 'tab:green', 'family C')
pts = crossings(cfg1)
ax.scatter(pts[:, 0], pts[:, 1], s=45, c='k', zorder=5)
ax.set_title('Variant 1: kagome arrangement\nall crossings pairwise -> '
             '2-terminal memristors\n(three interleaved crossbars: '
             '$G_{AB}, G_{BC}, G_{AC}$)')

# --- Variant 2: triangular lattice (concurrent -> triple points) ---
ax = axes[1]
cfg2 = [(0, offs), (60, offs), (120, offs)]
lines(ax, 0,   offs, 'tab:red',   'family A')
lines(ax, 60,  offs, 'tab:blue',  'family B')
lines(ax, 120, offs, 'tab:green', 'family C')
pts = crossings(cfg2)
# merge near-coincident points, size by multiplicity
merged = {}
for p in pts:
    key = tuple(np.round(p, 6))
    merged[key] = merged.get(key, 0) + 1
for (x, y), m in merged.items():
    triple = m >= 3
    ax.scatter([x], [y], s=140 if triple else 45,
               c='gold' if triple else 'k',
               edgecolors='k', zorder=5)
ax.set_title('Variant 2: triangular lattice\ngold = triple points -> '
             '3-terminal memtransistors\n(gated junctions: tensor $T_{ijk}$)')

for ax in axes:
    ax.set_aspect('equal'); ax.set_xlim(-2.8, 2.8); ax.set_ylim(-2.8, 2.8)
    ax.axis('off'); ax.legend(loc='lower left', fontsize=9)

plt.suptitle('Two tri-grid geometries, two different machines', fontsize=14)
plt.tight_layout()
plt.savefig('trigrid_variants.png', dpi=150, bbox_inches='tight')
print('saved trigrid_variants.png')
