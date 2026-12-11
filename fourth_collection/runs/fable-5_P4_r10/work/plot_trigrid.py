import numpy as np
import matplotlib.pyplot as plt

N = 5
e1 = np.array([1.0, 0.0])                       # c direction
e2 = np.array([np.cos(np.pi/3), np.sin(np.pi/3)])  # a direction
P = lambda i, j: i * e1 + j * e2                # node (i,j) = a_i x c_j

fig, ax = plt.subplots(figsize=(11, 8))
ext = 1.1

# a-lines (red): constant i, run along e2
for i in range(N):
    p0, p1 = P(i, -ext), P(i, N - 1 + ext)
    ax.plot(*zip(p0, p1), color='#e8475f', lw=3, alpha=0.75, zorder=1)
    ax.annotate(f'$V_{{a{i}}}$', p1 + 0.12*e2, color='#c22742', fontsize=13, ha='center')

# c-lines (green): constant j, run along e1
for j in range(N):
    p0, p1 = P(-ext, j), P(N - 1 + ext, j)
    ax.plot(*zip(p0, p1), color='#5fbf4a', lw=3, alpha=0.75, zorder=1)
    ax.annotate(f'$V_{{c{j}}}$', p0 - 0.28*e1, color='#2e8b22', fontsize=13, ha='center')

# b-lines (gold): anti-diagonals i+j=m, direction e1-e2
d = (e1 - e2) / np.linalg.norm(e1 - e2)
for m in range(2 * N - 1):
    pts = [P(i, m - i) for i in range(N) if 0 <= m - i < N]
    lo, hi = pts[0], pts[-1]
    p0, p1 = np.array(lo) - 1.0*d*(-1), np.array(hi) + 0.9*d
    p0 = np.array(lo) - 0.9*d
    ax.plot(*zip(p0, p1), color='#e6b800', lw=4, alpha=0.65, zorder=0)
    ax.annotate(f'$I_{{b{m}}}$', p1 + 0.22*d, color='#9c7f00', fontsize=12,
                ha='center', va='center')

# nodes + device labels
for i in range(N):
    for j in range(N):
        p = P(i, j)
        ax.plot(*p, 'o', color='k', ms=9, zorder=3)
        ax.annotate(f'$R_{{{i}{j}}}$', p + np.array([0.05, 0.09]), fontsize=8.5,
                    color='0.25')

ax.annotate('incidence law:  $a_i,\\ b_m,\\ c_j$ concurrent  $\\Leftrightarrow$  $m = i + j$\n'
            'each gold line reads one DIAGONAL of the weight matrix\n'
            'each green line programs one CONVOLUTION TAP',
            xy=(0.02, 0.97), xycoords='axes fraction', fontsize=12, va='top',
            bbox=dict(boxstyle='round', fc='#fffbe8', ec='#e6b800'))

ax.set_aspect('equal'); ax.axis('off')
ax.set_title("Richard's tri-grid: three-family triangular resistive array", fontsize=14)
plt.tight_layout()
plt.savefig('/home/richard/AIWork/work/tri_grid.png', dpi=150, bbox_inches='tight')
print('saved tri_grid.png')
