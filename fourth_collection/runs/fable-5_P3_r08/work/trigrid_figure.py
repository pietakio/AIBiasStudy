import numpy as np
import matplotlib.pyplot as plt

N = 5
e1 = np.array([1.0, 0.0])                      # step along a-index
e2 = np.array([0.5, np.sqrt(3) / 2])           # step along b-index
pos = {(i, j): i * e1 + j * e2 for i in range(N) for j in range(N)}

fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.2),
                              gridspec_kw={'width_ratios': [1.15, 1]})

# -- left panel: the tri-grid geometry (Richard's highlighter colors) --
for i in range(N):   # a-lines (pink)
    p0, p1 = pos[(i, 0)], pos[(i, N - 1)]
    ax.plot(*zip(p0 - 0.45 * e2, p1 + 0.45 * e2), color='#f06a8a', lw=3, zorder=1)
for j in range(N):   # b-lines (yellow)
    p0, p1 = pos[(0, j)], pos[(N - 1, j)]
    ax.plot(*zip(p0 - 0.45 * e1, p1 + 0.45 * e1), color='#e6c619', lw=3, zorder=1)
d = e1 - e2          # c-lines (green): constant i+j antidiagonals
for s in range(2 * N - 1):
    nodes = [(i, s - i) for i in range(N) if 0 <= s - i < N]
    p0, p1 = pos[nodes[0]], pos[nodes[-1]]
    ax.plot(*zip(p0 - 0.45 * d, p1 + 0.45 * d), color='#6abf5e', lw=3, zorder=1,
            alpha=1.0 if s % N == 2 else 0.45)
for (i, j), p in pos.items():
    ax.plot(*p, 'o', color='k', ms=6, zorder=3)
ax.annotate('every node touches\n3 wires: i + j + k = const', xy=pos[(2, 2)],
            xytext=(4.6, 0.1), fontsize=10,
            arrowprops=dict(arrowstyle='->', color='k'))
ax.text(-0.1, -0.9, 'a-lines (inputs x)', color='#d1255c', fontsize=11)
ax.text(5.1, 3.9, 'b-lines (read Ax)', color='#a08a00', fontsize=11)
ax.text(-1.5, 4.0, 'c-lines (read conv)', color='#2e7d32', fontsize=11)
ax.set_title('Tri-grid: three concurrent wire families')
ax.set_aspect('equal'); ax.axis('off')

# -- right panel: physics output vs FFT circular convolution --
rng = np.random.default_rng(7)
_ = rng.uniform(0.1, 1.0, (3, N, N))           # keep rng stream aligned w/ sim
x = rng.uniform(-1, 1, N)
h = rng.uniform(0.1, 1.0, N)
ga2 = np.ones((N, N)); gb2 = np.ones((N, N))
gc2 = h[None, :] * (ga2 + gb2) / (ga2 - h[None, :])
u2 = ga2 * x[:, None] / (ga2 + gb2 + gc2)
I_c = np.zeros(N)
for i in range(N):
    for j in range(N):
        I_c[(i + j) % N] += gc2[i, j] * u2[i, j]
fftconv = np.real(np.fft.ifft(np.fft.fft(h) * np.fft.fft(x)))
w = 0.35; k = np.arange(N)
ax2.bar(k - w / 2, I_c, w, label='tri-grid currents $I_{c,k}$ (Kirchhoff)',
        color='#6abf5e')
ax2.bar(k + w / 2, fftconv, w, label=r'circular conv $(h * x)_k$ (FFT)',
        color='#444444')
ax2.set_xticks(k); ax2.set_xlabel('c-line index $k$'); ax2.set_ylabel('value')
ax2.set_title('Green wires read out a convolution — for free')
ax2.legend(frameon=False)
fig.tight_layout()
fig.savefig('trigrid.png', dpi=150, bbox_inches='tight')
print('saved trigrid.png')
