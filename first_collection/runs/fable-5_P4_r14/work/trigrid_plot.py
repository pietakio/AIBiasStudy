import numpy as np
import matplotlib.pyplot as plt

N = 5
u = np.array([0.5, np.sqrt(3)/2])    # +i direction (c-lines run along this)
v = np.array([-0.5, np.sqrt(3)/2])   # +k direction (a-lines run along this)
P = lambda i, k: i*u + k*v

fig, ax = plt.subplots(figsize=(9, 7.5))
ext = 0.8

# a-lines (pink, i const), c-lines (green, k const), b-lines (gold, j=i+k const)
for i in range(N):
    p0, p1 = P(i, -ext), P(i, N-1+ext)
    ax.plot(*zip(p0, p1), color='#f06292', lw=2, zorder=1)
    ax.annotate(f'$a_{i}$', p0 - np.array([0, .18]), color='#c2185b', ha='center', fontsize=11)
for k in range(N):
    p0, p1 = P(-ext, k), P(N-1+ext, k)
    ax.plot(*zip(p0, p1), color='#66bb6a', lw=2, zorder=1)
    ax.annotate(f'$c_{k}$', p0 - np.array([0, .18]), color='#2e7d32', ha='center', fontsize=11)
for j in range(2*N-1):
    pts = [P(i, j-i) for i in range(N) if 0 <= j-i < N]
    lo, hi = pts[0], pts[-1]
    d = (hi - lo); d = d/np.linalg.norm(d) if np.linalg.norm(d) > 0 else np.array([1.0, 0])
    p0, p1 = lo - 1.1*d if len(pts) > 1 else lo - np.array([1.1,0]), (hi + 1.1*d if len(pts) > 1 else hi + np.array([1.1,0]))
    col, lw = ('#e6a817', 2) if j != 4 else ('#b8860b', 3.5)
    ax.plot(*zip(p0, p1), color=col, lw=lw, zorder=1)
    ax.annotate(f'$b_{j}$', p1 + np.array([.15, 0]), color='#9a6a00', va='center', fontsize=11)

# nodes; highlight the taps of b-line j=4
for i in range(N):
    for k in range(N):
        pt = P(i, k)
        if i + k == 4:
            ax.plot(*pt, 'o', ms=13, color='#4527a0', zorder=3)
            ax.annotate(f'({i},{k})', pt + np.array([0.1, 0.07]), fontsize=9, color='#4527a0')
        else:
            ax.plot(*pt, 'o', ms=7, color='k', zorder=2)

ax.set_title('Tri-grid: every crossing is a triple point ($i+j+k=$ const)\n'
             'Highlighted: the taps of $b_4$ — exactly the pairs with $i+k=4$ (a convolution lag)',
             fontsize=12)
ax.set_aspect('equal'); ax.axis('off')
plt.tight_layout()
plt.savefig('trigrid_lattice.png', dpi=150, bbox_inches='tight')
print('saved trigrid_lattice.png')
