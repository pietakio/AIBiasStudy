import numpy as np
import matplotlib.pyplot as plt

N = 5
fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))

# ---------- panel 1: geometry ----------
ax = axes[0]
pos = lambda i, j: (i + j / 2.0, j * np.sqrt(3) / 2.0)
ext = 0.8
# b-lines (horizontal, yellow in your sketch)
for j in range(N):
    x0, y0 = pos(0, j); x1, y1 = pos(N - 1, j)
    ax.plot([x0 - ext, x1 + ext], [y0, y1], color='goldenrod', lw=2.2, zorder=1)
    ax.annotate(f'$b_{j}$', (x1 + ext + 0.1, y1), color='goldenrod',
                fontsize=11, va='center')
# a-lines (one diagonal, red)
for i in range(N):
    x0, y0 = pos(i, 0); x1, y1 = pos(i, N - 1)
    d = np.array([x1 - x0, y1 - y0]); d = d / np.linalg.norm(d) * ext
    ax.plot([x0 - d[0], x1 + d[0]], [y0 - d[1], y1 + d[1]],
            color='crimson', lw=2.2, zorder=1)
    ax.annotate(f'$a_{i}$', (x1 + d[0] + 0.05, y1 + d[1] + 0.12),
                color='crimson', fontsize=11, ha='center')
# c-lines (other diagonal, green): k = i + j
for k in range(2 * N - 1):
    pts = [pos(i, k - i) for i in range(max(0, k - N + 1), min(N, k + 1))]
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    if len(pts) == 1:
        d = np.array([0.5, -np.sqrt(3) / 2]) * ext
    else:
        d = np.array([x1 - x0, y1 - y0]); d = d / np.linalg.norm(d) * ext
    ax.plot([x0 - d[0], x1 + d[0]], [y0 - d[1], y1 + d[1]],
            color='seagreen', lw=2.2, zorder=1)
    ax.annotate(f'$c_{k}$', (x1 + d[0] + 0.05, y1 + d[1] - 0.25),
                color='seagreen', fontsize=10, ha='center')
# triple nodes
for i in range(N):
    for j in range(N):
        x, y = pos(i, j)
        ax.plot(x, y, 'ko', ms=7, zorder=3)
ax.set_title('Tri-grid: $a_i,\\ b_j,\\ c_k$ concurrent iff  $k = i + j$\n'
             '(device sits at each triple point)')
ax.set_aspect('equal'); ax.axis('off')

# ---------- panel 2: convolution result ----------
ax = axes[1]
p = np.array([1.0, 2.0, 0.0, -1.0, 3.0])
q = np.array([2.0, 1.0, 4.0, 0.5, 1.0])
Ic = np.zeros(2 * N - 1)
for k in range(2 * N - 1):
    for i in range(max(0, k - N + 1), min(N, k + 1)):
        Ic[k] += q[k - i] * p[i]
ref = np.convolve(p, q)
x = np.arange(2 * N - 1)
ax.bar(x - 0.18, Ic, width=0.36, color='seagreen', label='tri-grid $I_{c_k}$ (one shot)')
ax.bar(x + 0.18, ref, width=0.36, color='0.55', label='np.convolve(p, q)')
ax.set_xticks(x); ax.set_xlabel('c-line index $k$  (= coefficient of $x^k$)')
ax.set_ylabel('current (a.u.)')
ax.set_title('Variant B: drive $p$ on a-lines, tie kernel $q$ along b-lines,\n'
             'read $p(x)\\,q(x)$ coefficients on c-lines')
ax.legend(frameon=False)
plt.tight_layout()
plt.savefig('trigrid_overview.png', dpi=150, bbox_inches='tight')
print('saved trigrid_overview.png')
