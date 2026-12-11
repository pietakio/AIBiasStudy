"""
Tri-grid (triangular-lattice) crossbar explorations.
Three wire families a_i, b_j, c_k (N each). Lines meet at triple points where
k = i - j + OFF  (this matches the labelling in Richard's sketch: R00 sits on c2,
R01 on c1, R11 on c2, ...). With N=5, OFF=2 there are 19 triple points = the
centered hexagon in the drawing.
"""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(1)
N, OFF = 5, 2
nodes = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
print(f"triple points: {len(nodes)}")

A = lambda i: i            # terminal indices: a0..a4, b0..b4, c0..c4
B = lambda j: N + j
C = lambda k: 2 * N + k
T = 3 * N

# ---------------------------------------------------------------------------
# 1) Passive "star" device at each triple point: three memristors from the
#    a, b, c wires to a tiny floating hub.  Solve the full network, then
#    Kron-reduce away the hubs.
# ---------------------------------------------------------------------------
g = {n: rng.uniform(0.2, 1.0, 3) for n in nodes}          # (g_a, g_b, g_c) per node
M = T + len(nodes)
L = np.zeros((M, M))
def add(p, q, G):
    L[p, p] += G; L[q, q] += G; L[p, q] -= G; L[q, p] -= G
for h, n in enumerate(nodes):
    i, j, k = n
    hub = T + h
    for term, G in zip((A(i), B(j), C(k)), g[n]):
        add(term, hub, G)

def kron(L, keep):
    drop = [x for x in range(L.shape[0]) if x not in keep]
    return L[np.ix_(keep, keep)] - L[np.ix_(keep, drop)] @ np.linalg.solve(
        L[np.ix_(drop, drop)], L[np.ix_(drop, keep)])

Leff = kron(L, list(range(T)))

# Prediction: star == delta (Y-Delta), G_ab = g_a g_b / (g_a+g_b+g_c) etc.
Ld = np.zeros((T, T))
for n in nodes:
    i, j, k = n; ga, gb, gc = g[n]; S = ga + gb + gc
    for (p, q, G) in ((A(i), B(j), ga*gb/S), (B(j), C(k), gb*gc/S), (A(i), C(k), ga*gc/S)):
        Ld[p, p] += G; Ld[q, q] += G; Ld[p, q] -= G; Ld[q, p] -= G
print("star network == three pairwise crossbars (Y-Delta)?",
      np.allclose(Leff, Ld))

Gab = -Leff[:N, N:2*N]; Gbc = -Leff[N:2*N, 2*N:]; Gac = -Leff[:N, 2*N:]
print("\nG_ab sparsity (a rows, b cols):\n", (Gab > 0).astype(int))
print("G_ac sparsity (a rows, c cols):\n", (Gac > 0).astype(int))

# ---------------------------------------------------------------------------
# 2) Let the c family FLOAT, drive a, read b at virtual ground.
#    Effective a->b conductance should be G_ab + G_ac D_c^{-1} G_cb  (two-hop).
# ---------------------------------------------------------------------------
Lab = kron(Leff, list(range(2 * N)))
Geff = -Lab[:N, N:]
Dc = np.diag(np.diag(Leff[2*N:, 2*N:]))
pred = Gab + Gac @ np.linalg.solve(Dc, Gbc.T)          # G_cb = G_bc^T
print("\nfloating c => G_eff = G_ab + G_ac D_c^-1 G_cb ?", np.allclose(Geff, pred))
print("two-hop part fills in outside the band:\n", np.round(Geff, 3))

# ---------------------------------------------------------------------------
# 3) Gated triple-point device (memtransistor/FeFET style): c is the GATE.
#    Ideal small-signal model: I_{a->b} = W_ij * V_c,k * (V_a,i - V_b,j).
#    With b at virtual ground:  I_b,j = sum_i W_ij * V_a,i * V_c,(i-j+OFF)
# ---------------------------------------------------------------------------
x = rng.normal(size=N)        # signal on a-lines
h = rng.normal(size=N)        # kernel on c-lines (gate voltages)
W = np.ones((N, N))
Ib = np.zeros(N)
for i, j, k in nodes:
    Ib[j] += W[i, j] * x[i] * h[k]
# reference: for lag j, sum_i x[i] h[i-j+OFF]
ref = np.array([sum(x[i] * h[i - j + OFF] for i in range(N) if 0 <= i - j + OFF < N)
                for j in range(N)])
print("\ngated tri-grid, W=1: b-currents = cross-correlation of a and c?",
      np.allclose(Ib, ref))

# Same array, read on c instead (gate a, drive b->c): sums along matrix diagonals
Ic = np.zeros(N)
y = rng.normal(size=N)
for i, j, k in nodes:
    Ic[k] += x[i] * y[j]
outer = np.outer(x, y)
diag_sums = np.array([np.trace(outer, offset=-(k - OFF)) for k in range(N)])
print("product read on c-lines = diagonal sums of outer(a,b) (i.e. convolution)?",
      np.allclose(Ic, diag_sums))

# ---------------------------------------------------------------------------
# Figure: lattice + the matrix view (c lines are the diagonals of the a-b matrix)
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(1, 2, figsize=(12, 5.5))
s3 = np.sqrt(3) / 2
pos = lambda i, j: np.array([i - 0.5 * j, s3 * j])     # a_i, b_j coordinates
cols = plt.cm.viridis(np.linspace(0, 0.9, N))
for i, j, k in nodes:
    p = pos(i, j)
    ax[0].plot(*p, 'o', color=cols[k], ms=14)
    ax[0].text(*p, f"{i}{j}\nc{k}", ha='center', va='center', fontsize=6, color='w')
for i in range(N):
    P = np.array([pos(i, j) for j in range(N)])
    ax[0].plot(P[:, 0], P[:, 1], 'r-', lw=1, alpha=.5)
for j in range(N):
    ax[0].plot([pos(0, j)[0], pos(N-1, j)[0]], [s3*j]*2, 'y-', lw=1, alpha=.7)
ax[0].set_title("Tri-grid triple points (colour = c-line)\nred=a, yellow=b")
ax[0].set_aspect('equal'); ax[0].axis('off')

Mview = np.full((N, N), np.nan)
for i, j, k in nodes:
    Mview[i, j] = k
ax[1].imshow(Mview, cmap='viridis', vmin=0, vmax=N-1/0.9)
for i, j, k in nodes:
    ax[1].text(j, i, f"c{k}", ha='center', va='center', color='w')
ax[1].set_xlabel("b index j"); ax[1].set_ylabel("a index i")
ax[1].set_title("Matrix view: each c-line runs along a DIAGONAL\n(blank = a,b cross outside hexagon)")
plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
print("\nsaved trigrid.png")
