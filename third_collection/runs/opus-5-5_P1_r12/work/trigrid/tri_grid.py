"""
Tri-grid (triangular-lattice) crossbar: what does it compute?

Geometry (matches the sketch): 5 a-lines (descending right), 5 b-lines (horizontal),
5 c-lines (ascending right). Every lattice node is a TRIPLE crossing.
Node (i, j) = a-line i  x  b-line j, and it sits on c-line k = i - j + 2.
The shaded hexagon = all nodes with |i - j| <= 2  (19 nodes, a banded 5x5 matrix).

Two node models:
  1. Passive: three memristors meeting at a floating hub (Y / star junction).
  2. Gated: a 3-terminal device (memtransistor / FeFET-like), gate on the a-line,
     channel between b-line (drain) and c-line (source, virtual ground).
"""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5                      # lines per family
BAND = 2                   # hexagon half-width -> |i-j| <= 2
nodes = [(i, j) for i in range(N) for j in range(N) if abs(i - j) <= BAND]
kidx = {(i, j): i - j + BAND for (i, j) in nodes}
print(f"{len(nodes)} triple-crossing nodes (a full 5x5 crossbar has 25; a full 5x5x5 tensor needs 125)")

# ---------------------------------------------------------------- model 1: passive
ga, gb, gc = (rng.uniform(0.2, 1.0, len(nodes)) for _ in range(3))

def passive_currents(Va, Vb, Vc):
    """All 15 lines held at fixed potentials (drivers / virtual grounds).
    Returns current flowing INTO each line from the array."""
    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(N)
    for n, (i, j) in enumerate(nodes):
        k = kidx[(i, j)]
        G = ga[n] + gb[n] + gc[n]
        Vh = (ga[n] * Va[i] + gb[n] * Vb[j] + gc[n] * Vc[k]) / G   # hub voltage (KCL)
        Ia[i] += ga[n] * (Vh - Va[i])
        Ib[j] += gb[n] * (Vh - Vb[j])
        Ic[k] += gc[n] * (Vh - Vc[k])
    return np.concatenate([Ia, Ib, Ic])

# full 15x15 terminal conductance matrix by probing each terminal
L = np.zeros((3 * N, 3 * N))
for t in range(3 * N):
    V = np.zeros(3 * N); V[t] = 1.0
    L[:, t] = passive_currents(V[:N], V[N:2*N], V[2*N:])
print("passive: terminal matrix symmetric (reciprocity)?", np.allclose(L, L.T))
print("passive: columns sum to zero (charge conservation)?", np.allclose(L.sum(0), 0))

# Can it multiply? inputs x on a-lines, y on b-lines, read c-lines.
x = rng.uniform(0, 1, N); y = rng.uniform(0, 1, N); z0 = np.zeros(N)
Ic_xy = passive_currents(x, y, z0)[2*N:]
Ic_x = passive_currents(x, z0, z0)[2*N:]
Ic_y = passive_currents(z0, y, z0)[2*N:]
print("passive: I(x,y) - I(x,0) - I(0,y) =", np.abs(Ic_xy - Ic_x - Ic_y).max(),
      " -> purely additive, no x*y term")

# ---------------------------------------------------------------- model 2: gated
VTH = 0.5
beta = np.ones(len(nodes))          # uniform weights first; programmable later

def gated_Ic(x, y, beta):
    """Gate = a-line at VTH + x_i (x >= 0), drain = b-line at y_j, source = c-line (0 V).
    Triode-region FET:  I = beta * [ (Vgs - Vth) Vds - Vds^2/2 ]."""
    Ic = np.zeros(N)
    for n, (i, j) in enumerate(nodes):
        Vov = max((VTH + x[i]) - VTH, 0.0)
        Ic[kidx[(i, j)]] += beta[n] * (Vov * y[j] - 0.5 * y[j] ** 2)
    return Ic

x = rng.uniform(0, 1, N)            # signal 1 (live voltages)
y = rng.uniform(-0.1, 0.1, N)       # signal 2 (live voltages, small drain swing)
raw = gated_Ic(x, y, beta)
diff = 0.5 * (gated_Ic(x, y, beta) - gated_Ic(x, -y, beta))   # cancels the Vds^2 term
lags = np.arange(-BAND, BAND + 1)
full = np.correlate(x, y, mode="full")                          # sum_j x[j+L] y[j]
ideal = full[lags + N - 1]
print("gated: c-line currents     =", np.round(diff, 5))
print("gated: np.correlate(x, y)  =", np.round(ideal, 5))
print("gated: match?", np.allclose(diff, ideal))

# programmable weights -> sum_{i-j=L} W_ij x_i y_j  (a 'sliced' 3-tensor)
beta_w = rng.uniform(0.2, 1.0, len(nodes))
dw = 0.5 * (gated_Ic(x, y, beta_w) - gated_Ic(x, -y, beta_w))
ideal_w = np.zeros(N)
for n, (i, j) in enumerate(nodes):
    ideal_w[kidx[(i, j)]] += beta_w[n] * x[i] * y[j]
print("gated + weights: matches sum W_ij x_i y_j along diagonals?", np.allclose(dw, ideal_w))

# ---------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 3, figsize=(16, 5.2))
h = np.sqrt(3) / 2
pos = lambda i, j: (i - 0.5 * j, h * j)
cmap = plt.cm.viridis
a0 = ax[0]
for i in range(N):
    p = [pos(i, j) for j in range(N) if abs(i - j) <= BAND]
    a0.plot(*zip(*p), color="crimson", lw=2, alpha=.7)
for j in range(N):
    p = [pos(i, j) for i in range(N) if abs(i - j) <= BAND]
    a0.plot(*zip(*p), color="gold", lw=2, alpha=.9)
for k in range(N):
    p = [pos(i, j) for (i, j) in nodes if kidx[(i, j)] == k]
    a0.plot(*zip(*p), color="limegreen", lw=2, alpha=.8)
for (i, j) in nodes:
    xx, yy = pos(i, j)
    a0.scatter(xx, yy, s=260, color=cmap(kidx[(i, j)] / (N - 1)), zorder=3, edgecolor="k")
    a0.text(xx, yy, f"{i}{j}", ha="center", va="center", fontsize=7, color="w", zorder=4)
a0.set_title("Your hexagon: node R_ij lies on c-line k = i - j + 2\n(red = a, yellow = b, green = c)")
a0.set_aspect("equal"); a0.axis("off")

M = np.full((N, N), np.nan)
for (i, j) in nodes:
    M[j, i] = kidx[(i, j)]
ax[1].imshow(M, cmap=cmap, origin="lower")
for (i, j) in nodes:
    ax[1].text(i, j, f"c{kidx[(i, j)]}", ha="center", va="center", color="w")
ax[1].set_xlabel("a-line index i"); ax[1].set_ylabel("b-line index j")
ax[1].set_title("Same nodes as an a×b matrix: banded,\neach c-line = one diagonal (lag i - j)")

ax[2].bar(lags - 0.2, ideal, 0.4, label="np.correlate(x, y)")
ax[2].bar(lags + 0.2, diff, 0.4, label="gated tri-grid, c-line currents")
ax[2].plot(lags, raw, "kx", ms=10, label="raw (before ±y cancel of $V_{ds}^2$)")
ax[2].set_xlabel("lag  L = i - j  (c-line k = L + 2)"); ax[2].set_ylabel("current (arb.)")
ax[2].set_title("Gated nodes: two live voltage vectors in,\ncross-correlation out in one step")
ax[2].legend(fontsize=8)
plt.tight_layout(); plt.savefig("tri_grid.png", dpi=130)
print("saved tri_grid.png")
