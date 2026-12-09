"""Tri-grid (triangular-lattice) crossbar explorations, based on Rachel's sketch.

Indexing: vertex R_ij sits where a-line i (red) crosses b-line j (yellow).
In a triangular lattice the c-line (green) through that vertex is fixed: k = i - j + 2.
The hexagon in the sketch is exactly the set of 5x5 vertices with |i-j| <= 2 (19 nodes).
"""
import numpy as np
import matplotlib.pyplot as plt

N, OFF = 5, 2
verts = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
print(f"{len(verts)} triple-junction vertices (5x5x5 tensor would have {N**3} entries)")

rng = np.random.default_rng(0)

# ---------- 1. Passive: each vertex = Y of three memristors (g_a, g_b, g_c) ----------
g = {v: rng.uniform(1, 10, 3) for v in verts}   # conductances in uS

def passive_currents(Va, Vb, Vc):
    """All lines held at their voltages (ideal drivers / virtual-ground TIAs, zero wire R).
    Returns current flowing INTO each line from the array."""
    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(N)
    for (i, j, k) in verts:
        ga, gb, gc = g[(i, j, k)]
        Vn = (ga*Va[i] + gb*Vb[j] + gc*Vc[k]) / (ga + gb + gc)   # star node
        Ia[i] += ga*(Vn - Va[i]); Ib[j] += gb*(Vn - Vb[j]); Ic[k] += gc*(Vn - Vc[k])
    return Ia, Ib, Ic

# Linearity + reciprocity check: build full 15x15 response matrix
def stack(V):
    return np.concatenate(passive_currents(V[:N], V[N:2*N], V[2*N:]))
M = np.column_stack([stack(e) for e in np.eye(3*N)])
x, y = rng.normal(size=3*N), rng.normal(size=3*N)
print("passive: linear?     ", np.allclose(stack(x + 2*y), stack(x) + 2*stack(y)))
print("passive: symmetric?  ", np.allclose(M, M.T), " (reciprocity)")
print("passive: rows sum 0? ", np.allclose(M.sum(1), 0), " (it's a graph Laplacian)")
# Y-Delta: equivalent pairwise conductance between a_i and b_j
ga, gb, gc = g[verts[0]]
print(f"Y-Delta: G_ab = ga*gb/(ga+gb+gc) = {ga*gb/(ga+gb+gc):.4f}, from matrix = "
      f"{-M[verts[0][0], N+verts[0][1]]:.4f}")

# ---------- 2. Gated: 3-terminal memtransistor, channel a->b, gate on c ----------
# small-signal linear-region model: I = G_ij * (Vc - Vth) * (Va - Vb)
Vth = 0.0
def gated_Ib(Va, Vc, G):
    Ib = np.zeros(N)
    for (i, j, k) in verts:
        Ib[j] += G[i, j] * (Vc[k] - Vth) * Va[i]      # b-lines at virtual ground
    return Ib

xs = rng.normal(size=N)          # signal on a-lines
ker = rng.normal(size=N)         # kernel on c-lines (a live voltage, not stored!)
G1 = np.ones((N, N))             # uniform devices
out = gated_Ib(xs, ker, G1)
# expected: out[j] = sum_d x[j+d-2] ... => 1D 'same' correlation with zero padding
ref = np.array([sum(xs[i]*ker[i-j+OFF] for i in range(N) if 0 <= i-j+OFF < N) for j in range(N)])
ref2 = np.correlate(np.pad(xs, OFF), ker, mode="valid")   # 'same'-size sliding window
print("gated: Ib == sliding correlation of signal with kernel?", np.allclose(out, ref), np.allclose(out, ref2))

# bilinearity check (products of inputs, impossible in the passive case)
print("gated: doubling BOTH inputs scales output by",
      np.round(gated_Ib(2*xs, 2*ker, G1)[2] / out[2], 6))

# ---------- 3. Picture ----------
fig, ax = plt.subplots(figsize=(6.5, 6))
pos = lambda i, j: (i - 0.5*j, j*np.sqrt(3)/2)
cols = plt.cm.viridis(np.linspace(0, 1, N))
for i in range(N):
    p = [pos(i, j) for j in range(N)]; ax.plot(*zip(*p), color="tomato", lw=1, alpha=.5)
for j in range(N):
    p = [pos(i, j) for i in range(N)]; ax.plot(*zip(*p), color="gold", lw=1, alpha=.7)
for (i, j, k) in verts:
    x0, y0 = pos(i, j)
    ax.scatter(x0, y0, s=260, color=cols[k], edgecolor="k", zorder=3)
    ax.text(x0, y0-.02, f"{i}{j}", ha="center", va="center", fontsize=7, color="w", zorder=4)
for k in range(N):
    p = [pos(i, j) for (i, j, kk) in verts if kk == k]
    ax.plot(*zip(*p), color=cols[k], lw=3, zorder=2, label=f"c-line {k}  (i-j={k-OFF})")
ax.set_aspect("equal"); ax.axis("off"); ax.legend(loc="upper left", fontsize=8)
ax.set_title("Rachel's tri-grid: 19 triple junctions R_ij, c-line k = i - j + 2\n"
             "every c-line = one diagonal = one 'shift' → kernel tap")
plt.tight_layout(); plt.savefig("/home/rachel/AIWork/work/trigrid/trigrid_layout.png", dpi=140)
print("saved trigrid_layout.png")
