import numpy as np
import matplotlib.pyplot as plt

n, s = 5, 4
# three unit normals at 120 degrees (they sum to zero -> concurrency i+j+k=s)
th = [np.pi/2, np.pi/2 + 2*np.pi/3, np.pi/2 - 2*np.pi/3]
normals = [np.array([np.cos(t), np.sin(t)]) for t in th]
colors = ['#e05566', '#6abf4b', '#d9b216']   # Rachel's highlighter palette :)
names = ['a (red)', 'b (green)', 'c (yellow)']

fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.6))

ax = axes[0]
pts = [(i, j, s - i - j) for i in range(n) for j in range(n) if 0 <= s - i - j < n]
xy = {}
for (i, j, k) in pts:
    # solve x.na = i - s/3 scaled; use two of the three constraints
    M = np.array([normals[0], normals[1]])
    v = np.array([i - s/3, j - s/3])
    xy[(i, j, k)] = np.linalg.solve(M, v)
P = np.array(list(xy.values()))
for fam, (nr, col, nm) in enumerate(zip(normals, colors, names)):
    d = np.array([-nr[1], nr[0]])           # line direction
    for idx in range(n):
        offs = idx - s/3
        base = nr * offs
        ts = [np.dot(p - base, d) for p in P]
        lo, hi = min(ts) - 0.6, max(ts) + 0.6
        seg = np.array([base + lo*d, base + hi*d])
        ax.plot(seg[:, 0], seg[:, 1], color=col, lw=3, alpha=0.75,
                zorder=1, solid_capstyle='round')
ax.scatter(P[:, 0], P[:, 1], s=90, c='#222', zorder=3)
ax.set_title("Tri-grid: $a_i, b_j, c_k$ concurrent $\\Leftrightarrow$ $i+j+k=4$\n"
             "every node couples THREE wires", fontsize=11)
ax.set_aspect('equal'); ax.axis('off')
handles = [plt.Line2D([], [], color=c, lw=4, label=nm) for c, nm in zip(colors, names)]
ax.legend(handles=handles, loc='lower left', frameon=False, fontsize=9)

# panel 2: convolution mode
ax = axes[1]
rng = np.random.default_rng(3)
x, y = rng.normal(size=n), rng.normal(size=n)
Ic = np.zeros(n)
for (i, j, k) in pts:
    Ic[k] += x[i] * y[j]
conv = np.convolve(x, y)[s::-1][:n]
w = 0.38
ax.bar(np.arange(n) - w/2, Ic, width=w, color='#d9b216',
       label='tri-grid currents $I_{c_k}$ (gated nodes)')
ax.bar(np.arange(n) + w/2, conv, width=w, color='#555',
       label='np.convolve(x, y), reversed')
ax.set_xticks(range(n)); ax.set_xlabel('output wire $k$')
ax.axhline(0, color='k', lw=0.8)
ax.set_title("Geometry computes convolution:\n$I_{c_k} = \\sum_{i+j=4-k} V_{a_i} V_{b_j}$",
             fontsize=11)
ax.legend(frameon=False, fontsize=9)
plt.tight_layout()
plt.savefig('trigrid.png', dpi=150, bbox_inches='tight')
print("saved trigrid.png")
