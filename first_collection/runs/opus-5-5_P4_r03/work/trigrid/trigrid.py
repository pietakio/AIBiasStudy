"""Tri-grid (triangular-lattice) crossbar: index geometry + gated-cell simulation.

Rachel's labeling: vertex R_ab = a-line (red) ∩ b-line (yellow); green c-line through it
satisfies c = a - b + 2  (equivalently a = b + c - 2).
Cell model: memristor G_ab between a-line and b-line, access transistor gated by c-line.
Input on c = pulse width T_c (>=0), input on a or b = voltage. Charge = G * V * T.
"""
import numpy as np, matplotlib.pyplot as plt
rng = np.random.default_rng(1)

# ---------- 1. geometry of the hand-drawn N=5 hexagon ----------
N = 5
verts = [(a, b, a - b + 2) for a in range(N) for b in range(N) if 0 <= a - b + 2 < N]
print(f"N={N}: {len(verts)} triple points (hexagon), vs {N*N} in a square crossbar")
for b in reversed(range(N)):
    print(f"  b{b}: " + "  ".join(f"R{a}{b}(c{c})" for a, bb, c in verts if bb == b))

# ---------- 2. toroidal tri-grid as an analog HRR binder/unbinder ----------
def trigrid_read_a(G, Vb, Tc):
    """Drive b-lines with voltages, gate c-lines with pulse widths, integrate charge on a-lines.
    Torus: a = b + c (mod n). Q_a = sum_b G[a,b] Vb[b] Tc[(a-b)%n]  -> circular CONVOLUTION."""
    n = len(Vb); Q = np.zeros(n)
    for a in range(n):
        for b in range(n):
            Q[a] += G[a, b] * Vb[b] * Tc[(a - b) % n]
    return Q

def trigrid_read_b(G, Va, Tc):
    """Drive a-lines, gate c-lines, integrate on b-lines -> circular CORRELATION."""
    n = len(Va); Q = np.zeros(n)
    for a in range(n):
        for b in range(n):
            Q[b] += G[a, b] * Va[a] * Tc[(a - b) % n]
    return Q

def signed(fn, G, V, T):
    # pulse widths can't be negative: run two passes (T+ and T-) and subtract
    return fn(G, V, np.clip(T, 0, None)) - fn(G, V, np.clip(-T, 0, None))

n = 256
cos = lambda x, y: x @ y / np.linalg.norm(x) / np.linalg.norm(y)
G_ideal = np.ones((n, n))
G_noisy = 1 + 0.05 * rng.standard_normal((n, n))   # 5% device-to-device variation

keys = rng.standard_normal((4, n)) / np.sqrt(n)
vals = rng.standard_normal((4, n)) / np.sqrt(n)

# sanity: ideal array == numpy FFT circular convolution
ref = np.real(np.fft.ifft(np.fft.fft(keys[0]) * np.fft.fft(vals[0])))
print("\nmax |trigrid - FFT conv| =", np.abs(signed(trigrid_read_a, G_ideal, vals[0], keys[0]) - ref).max())

results = {}
for label, G in [("ideal", G_ideal), ("5% G noise", G_noisy)]:
    memory = sum(signed(trigrid_read_a, G, vals[i], keys[i]) for i in range(4))   # bind & superpose
    probe = signed(trigrid_read_b, G, memory, keys[2])                             # unbind with key 2
    sims = [cos(probe, v) for v in vals]
    results[label] = sims
    print(f"{label:12s} similarity of unbound vector to stored values:", np.round(sims, 3))

# ---------- 3. figure ----------
fig, ax = plt.subplots(1, 3, figsize=(16, 5.2))
h = np.sqrt(3) / 2
def tri_xy(a, b):  # c-lines go up-right at 60deg, b-lines horizontal
    c = a - b + 2
    return c + b * 0.5, b * h
for a, b, c in verts:
    x, y = tri_xy(a, b); ax[0].plot(x, y, 'ko', ms=4)
    ax[0].text(x + .05, y + .06, f"{a}{b}{c}", fontsize=7)
for a in range(N):
    p = [tri_xy(a, b) for b in range(N) if 0 <= a - b + 2 < N]; ax[0].plot(*zip(*p), color='crimson', lw=2, alpha=.6)
for b in range(N):
    p = [tri_xy(a, b) for a in range(N) if 0 <= a - b + 2 < N]; ax[0].plot(*zip(*p), color='gold', lw=2, alpha=.8)
for c in range(N):
    p = [tri_xy(a, a - c + 2) for a in range(N) if 0 <= a - c + 2 < N]; ax[0].plot(*zip(*p), color='limegreen', lw=2, alpha=.7)
ax[0].set_title("Your hexagon: labels 'abc', constraint a = b + c − 2"); ax[0].set_aspect('equal'); ax[0].axis('off')

for a, b, c in verts:
    ax[1].plot(a, b, 'ko', ms=5)
for a in range(N): ax[1].axvline(a, color='crimson', alpha=.4, lw=2)
for b in range(N): ax[1].axhline(b, color='gold', alpha=.6, lw=2)
for c in range(N): ax[1].plot([c - 2 + 0, c - 2 + 6], [0, 6], color='limegreen', lw=2, alpha=.6)
ax[1].set_xlim(-.5, 4.5); ax[1].set_ylim(-.5, 4.5); ax[1].set_aspect('equal')
ax[1].set_xlabel("a (red)"); ax[1].set_ylabel("b (yellow)")
ax[1].set_title("Same thing, sheared: a crossbar + diagonal lines\n(green c-lines index the difference a − b)")

w = 0.38; x = np.arange(4)
for k, (lab, s) in enumerate(results.items()):
    ax[2].bar(x + (k - .5) * w, s, w, label=lab)
ax[2].set_xticks(x, [f"value {i}" for i in range(4)]); ax[2].axhline(0, color='k', lw=.5)
ax[2].set_ylabel("cosine similarity"); ax[2].legend()
ax[2].set_title(f"Toroidal tri-grid, n={n}: bind 4 pairs (read red),\nunbind with key 2 (read yellow)")
plt.tight_layout(); plt.savefig("trigrid/trigrid.png", dpi=130)
print("saved trigrid/trigrid.png")
