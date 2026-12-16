"""
Tri-grid (triangular 3-layer crossbar) analysis.

Geometry follows the hand drawing:
  a-lines (red, Va0..Va4)   run upper-left -> lower-right
  b-lines (yellow, Vb0..Vb4) horizontal
  c-lines (green, Vc0..Vc4)  run lower-left -> upper-right
Node R_ij = crossing of a_i and b_j.  In a true triangular lattice the c-line
through that point is fixed:  k = i - j + 2.  Only |i-j| <= 2 has a c-line,
which gives the 19-node shaded hexagon (hexagonal number 1+6+12).
"""
import numpy as np
import matplotlib.pyplot as plt

N = 5
rng = np.random.default_rng(0)

nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if abs(i - j) <= 2]
print(f"triple nodes: {len(nodes)}  (a-b crossings total: {N*N})")

# wire indexing: a0..a4 -> 0..4, b -> 5..9, c -> 10..14
A = lambda i: i
B = lambda j: N + j
C = lambda k: 2 * N + k
W = 3 * N


def solve(G, driven, Vd):
    """Nodal analysis. G: WxW symmetric conductance (off-diagonal = device
    conductance between wires). driven: list of wire ids with fixed voltage.
    Returns all wire voltages and the current *injected by the source* into
    each driven wire (equivalently, current read by a TIA)."""
    L = np.diag(G.sum(1)) - G                    # graph Laplacian
    f = [w for w in range(W) if w not in driven]
    V = np.zeros(W)
    V[driven] = Vd
    if f:
        V[f] = np.linalg.solve(L[np.ix_(f, f)], -L[np.ix_(f, driven)] @ Vd)
    I = L @ V
    return V, I


# ---------------------------------------------------------------- 1. passive pairwise devices
G = np.zeros((W, W))
gab, gbc, gac = {}, {}, {}
for i, j, k in nodes:
    for (p, q, store) in [(A(i), B(j), gab), (B(j), C(k), gbc), (A(i), C(k), gac)]:
        g = rng.uniform(1e-6, 1e-4)              # 10 kOhm .. 1 MOhm
        G[p, q] = G[q, p] = g
        store[(p, q)] = g

# Mode 1 (the drawing's labelling): drive a, hold b and c at virtual ground, read Ib, Ic
drv = [A(i) for i in range(N)] + [B(j) for j in range(N)] + [C(k) for k in range(N)]
x = rng.uniform(-0.2, 0.2, N)
V, I = solve(G, drv, np.r_[x, np.zeros(2 * N)])
Gab = G[np.ix_(range(N), range(N, 2 * N))]
Gac = G[np.ix_(range(N), range(2 * N, 3 * N))]
print("\nMode 1: drive a, b & c at virtual ground")
print("  Ib == -Gab^T x ?", np.allclose(I[N:2*N], -Gab.T @ x))
print("  Ic == -Gac^T x ?", np.allclose(I[2*N:], -Gac.T @ x))
bc_current = sum(g * (V[p] - V[q]) for (p, q), g in gbc.items())
print("  total current through b-c devices:", bc_current, "-> those 19 devices are idle")
print("  Gab sparsity (banded |i-j|<=2):\n", (Gab > 0).astype(int))

# Mode 2: drive a, ground b, let c FLOAT  -> c becomes a hidden layer
drv2 = [A(i) for i in range(N)] + [B(j) for j in range(N)]
def mode2(x):
    return solve(G, drv2, np.r_[x, np.zeros(N)])[1][N:2*N]
x1, x2 = rng.uniform(-.2, .2, N), rng.uniform(-.2, .2, N)
print("\nMode 2: drive a, ground b, float c")
print("  superposition holds (linear in inputs)?",
      np.allclose(mode2(2*x1 - 3*x2), 2*mode2(x1) - 3*mode2(x2)))
# Kron reduction prediction
Gbc = G[np.ix_(range(N, 2*N), range(2*N, 3*N))]
Dc = np.diag(G[2*N:, :].sum(1))
Geff = Gab + Gac @ np.linalg.inv(Dc) @ Gbc.T
print("  Ib == -(Gab + Gac Dc^-1 Gcb)^T x  (Schur complement)?",
      np.allclose(mode2(x1), -Geff.T @ x1))
print("  effective a->b matrix now FULL? nonzeros:", int((np.abs(Geff) > 1e-15).sum()), "/ 25")

