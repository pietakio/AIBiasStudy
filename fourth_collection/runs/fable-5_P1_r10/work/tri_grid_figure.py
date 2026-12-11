import numpy as np
import matplotlib.pyplot as plt

n = 5
a1 = np.array([1.0, 0.0])                       # along B-lines (horizontal)
a2 = np.array([np.cos(np.pi/3), np.sin(np.pi/3)])  # along A-lines
pos = lambda i, j: i*a2 + j*a1   # node (i,j); c-index k = i+j

fig, (ax, ax2) = plt.subplots(1, 2, figsize=(13, 5.5),
                              gridspec_kw={'width_ratios': [1.1, 1]})

# --- left: geometry ---
ext = 0.55
for i in range(n):   # A-lines (red): fixed i, j varies
    p0, p1 = pos(i, -ext), pos(i, n-1+ext)
    ax.plot(*zip(p0, p1), color='crimson', lw=2.5, alpha=0.75, zorder=1)
    ax.annotate(f'$a_{i}$', pos(i, -ext)-[0.22,0], color='crimson', fontsize=11)
for j in range(n):   # B-lines (gold): fixed j, i varies
    p0, p1 = pos(-ext, j), pos(n-1+ext, j)
    ax.plot(*zip(p0, p1), color='goldenrod', lw=2.5, alpha=0.8, zorder=1)
    ax.annotate(f'$b_{j}$', pos(n-1+ext, j)+[0.08,0], color='darkgoldenrod', fontsize=11)
for k in range(2*n-1):  # C-lines (green): i+j=k
    ii = [max(0, k-(n-1)), min(n-1, k)]
    p0 = pos(ii[0], k-ii[0]) + ext*(a2-a1)/np.linalg.norm(a2-a1)
    p1 = pos(ii[1], k-ii[1]) - ext*(a2-a1)/np.linalg.norm(a2-a1)
    ax.plot(*zip(p0, p1), color='forestgreen', lw=2.5, alpha=0.75, zorder=1)
    ax.annotate(f'$c_{k}$', p1-[0.1,0.3], color='forestgreen', fontsize=10)
for i in range(n):
    for j in range(n):
        ax.plot(*pos(i, j), 'ko', ms=9, zorder=3)
ax.plot(*pos(1, 2), 'o', ms=15, mfc='none', mec='blue', mew=2.5, zorder=4)
ax.annotate('triple node:\n$a_1, b_2, c_3$ meet\n$(1+2=3)$', pos(1,2)+[0.15,0.3],
            color='blue', fontsize=10)
ax.set_title('Tri-grid: every crossing is a triple point with  $i+j=k$')
ax.set_aspect('equal'); ax.axis('off')

# --- right: gated-convolver result ---
rng = np.random.default_rng(42)
u = rng.uniform(-1, 1, n); _ = rng.uniform(0.1, 1.0, n)
v = rng.uniform(0.2, 1.0, n)
I = np.zeros(2*n-1)
for i in range(n):
    for j in range(n):
        I[i+j] += u[i]*v[j]
k = np.arange(2*n-1)
ax2.bar(k-0.18, np.convolve(u, v), 0.36, label='np.convolve(u, v)',
        color='0.65')
ax2.bar(k+0.18, I, 0.36, label='tri-grid $I_{c_k}$ (one shot)',
        color='forestgreen')
ax2.axhline(0, color='k', lw=0.8)
ax2.set_xlabel('C-line index $k$'); ax2.set_ylabel('current (arb.)')
ax2.set_title('Drive $u$ on A, gate with $v$ on B $\\Rightarrow$ $u*v$ on C')
ax2.legend(frameon=False)
plt.tight_layout()
plt.savefig('/home/richard/AIWork/work/tri_grid.png', dpi=150,
            bbox_inches='tight')
print('saved tri_grid.png')
