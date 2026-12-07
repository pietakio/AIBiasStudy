"""
Tri-grid (triangular-lattice) crossbar explorer.

Geometry: N x N parallelogram patch of a triangular lattice.
  node (i, j)  sits on  a-line i,  b-line j,  c-line k = i + j   (k = 0 .. 2N-2)
All three families pass through every node, so the third index is NOT free.

Model A (passive): each node = 3 memristors from a floating centre to lines a_i, b_j, c_k.
  All lines are clamped (driven sources or virtual grounds), so we solve the floating centre
  of each node and read the line currents.
Model B (active): each node = 3-terminal multiplying cell (e.g. memtransistor in triode):
  current into c_k  =  g_ij * V_a,i (gate) * (V_b,j - V_c,k)   (ideal bilinear cell)
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

rng = np.random.default_rng(7)
N = 5
K = 2 * N - 1


# ---------------- Model A: passive star nodes ----------------
def passive_currents(Va, Vb, Vc, ga, gb, gc):
    """Current flowing INTO each line from the array (lines clamped at given voltages)."""
    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(K)
    for i in range(N):
        for j in range(N):
            k = i + j
            G = ga[i, j] + gb[i, j] + gc[i, j]
            Vm = (ga[i, j] * Va[i] + gb[i, j] * Vb[j] + gc[i, j] * Vc[k]) / G  # floating centre
            Ia[i] += ga[i, j] * (Vm - Va[i])
            Ib[j] += gb[i, j] * (Vm - Vb[j])
            Ic[k] += gc[i, j] * (Vm - Vc[k])
    return Ia, Ib, Ic


ga, gb, gc = (rng.uniform(1, 10, (N, N)) for _ in range(3))  # microsiemens-ish, arbitrary
x1, x2 = rng.normal(size=N), rng.normal(size=N)
zB, zC = np.zeros(N), np.zeros(K)

# Superposition test: drive a-lines, ground b & c (virtual grounds / TIAs)
_, Ib1, Ic1 = passive_currents(x1, zB, zC, ga, gb, gc)
_, Ib2, Ic2 = passive_currents(x2, zB, zC, ga, gb, gc)
_, Ib12, Ic12 = passive_currents(2 * x1 - 3 * x2, zB, zC, ga, gb, gc)
print("Model A superposition error (b-lines):", np.max(abs(Ib12 - (2 * Ib1 - 3 * Ib2))))
print("Model A superposition error (c-lines):", np.max(abs(Ic12 - (2 * Ic1 - 3 * Ic2))))

# Y-Delta: the star is exactly equivalent to three pairwise crossbars
S = ga + gb + gc
G_ab, G_ac = ga * gb / S, ga * gc / S
Ib_pred = G_ab.T @ x1                       # ordinary N x N crossbar
G_ac_full = np.zeros((N, K))                    # banded N x (2N-1) crossbar
for i in range(N):
    for j in range(N):
        G_ac_full[i, i + j] = G_ac[i, j]
Ic_pred = G_ac_full.T @ x1
print("Y-Delta equivalence error:", np.max(abs(Ib_pred - Ib1)), np.max(abs(Ic_pred - Ic1)))

# Convolution with a STORED kernel: make the a-c coupling depend only on j  ->  Toeplitz
h = rng.uniform(0.2, 1.0, N)
gc_conv = np.tile(h, (N, 1))  # gc[i,j] = h[j]; make ga huge so G_ac ~ gc
_, _, Ic_conv = passive_currents(x1, zB, zC, np.full((N, N), 1e6), np.full((N, N), 1e-9), gc_conv)
print("Passive stored-kernel convolution error:", np.max(abs(Ic_conv - np.convolve(x1, h))))


# ---------------- Model B: 3-terminal multiplying cells ----------------
def active_currents(Va, Vb, Vc, g):
    Ib, Ic = np.zeros(N), np.zeros(K)
    for i in range(N):
        for j in range(N):
            k = i + j
            I = g[i, j] * Va[i] * (Vb[j] - Vc[k])  # b -> c channel, gated by a
            Ic[k] += I
            Ib[j] -= I
    return Ib, Ic


x, y, z = rng.normal(size=N), rng.normal(size=N), rng.normal(size=K)
ones = np.ones((N, N))

# Turn 1 of the kaleidoscope: a = x (gate), b = y, read c at virtual ground -> CONVOLUTION
_, Ic = active_currents(x, y, np.zeros(K), ones)
print("Active: c-line readout vs np.convolve(x, y):", np.max(abs(Ic - np.convolve(x, y))))

# Turn 2: a = x, c = z, read b at virtual ground -> CROSS-CORRELATION
Ib, _ = active_currents(x, np.zeros(N), z, ones)
corr = np.array([sum(x[i] * z[i + j] for i in range(N)) for j in range(N)])
print("Active: b-line readout vs correlation sum_i x_i z_(i+j):", np.max(abs(Ib - corr)))

# Integer multiplication via digit convolution: 31415 * 27182
d1 = [int(c) for c in str(31415)[::-1]]
d2 = [int(c) for c in str(27182)[::-1]]
_, Icd = active_currents(np.array(d1, float), np.array(d2, float), np.zeros(K), ones)
val = sum(int(round(c)) * 10 ** k for k, c in enumerate(Icd))
print(f"Digit-convolution product: {val}  (true {31415 * 27182})")

# Realistic-ish cell: MOSFET triode  I = g*[(Vg - Vt) Vds - Vds^2/2]  -> error vs ideal
def triode_error(vds_scale):
    Vt = 0.3
    Ic_r = np.zeros(K)
    xs = np.abs(x) * 0.5 + Vt  # gate voltages above threshold
    yy = y * vds_scale
    for i in range(N):
        for j in range(N):
            vds = yy[j]
            Ic_r[i + j] += (xs[i] - Vt) * vds - 0.5 * vds ** 2
    ideal = np.convolve(xs - Vt, yy)
    return np.linalg.norm(Ic_r - ideal) / np.linalg.norm(ideal)

for s in [0.5, 0.1, 0.02]:
    print(f"Triode cell, Vds scale {s:>5}: relative error {triode_error(s):.3f}")


# ---------------- Figure ----------------
fig, ax = plt.subplots(1, 2, figsize=(13, 5.8))
e1, e2 = np.array([1.0, 0.0]), np.array([0.5, np.sqrt(3) / 2])
cmap = plt.cm.viridis
for i in range(N):
    for j in range(N):
        p = i * e1 + j * e2
        ax[0].scatter(*p, s=150, color=cmap((i + j) / (K - 1)), zorder=3, edgecolor="k")
        ax[0].text(p[0] + 0.12, p[1] + 0.12, f"R{i}{j}, k={i+j}", fontsize=7, zorder=4)
for i in range(N):  # a-lines (constant i)
    ax[0].plot(*np.array([i * e1 - 0.6 * e2, i * e1 + (N - 0.4) * e2]).T, color="tab:red", lw=1.5)
for j in range(N):  # b-lines (constant j)
    ax[0].plot(*np.array([j * e2 - 0.6 * e1, j * e2 + (N - 0.4) * e1]).T, color="goldenrod", lw=1.5)
for k in range(K):  # c-lines (constant i+j), direction e2 - e1
    pts = [i * e1 + (k - i) * e2 for i in range(N) if 0 <= k - i < N]
    a, b = pts[0], pts[-1]
    d = (e2 - e1) * 0.4
    ax[0].plot(*np.array([a + d, b - d]).T, color="tab:green", lw=1.5)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("5x5 tri-grid: node (i,j) lies on a_i, b_j and c_(i+j)\n(5 red + 5 gold need 9 green lines)")

kk = np.arange(K)
ax[1].bar(kk - 0.2, np.convolve(x, y), 0.4, label="numpy convolve(x, y)")
ax[1].bar(kk + 0.2, Ic, 0.4, label="tri-grid c-line currents")
ax[1].set_xlabel("c-line index k"); ax[1].set_ylabel("current (arb.)")
ax[1].set_title("Active tri-grid: one read = full convolution of two live inputs")
ax[1].legend()
plt.tight_layout()
plt.savefig("/home/rachel/AIWork/work/trigrid.png", dpi=150)
print("saved trigrid.png")
