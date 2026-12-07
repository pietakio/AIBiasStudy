import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
fig, axes = plt.subplots(1, 3, figsize=(15, 4.6))

# ---- Panel 1: geometry -------------------------------------------------
ax = axes[0]
N = 5
e1 = np.array([1.0, 0.0])                      # along b-lines
e2 = np.array([np.cos(np.pi/3), np.sin(np.pi/3)])
P = lambda i, j: i * e1 + j * e2
ext = 0.6
# a-lines (i const, vary j) — pink; b-lines (j const) — gold; c-lines (i+j=k) — green
for i in range(N):
    p0, p1 = P(i, -ext), P(i, N - 1 + ext)
    ax.plot(*zip(p0, p1), color='#f0569b', lw=2.5, alpha=0.85,
            label='a-lines  (V$_a$)' if i == 0 else None)
for j in range(N):
    p0, p1 = P(-ext, j), P(N - 1 + ext, j)
    ax.plot(*zip(p0, p1), color='#e6b800', lw=2.5, alpha=0.9,
            label='b-lines  (V$_b$)' if j == 0 else None)
for k in range(2 * N - 1):
    i_lo, i_hi = max(0, k - (N - 1)), min(N - 1, k)
    p0 = P(i_lo - ext, k - (i_lo - ext))
    p1 = P(i_hi + ext, k - (i_hi + ext))
    ax.plot(*zip(p0, p1), color='#4cae4c', lw=2.5, alpha=0.8,
            label='c-lines  (k = i+j)' if k == 0 else None)
for i in range(N):
    for j in range(N):
        ax.plot(*P(i, j), 'ko', ms=6)
ax.set_title('Tri-grid: third family indexes diagonals k = i + j')
ax.legend(loc='upper left', fontsize=9, framealpha=0.95)
ax.set_aspect('equal'); ax.axis('off')

# ---- Panel 2: convolution by geometry ---------------------------------
ax = axes[1]
N = 8
V = rng.normal(size=N)
h = rng.uniform(0.1, 1.0, size=N)
I_c = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        I_c[i + j] += h[j] * V[i]
k = np.arange(2 * N - 1)
ax.stem(k, np.convolve(h, V), linefmt='0.6', markerfmt='o',
        basefmt='k-', label='np.convolve(h, V)')
ax.plot(k, I_c, 'x', color='#d62728', ms=11, mew=2.5,
        label='c-line currents $I_{c,k}$')
ax.set_xlabel('c-line index k'); ax.set_ylabel('current / value')
ax.set_title('Mode 1: grounded-c readout = convolution\n'
             '(kernel h stored once per b-line)')
ax.legend(fontsize=9)

# ---- Panel 3: Y-node divisive normalization ---------------------------
ax = axes[2]
ga = gc = 1.0
Va = np.linspace(0, 3, 100)
for gb in [0.0, 0.5, 2.0, 8.0]:
    I = gc * (ga * Va) / (ga + gb + gc)
    ax.plot(Va, I, lw=2, label=f'$g_b$ = {gb}')
ax.set_xlabel('input $V_a$'); ax.set_ylabel('output current $I_c$')
ax.set_title('Y-node mode: passive divisive normalization\n'
             '$I_c = g_c\\, g_a V_a\\, /\\, (g_a+g_b+g_c)$')
ax.legend(title='shunt conductance', fontsize=9)

fig.tight_layout()
fig.savefig('trigrid_properties.png', dpi=150, bbox_inches='tight')
print('saved trigrid_properties.png')
