#!/usr/bin/env python3
"""
Tri-grid: a three-family (triangular) resistive network, cf. Rachel's drawing.
Families:
  A : lines a_i, i = 0..N-1   (one diagonal family)
  C : lines c_k, k = 0..N-1   (other diagonal family)
  B : lines b_j, j = 0..2N-2  (horizontal family; b_j passes through every
                               A-C crossing with i + k = j  -> true triple points)

Full modified-nodal-analysis solve; wires ideal, sources have small series R,
outputs read with transimpedance (virtual-ground) sense: large G to ground.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
N  = 5
NB = 2 * N - 1
RS    = 1e-5   # source series resistance
GTIA  = 1e8    # virtual-ground sense conductance

# node indexing
A = lambda i: i
C = lambda k: N + k
B = lambda j: 2 * N + j
NNODES_WIRES = 2 * N + NB
M = lambda i, k: NNODES_WIRES + i * N + k   # star-junction centre nodes


def stamp(G, p, q, g):
    G[p, p] += g; G[q, q] += g; G[p, q] -= g; G[q, p] -= g


def stamp_to_gnd(G, I, p, g, V=0.0):
    G[p, p] += g; I[p] += g * V


def solve(G, I):
    return np.linalg.solve(G, I)


def mna_pairwise(g_ab, g_cb, g_ac, Va=None, Vc=None, b_out=True, c_out=False):
    """Pairwise junction devices: at triple point (i,k,j=i+k) three 2-terminal
    memristors a-b, c-b, a-c. Returns (I_b, I_c) read currents (None if driven)."""
    n = NNODES_WIRES
    G = np.zeros((n, n)); I = np.zeros(n)
    for i in range(N):
        for k in range(N):
            j = i + k
            stamp(G, A(i), B(j), g_ab[i, k])
            stamp(G, C(k), B(j), g_cb[i, k])
            stamp(G, A(i), C(k), g_ac[i, k])
    for i in range(N):
        stamp_to_gnd(G, I, A(i), 1 / RS, Va[i])
    if c_out:
        for k in range(N):
            stamp_to_gnd(G, I, C(k), GTIA)
    else:
        for k in range(N):
            stamp_to_gnd(G, I, C(k), 1 / RS, Vc[k])
    for j in range(NB):
        stamp_to_gnd(G, I, B(j), GTIA)
    V = solve(G, I)
    I_b = GTIA * V[[B(j) for j in range(NB)]]
    I_c = GTIA * V[[C(k) for k in range(N)]] if c_out else None
    return I_b, I_c


def mna_star(g_a, g_b, g_c, Va):
    """Star junctions: at each triple point a floating centre node with three
    memristors out to a_i, b_j, c_k.  A driven, B sensed, C grounded."""
    n = NNODES_WIRES + N * N
    G = np.zeros((n, n)); I = np.zeros(n)
    for i in range(N):
        for k in range(N):
            j = i + k
            stamp(G, A(i), M(i, k), g_a[i, k])
            stamp(G, B(j), M(i, k), g_b[i, k])
            stamp(G, C(k), M(i, k), g_c[i, k])
    for i in range(N):
        stamp_to_gnd(G, I, A(i), 1 / RS, Va[i])
    for k in range(N):
        stamp_to_gnd(G, I, C(k), 1 / RS, 0.0)   # hard ground on C (control rail)
    for j in range(NB):
        stamp_to_gnd(G, I, B(j), GTIA)
    V = solve(G, I)
    return GTIA * V[[B(j) for j in range(NB)]]


def hankel_maps(g_ab, g_cb):
    """Ideal B-port read matrices implied by the i+k=j constraint."""
    H_a = np.zeros((NB, N)); H_c = np.zeros((NB, N))
    for i in range(N):
        for k in range(N):
            H_a[i + k, i] += g_ab[i, k]
            H_c[i + k, k] += g_cb[i, k]
    return H_a, H_c


print("=" * 72)
print("E1: dual-input, single-output   I_b = H_a Va + H_c Vc   (one shot)")
g_ab = rng.uniform(0.1, 1.0, (N, N))
g_cb = rng.uniform(0.1, 1.0, (N, N))
g_ac = rng.uniform(0.1, 1.0, (N, N))
Va = rng.uniform(-1, 1, N); Vc = rng.uniform(-1, 1, N)
I_b, _ = mna_pairwise(g_ab, g_cb, g_ac, Va=Va, Vc=Vc)
H_a, H_c = hankel_maps(g_ab, g_cb)
ideal = H_a @ Va + H_c @ Vc
print("  max rel. error vs ideal:", np.max(np.abs(I_b - ideal)) / np.max(np.abs(ideal)))

print("=" * 72)
print("E2: single-input, DUAL-output: read B and C ports simultaneously")
I_b, I_c = mna_pairwise(g_ab, g_cb, g_ac, Va=Va, b_out=True, c_out=True)
ideal_b = H_a @ Va
ideal_c = g_ac.T @ Va
print("  B port  max rel. err:", np.max(np.abs(I_b - ideal_b)) / np.max(np.abs(ideal_b)))
print("  C port  max rel. err:", np.max(np.abs(I_c - ideal_c)) / np.max(np.abs(ideal_c)))

print("=" * 72)
print("E3: native convolution.  Store g_ab[i,k] = h[k]; drive A with x; read B.")
x = np.array([1.0, 2.0, 0.0, -1.0, 1.0])
h = np.array([0.5, 0.3, 0.2, 0.1, 0.4])
g_ab_conv = np.tile(h, (N, 1))
tiny = 1e-12 * np.ones((N, N))
I_b_conv, _ = mna_pairwise(g_ab_conv, tiny, tiny, Va=x, Vc=np.zeros(N))
conv = np.convolve(x, h)
print("  I_b      :", np.array2string(I_b_conv, precision=4))
print("  conv(x,h):", np.array2string(conv, precision=4))
print("  max abs diff:", np.max(np.abs(I_b_conv - conv)))

print("=" * 72)
print("E4: STAR junctions -> divisive normalisation & in-place gating")
g_a = rng.uniform(0.2, 1.0, (N, N))
g_b = rng.uniform(0.2, 1.0, (N, N))
g_c = rng.uniform(0.05, 0.8, (N, N))
Va = rng.uniform(-1, 1, N)
I_b_star = mna_star(g_a, g_b, g_c, Va)
g_eff = g_a * g_b / (g_a + g_b + g_c)          # predicted Y->Delta weight
H_eff, _ = hankel_maps(g_eff, np.zeros((N, N)))
ideal_star = H_eff @ Va
print("  max rel. err vs  W_eff = g_a g_b/(g_a+g_b+g_c):",
      np.max(np.abs(I_b_star - ideal_star)) / np.max(np.abs(ideal_star)))

# gating curve: sweep g_c on a uniform grid, measure effective weight scale
ga0 = gb0 = 0.5
gc_sweep = np.linspace(0, 10, 41)
Va_probe = np.array([1.0, 0, 0, 0, 0])
meas = []
for gc in gc_sweep:
    Ib = mna_star(ga0 * np.ones((N, N)), gb0 * np.ones((N, N)),
                  gc * np.ones((N, N)), Va_probe)
    meas.append(Ib[0] / Va_probe[0])           # junction (0,0) -> b_0 alone
meas = np.array(meas)
analytic = ga0 * gb0 / (ga0 + gb0 + gc_sweep)

# attention/mask demo: suppress all rows except i in {1,3} WITHOUT reprogramming A-B
Va_demo = np.array([0.9, 0.2, 0.7, 0.4, 0.6])
gc_open = 0.01 * np.ones((N, N))
gc_mask = 25.0 * np.ones((N, N)); gc_mask[[1, 3], :] = 0.01
Ib_open = mna_star(0.5 * np.ones((N, N)), 0.5 * np.ones((N, N)), gc_open, Va_demo)
Ib_mask = mna_star(0.5 * np.ones((N, N)), 0.5 * np.ones((N, N)), gc_mask, Va_demo)

# ---------------------------------------------------------------- figure
fig, axs = plt.subplots(2, 2, figsize=(12, 10))

ax = axs[0, 0]   # schematic
for i in range(N):      # a-lines: through (i,k), k=0..N-1
    p0 = np.array([(0 - i) / 2 - 0.4, i - 0.8]); p1 = np.array([(N - 1 - i) / 2 + 0.4, i + N - 1 + 0.8])
    ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color="crimson", lw=2, alpha=0.75)
for k in range(N):      # c-lines
    p0 = np.array([(k - 0) / 2 + 0.4, k - 0.8]); p1 = np.array([(k - (N - 1)) / 2 - 0.4, k + N - 1 + 0.8])
    ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color="forestgreen", lw=2, alpha=0.75)
for j in range(NB):     # b-lines
    ax.plot([-2.6, 2.6], [j, j], color="goldenrod", lw=2, alpha=0.75)
for i in range(N):
    for k in range(N):
        ax.plot((k - i) / 2, i + k, "ko", ms=5)
ax.set_title("tri-grid: $a_i,\\ c_k,\\ b_{i+k}$ meet at triple points\n(constraint $i+k=j$)")
ax.set_aspect(0.5); ax.axis("off")

ax = axs[0, 1]   # convolution
jj = np.arange(NB)
ax.stem(jj - 0.08, conv, linefmt="C0-", markerfmt="C0o", basefmt=" ", label="np.convolve(x,h)")
ax.stem(jj + 0.08, I_b_conv, linefmt="C3--", markerfmt="C3x", basefmt=" ", label="tri-grid $I_{b_j}$ (MNA)")
ax.set_xlabel("output line $b_j$"); ax.set_title("E3: one-shot convolution of a LIVE input\nwith a stored kernel on the anti-diagonals")
ax.legend(); ax.axhline(0, color="gray", lw=0.5)

ax = axs[1, 0]   # gating curve
ax.plot(gc_sweep, analytic, "k-", label=r"$\frac{g_a g_b}{g_a+g_b+g_c}$ (Y$\to\Delta$)")
ax.plot(gc_sweep[::4], meas[::4], "C3o", label="full circuit solve")
ax.set_xlabel("third-terminal conductance $g_c$  (C rail grounded)")
ax.set_ylabel("effective A$\\to$B weight")
ax.set_title("E4: divisive normalisation — the third wire\ngates the weight without reprogramming it")
ax.legend()

ax = axs[1, 1]   # mask demo
w = 0.38
ax.bar(jj - w / 2, Ib_open, w, label="mask off", color="C0")
ax.bar(jj + w / 2, Ib_mask, w, label="mask: only rows $i\\in\\{1,3\\}$", color="C3")
ax.set_xlabel("output line $b_j$"); ax.set_ylabel("$I_{b_j}$")
ax.set_title("E4b: in-place 'attention' via C-rail shunting")
ax.legend()

fig.tight_layout()
fig.savefig("trigrid_results.png", dpi=130)
print("saved trigrid_results.png")
