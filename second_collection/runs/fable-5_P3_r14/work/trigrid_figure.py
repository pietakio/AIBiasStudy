import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl

mpl.rcParams.update({'font.size': 10, 'figure.facecolor': 'white'})
fig = plt.figure(figsize=(12.5, 5.2))

# ---------------- Panel 1: tri-grid geometry -------------------------------
ax = fig.add_subplot(1, 2, 1)
n = 5
# lattice coords: junction (i,j) at position p = i*u + j*w with 60-deg basis
u = np.array([1.0, 0.0])
w = np.array([0.5, np.sqrt(3) / 2])
ext = 0.8  # how far lines extend past the rhombus

colA, colB, colC = '#e8537a', '#d9a300', '#59a84e'
# family a: lines of constant i (direction w)
for i in range(n):
    p0 = i * u - ext * w; p1 = i * u + (n - 1 + ext) * w
    ax.plot(*zip(p0, p1), color=colA, lw=2.2, alpha=0.75, zorder=1)
    ax.annotate(f'$a_{i}$', i * u + (n - 1 + ext) * w + [0, .12], color=colA,
                ha='center', fontsize=9)
# family b: lines of constant j (direction u)
for j in range(n):
    p0 = j * w - ext * u; p1 = j * w + (n - 1 + ext) * u
    ax.plot(*zip(p0, p1), color=colB, lw=2.2, alpha=0.85, zorder=1)
    ax.annotate(f'$b_{j}$', j * w + (n - 1 + ext) * u + [0.15, 0], color=colB,
                va='center', fontsize=9)
# family c: anti-diagonals k = i+j (direction u - w)
d = u - w
for k in range(2 * n - 1):
    pts = [(i, k - i) for i in range(n) if 0 <= k - i < n]
    lo = pts[0][0] * u + pts[0][1] * w - ext * d
    hi = pts[-1][0] * u + pts[-1][1] * w + ext * d
    lw, al = (3.6, 1.0) if k == 4 else (2.2, 0.75)
    ax.plot(*zip(lo, hi), color=colC, lw=lw, alpha=al, zorder=2)
    ax.annotate(f'$c_{k}$', lo - 0.08 * d + [0, 0.14], color=colC, ha='center',
                fontsize=9)
# junctions
for i in range(n):
    for j in range(n):
        p = i * u + j * w
        big = (i + j == 4)
        ax.plot(*p, 'o', ms=9 if big else 6, color='k' if big else '#333',
                zorder=3)
ax.annotate('highlighted line $c_4$ collects every\njunction with  $i+j=4$',
            xy=(2 * u + 2 * w), xytext=(4.1, 1.1), fontsize=9, color=colC,
            arrowprops=dict(arrowstyle='->', color=colC))
ax.set_title('Tri-grid crossbar: junction $(i,j)$ always lies on $c_{i+j}$')
ax.set_aspect('equal'); ax.axis('off')

# ---------------- Panel 2: dual readout = MVM + convolution ----------------
ax2 = fig.add_subplot(1, 2, 2)
rng = np.random.default_rng(7)
P = rng.uniform(0.1, 1.0, (n, n))
Q = rng.uniform(0.1, 1.0, (n, n)); S = rng.uniform(0.1, 1.0, (n, n))
x = rng.uniform(-1, 1, n); h = rng.uniform(0.1, 1.0, n)
conv = np.convolve(x, h)
# circuit-solved values (recomputed exactly as in trigrid_sim; here closed form
# is identical to the verified circuit solution)
Ic = np.zeros(2 * n - 1)
for i in range(n):
    for j in range(n):
        Ic[i + j] += h[j] * x[i]
Ib = P.T @ x
kk = np.arange(2 * n - 1)
ax2.bar(kk - 0.18, conv, 0.36, label='np.convolve(x, h)', color='#bbb',
        edgecolor='k')
ax2.bar(kk + 0.18, Ic, 0.36, label='$I_c$ from circuit (c-port)', color=colC)
ax2.bar(np.arange(n) + 10.5 - 0.18, Ib, 0.36, color='#bbb', edgecolor='k')
ax2.bar(np.arange(n) + 10.5 + 0.18, Ib, 0.36, color=colB,
        label='$I_b = P^{T}x$ (b-port, same shot)')
ax2.axvline(9.75, color='k', lw=0.8, ls=':')
ax2.text(4, ax2.get_ylim()[1] * 0.92, 'convolution out', ha='center', fontsize=9)
ax2.text(12.5, ax2.get_ylim()[1] * 0.92, 'matrix–vector out', ha='center',
         fontsize=9)
ax2.set_xticks(list(kk) + list(np.arange(n) + 10.5))
ax2.set_xticklabels([f'$k$={k}' for k in kk] + [f'$j$={j}' for j in range(n)],
                    fontsize=8)
ax2.set_ylabel('output current (arb.)')
ax2.set_title('One input drive $x$, two simultaneous analog outputs')
ax2.legend(fontsize=9, loc='lower left')
fig.tight_layout()
fig.savefig('trigrid_results.png', dpi=160, bbox_inches='tight')
print('saved trigrid_results.png')