# reciprocity: transfer matrix is symmetric
T = np.array([solve(G, drv2, np.r_[np.eye(2*N)[m]])[1][:2*N] for m in range(2*N)])
print("  reciprocity (transfer matrix symmetric)?", np.allclose(T, T.T))

# ---------------------------------------------------------------- 2. one 3-terminal 'Y' blob per node
# star with a hidden centre node == delta of 3 conductances (star-mesh transform)
ga, gb, gc = 3e-5, 5e-5, 2e-5
S = ga + gb + gc
print("\nY-junction == delta with g_ab=ga*gb/S etc. (only 3 params, all coupled):",
      dict(g_ab=ga*gb/S, g_bc=gb*gc/S, g_ac=ga*gc/S))

# ---------------------------------------------------------------- 3. multiplicative 3-terminal nodes
# Memtransistor / FET in triode: gate = a_i, channel between b_j and c_k
#   I_node = w_ij * (V_a - V_t) * (V_b - V_c)        (small V_ds)
# Hold c at virtual ground, drive a with x (above V_t), b with y:
def tri_mult(x, y, w):
    Ic = np.zeros(N)
    for i, j, k in nodes:
        Ic[k] += w[i, j] * x[i] * y[j]
    return Ic

x = rng.uniform(0, 1, N)
y = rng.uniform(-1, 1, N)
Ic = tri_mult(x, y, np.ones((N, N)))
full = np.correlate(x, y, mode="full")           # lags -(N-1)..(N-1)
lags = np.arange(-(N-1), N)
print("\nMultiplicative nodes, uniform weights:")
print("  Ic_k            :", np.round(Ic, 4))
print("  corr(x,y) lag-2..2:", np.round(full[np.abs(lags) <= 2], 4))
print("  equal?", np.allclose(Ic, full[np.abs(lags) <= 2]))

# ---------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 2, figsize=(13, 5.5))
pos = lambda i, j: (i - 0.5 * j, j * np.sqrt(3) / 2)
cols = {'a': 'crimson', 'b': 'goldenrod', 'c': 'green'}
for i in range(N):
    p0, p1 = pos(i, -0.6), pos(i, N - 0.4)
    ax[0].plot([p0[0], p1[0]], [p0[1], p1[1]], c=cols['a'], lw=1.5, alpha=.7)
    ax[0].text(*pos(i, N - 0.2), f"a{i}", c=cols['a'])
for j in range(N):
    p0, p1 = pos(-0.6 - 0.5*0, j), pos(N + 1, j)
    ax[0].plot([pos(-1, j)[0], pos(N, j)[0]], [p0[1]] * 2, c=cols['b'], lw=1.5, alpha=.7)
    ax[0].text(pos(N, j)[0] + .1, p0[1], f"b{j}", c=cols['b'])
for k in range(N):
    d = k - 2
    ts = np.array([-0.8, N - 0.2 - max(d, 0) + max(-d, 0) * 0])
    js = np.array([max(0, -d) - 0.8, min(N - 1, N - 1 - d) + 0.8])
    p0, p1 = pos(js[0] + d, js[0]), pos(js[1] + d, js[1])
    ax[0].plot([p0[0], p1[0]], [p0[1], p1[1]], c=cols['c'], lw=1.5, alpha=.7)
    ax[0].text(p0[0] - .35, p0[1] - .15, f"c{k}", c=cols['c'])
for i in range(N):
    for j in range(N):
        p = pos(i, j)
        if abs(i - j) <= 2:
            ax[0].plot(*p, 'ko', ms=5)
            ax[0].text(p[0] + .05, p[1] + .08, f"{i}{j}", fontsize=7)
        else:
            ax[0].plot(*p, 'o', mfc='none', mec='gray', ms=5)
ax[0].set_title("19 triple nodes (filled), k = i - j + 2\nhollow = a-b crossings with no c-line (R30, R40, R03, R04 ...)")
ax[0].set_aspect('equal'); ax[0].axis('off')

ax[1].bar(np.arange(-2, 3) - .15, Ic, .3, label="tri-grid Ic_k (simulated)")
ax[1].bar(np.arange(-2, 3) + .15, full[np.abs(lags) <= 2], .3, label="np.correlate(x, y)")
ax[1].set_xlabel("c-line index k-2  (= lag i-j)"); ax[1].set_ylabel("current (arb.)")
ax[1].set_title("Multiplicative 3-terminal nodes: one read = cross-correlation")
ax[1].legend()
plt.tight_layout(); plt.savefig("trigrid_analysis.png", dpi=130)
print("\nsaved trigrid_analysis.png")
