"""Tri-grid exploration: lattice structure, passive (Y-star) physics, gated physics."""
import numpy as np
import matplotlib.pyplot as plt
rng = np.random.default_rng(1)
N = 5
# Rachel's labeling: R_ij = crossing of a_i and b_j. Following the drawing, the c-line through
# R_ij satisfies k = i - j + 2 (c2 runs through R00,R11,R22,R33,R44).
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print(f"triple nodes: {len(nodes)} of {N*N} a-b crossings")
print("c-line membership:")
for k in range(N):
    print(f"  c{k}:", ["R%d%d" % (i, j) for i, j, kk in nodes if kk == k])
M = np.zeros((N, N), int)
for i, j, k in nodes: M[i, j] = 1
print("a-b pattern (rows a_i, cols b_j):\n", M)

# ---------- 1. Passive: three memristors in a star at every triple node ----------
G = {n: rng.uniform(0.2, 1.0, 3) for n in nodes}       # (g_a, g_b, g_c) per node
def passive_currents(Va, Vb):
    """Drive a & b lines, hold c lines at 0 V (virtual ground). Each star centre is floating."""
    Ic = np.zeros(N)
    for (i, j, k), (ga, gb, gc) in G.items():
        vn = (ga * Va[i] + gb * Vb[j] + gc * 0.0) / (ga + gb + gc)
        Ic[k] += gc * (vn - 0.0)
    return Ic
Va, Vb = rng.normal(size=N), rng.normal(size=N)
inter = passive_currents(Va, Vb) - passive_currents(Va, 0*Vb) - passive_currents(0*Va, Vb)
print("\nPassive: interaction term I(Va,Vb)-I(Va,0)-I(0,Vb) =", np.round(inter, 12))
# Delta-equivalent matrices: G_ac[i,k] = ga*gc/sum, G_bc[j,k] = gb*gc/sum
Gac, Gbc = np.zeros((N, N)), np.zeros((N, N))
for (i, j, k), (ga, gb, gc) in G.items():
    s = ga + gb + gc; Gac[i, k] = ga * gc / s; Gbc[j, k] = gb * gc / s
print("I_c == Gac^T Va + Gbc^T Vb ?", np.allclose(passive_currents(Va, Vb), Gac.T @ Va + Gbc.T @ Vb))

# ---------- 2. Gated: a 3-terminal device (memtransistor/FeFET) between a_i and b_j, gate = c_k ----------
beta = np.ones(len(nodes))         # uniform devices -> pure convolution; make these memristive for more
Vth = 0.0
def gated_currents(x, u):
    """x on a-lines (small drain voltages, triode), b-lines at virtual ground, u = gate voltages on c."""
    Ib = np.zeros(N)
    for n, (i, j, k) in enumerate(nodes):
        Ib[j] += beta[n] * max(u[k] - Vth, 0.0) * x[i]     # triode: I ~ beta (Vgs - Vth) Vds
    return Ib
x = rng.uniform(0, 1, N); u = rng.uniform(0.2, 1, N)
Ib = gated_currents(x, u)
# expected: y_j = sum_i u[i-j+2] x[i]  -> a cross-correlation of two LIVE signals
expected = np.array([sum(u[i - j + 2] * x[i] for i in range(N) if 0 <= i - j + 2 < N) for j in range(N)])
print("\nGated: I_b =", np.round(Ib, 4))
print("       correlation of x and u =", np.round(expected, 4), " match:", np.allclose(Ib, expected))
print("       np.correlate(x,u,'same') =", np.round(np.correlate(x, u, 'same')[::-1], 4))
inter2 = gated_currents(x, u) - gated_currents(x, 0*u) - gated_currents(0*x, u)
print("       interaction term (nonzero => true product of two inputs):", np.round(inter2, 4))

# ---------- figure ----------
fig, ax = plt.subplots(1, 3, figsize=(15, 5))
e1, e2 = np.array([1, 0]), np.array([0.5, np.sqrt(3) / 2])
pos = lambda i, j: i * e1 + j * (e2 - e1) * 1.0  # not used for physics, only drawing
P = {(i, j): i * e1 + j * np.array([-0.5, np.sqrt(3) / 2]) for i in range(N) for j in range(N)}
cols = {'a': 'crimson', 'b': 'goldenrod', 'c': 'limegreen'}
for i in range(N): ax[0].plot(*np.array([P[i, 0], P[i, N - 1]]).T, color=cols['a'], lw=2)
for j in range(N): ax[0].plot(*np.array([P[0, j], P[N - 1, j]]).T, color=cols['b'], lw=2)
for k in range(N):
    pts = np.array([P[i, j] for i, j, kk in nodes if kk == k]); ax[0].plot(*pts.T, color=cols['c'], lw=2)
for (i, j), p in P.items():
    tri = (i, j, i - j + 2) in nodes
    ax[0].plot(*p, 'ko' if tri else 'o', mfc='k' if tri else 'w', mec='k', ms=9)
    ax[0].text(p[0] + .05, p[1] + .08, f"R{i}{j}", fontsize=7)
ax[0].set_title("Tri-grid: 19 triple nodes (filled), 6 a–b-only (open)"); ax[0].axis('equal'); ax[0].axis('off')
K = np.full((N, N), np.nan)
for i, j, k in nodes: K[i, j] = k
im = ax[1].imshow(K, cmap='viridis'); plt.colorbar(im, ax=ax[1], label="which c-line (k)")
for i, j, k in nodes: ax[1].text(j, i, f"c{k}", ha='center', va='center', color='w')
ax[1].set_xlabel("b_j"); ax[1].set_ylabel("a_i"); ax[1].set_title("a–b matrix: banded\neach c-wire = one diagonal")
ax[2].bar(np.arange(N) - .2, Ib, .4, label="tri-grid current I_b (gated sim)")
ax[2].bar(np.arange(N) + .2, expected, .4, label="Σ u[i−j+2]·x[i] (math)")
ax[2].set_title("Gated tri-grid = correlation of two live signals"); ax[2].legend(); ax[2].set_xlabel("output line b_j")
plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
print("saved trigrid.png")
