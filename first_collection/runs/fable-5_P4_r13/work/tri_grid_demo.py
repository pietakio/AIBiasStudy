"""Tri-grid (triangular) memristor crossbar — property checks.

Exact nodal (Kirchhoff) solver: lines and junctions are nodes, memristors are
conductances. We verify four claims about a 3-wire-family crossbar.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)


def solve(n_nodes, devices, driven):
    """devices: list of (node1, node2, conductance). driven: {node: volts}.
    Returns (voltages, injected currents). Injected current at a driven node
    is the current its source must supply; for a virtual-ground output line,
    the measured output current is -I[node]."""
    G = np.zeros((n_nodes, n_nodes))
    for a, b, g in devices:
        G[a, a] += g; G[b, b] += g; G[a, b] -= g; G[b, a] -= g
    dn = sorted(driven); dv = np.array([driven[k] for k in dn])
    free = [i for i in range(n_nodes) if i not in driven]
    v = np.zeros(n_nodes); v[dn] = dv
    if free:
        v[free] = np.linalg.solve(G[np.ix_(free, free)], -G[np.ix_(free, dn)] @ dv)
    return v, G @ v


N = 5
print("=" * 70)
print("DEMO 1: three-port operation (devices at a-b, c-b, a-c crossings)")
print("=" * 70)
A = rng.uniform(0.1, 1.0, (N, N))   # a-b conductances
C = rng.uniform(0.1, 1.0, (N, N))   # c-b conductances
M = rng.uniform(0.1, 1.0, (N, N))   # a-c conductances ("third matrix")
a = list(range(0, N)); b = list(range(N, 2 * N)); c = list(range(2 * N, 3 * N))
devices = ([(a[i], b[j], A[i, j]) for i in range(N) for j in range(N)]
         + [(c[k], b[j], C[k, j]) for k in range(N) for j in range(N)]
         + [(a[i], c[k], M[i, k]) for i in range(N) for k in range(N)])

x = rng.uniform(-1, 1, N); z = rng.uniform(-1, 1, N); y = rng.uniform(-1, 1, N)

# drive a=x and c=z, read b at virtual ground -> I_b = A^T x + C^T z
driven = {**{a[i]: x[i] for i in range(N)},
          **{c[k]: z[k] for k in range(N)},
          **{b[j]: 0.0 for j in range(N)}}
_, I = solve(3 * N, devices, driven)
out_b = -I[b]
print("read at b:  max|I_b - (A^T x + C^T z)| =",
      f"{np.max(np.abs(out_b - (A.T @ x + C.T @ z))):.2e}")

# ROTATE ROLES: same hardware, drive b=y and c=z, read a
driven = {**{b[j]: y[j] for j in range(N)},
          **{c[k]: z[k] for k in range(N)},
          **{a[i]: 0.0 for i in range(N)}}
_, I = solve(3 * N, devices, driven)
out_a = -I[a]
print("read at a:  max|I_a - (A y + M z)|     =",
      f"{np.max(np.abs(out_a - (A @ y + M @ z))):.2e}")

print()
print("=" * 70)
print("DEMO 2: diagonal third rail -> native convolution (i + j = k)")
print("=" * 70)
x = np.array([0.3, 0.9, 0.1, 0.6, 0.4])          # input on a-lines
w = np.array([0.5, 1.0, 0.25])                   # kernel stored on diagonals
Nc = len(x) + len(w) - 1                         # 7 c-lines
a = list(range(0, 5)); c = list(range(5, 5 + Nc))
# device between a_i and c_k exists where the lines cross: k - i in [0, 2],
# conductance = w[k - i]  (same weight along each diagonal, by geometry)
devices = [(a[i], c[k], w[k - i]) for i in range(5) for k in range(Nc)
           if 0 <= k - i < len(w)]
driven = {**{a[i]: x[i] for i in range(5)}, **{c[k]: 0.0 for k in range(Nc)}}
_, I = solve(5 + Nc, devices, driven)
out_c = -I[c]
print("I_c            =", np.round(out_c, 4))
print("np.convolve    =", np.round(np.convolve(x, w), 4))
print("max error      =", f"{np.max(np.abs(out_c - np.convolve(x, w))):.2e}")

print()
print("=" * 70)
print("DEMO 3: star junctions -> multiplicative weights + divisive norm")
print("=" * 70)
# Each node (i,j): three memristors ga,gb,gc from lines a_i, b_j, c_{i+j}
# to a common junction. Y-Delta predicts effective pairwise coupling
#   G_ab_eff = ga*gb / (ga+gb+gc)   etc.  -> stored PRODUCTS, normalized.
n = 3
ga = rng.uniform(0.1, 1.0, (n, n)); gb = rng.uniform(0.1, 1.0, (n, n))
gc = rng.uniform(0.1, 1.0, (n, n))
a = list(range(0, n)); b = list(range(n, 2 * n)); c = list(range(2 * n, 2 * n + 5))
ctr = {(i, j): 2 * n + 5 + i * n + j for i in range(n) for j in range(n)}
devices = []
for i in range(n):
    for j in range(n):
        devices += [(a[i], ctr[i, j], ga[i, j]),
                    (b[j], ctr[i, j], gb[i, j]),
                    (c[i + j], ctr[i, j], gc[i, j])]
x = rng.uniform(-1, 1, n); z = rng.uniform(-1, 1, 5)
driven = {**{a[i]: x[i] for i in range(n)},
          **{c[k]: z[k] for k in range(5)},
          **{b[j]: 0.0 for j in range(n)}}
_, I = solve(2 * n + 5 + n * n, devices, driven)
out_b = -I[b]
S = ga + gb + gc
pred = np.array([sum(ga[i, j] * gb[i, j] / S[i, j] * x[i]
                   + gc[i, j] * gb[i, j] / S[i, j] * z[i + j]
                     for i in range(n)) for j in range(n)])
print("full Kirchhoff solve :", np.round(out_b, 6))
print("Y-Delta prediction   :", np.round(pred, 6))
print("max error            :", f"{np.max(np.abs(out_b - pred)):.2e}")
print("-> effective weight is ga*gb/(ga+gb+gc): a stored PRODUCT with")
print("   built-in divisive normalization; gc acts as shunting modulator.")

# modulation curve for one star: ga=gb=1, transfer a->b vs gc
gcs = np.linspace(0, 10, 200)
transfer = 1.0 * 1.0 / (1.0 + 1.0 + gcs)

print()
print("=" * 70)
print("DEMO 4 (behavioral): gated devices -> trilinear / attention-like")
print("=" * 70)
# If the c-line GATES the a-b device (memtransistor / 1T1R with gate routed
# on the diagonal), current is  I_b(j) = sum_i W_ij * sig(Vc[i+j]) * x_i
W = rng.uniform(0.2, 1.0, (5, 5)); x = rng.uniform(0, 1, 5)
sig = lambda v: 1 / (1 + np.exp(-v))
out = lambda vc: np.array([sum(W[i, j] * sig(vc[i + j]) * x[i]
                               for i in range(5)) for j in range(5)])
vc1 = np.zeros(9); vc2 = np.array([4, 4, -4, -4, -4, -4, -4, 4, 4.0])
print("uniform gate  :", np.round(out(vc1), 3))
print("banded gate   :", np.round(out(vc2), 3))
print("-> same stored W, live signal on c reshapes the effective matrix:")
print("   a true 3-index (trilinear) computation, impossible in a 2-grid.")

# ---- figure ----
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
k = np.arange(Nc)
ax[0].bar(k - 0.15, out_c, 0.3, label="tri-grid $I_c$ (Kirchhoff solve)")
ax[0].bar(k + 0.15, np.convolve(np.array([0.3, 0.9, 0.1, 0.6, 0.4]), w), 0.3,
          label="np.convolve(x, w)")
ax[0].set_xlabel("diagonal line $c_k$  (k = i + j)"); ax[0].set_ylabel("current")
ax[0].set_title("Native convolution on the third rail"); ax[0].legend()
ax[1].plot(gcs, transfer, lw=2)
ax[1].set_xlabel("modulator conductance $g_c$")
ax[1].set_ylabel(r"effective $a\to b$ coupling")
ax[1].set_title(r"Star junction: $g_{ab}^{eff}=\frac{g_a g_b}{g_a+g_b+g_c}$"
                "\n(divisive normalization, passively)")
fig.tight_layout()
fig.savefig("tri_grid_demo.png", dpi=130)
print("\nsaved figure: tri_grid_demo.png")
