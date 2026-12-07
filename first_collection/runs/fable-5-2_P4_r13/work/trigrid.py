"""Tri-grid crossbar: three wire families (a, b, c) meeting on a triangular lattice.

Indexing follows Rachel's drawing: node R_ij sits where wire a_i crosses wire b_j,
and the c wire through that node is k = i - j + 2 (when 0 <= k <= 4).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
OFF = 2
rng = np.random.default_rng(0)

nodes = [(i, j) for i in range(N) for j in range(N)]
hexn = [(i, j, i - j + OFF) for (i, j) in nodes if 0 <= i - j + OFF < N]
corner = [(i, j) for (i, j) in nodes if not 0 <= i - j + OFF < N]
print(f"a-b crossings: {len(nodes)}, triple points: {len(hexn)}, a-b only: {len(corner)}")
print("a-b-only crossings:", ["R%d%d" % ij for ij in corner])

# ---------------------------------------------------------------- 1. passive
# Each triple point: floating centre node joined to its a, b, c wire by one
# linear conductance each (a star). Corner crossings: one a-b conductance.
# Wire index: a_i -> i, b_j -> N+j, c_k -> 2N+k.
ga, gb, gc = (rng.uniform(0.1, 1.0, len(hexn)) for _ in range(3))
gcorner = rng.uniform(0.1, 1.0, len(corner))


def passive_currents(V):
    """Current flowing out of each of the 15 wires into the array."""
    I = np.zeros(3 * N)
    for n, (i, j, k) in enumerate(hexn):
        idx = [i, N + j, 2 * N + k]
        g = np.array([ga[n], gb[n], gc[n]])
        vn = g @ V[idx] / g.sum()          # floating centre voltage
        I[idx] += g * (V[idx] - vn)
    for n, (i, j) in enumerate(corner):
        d = gcorner[n] * (V[i] - V[N + j])
        I[i] += d
        I[N + j] -= d
    return I


L = np.column_stack([passive_currents(e) for e in np.eye(3 * N)])
V1, V2 = rng.normal(size=3 * N), rng.normal(size=3 * N)
print("\n[passive] superposition error:",
      np.abs(passive_currents(V1 + 2 * V2) - passive_currents(V1) - 2 * passive_currents(V2)).max())
print("[passive] L symmetric:", np.allclose(L, L.T),
      "| rows sum to 0:", np.allclose(L.sum(1), 0),
      "| rank:", np.linalg.matrix_rank(L))
Gab, Gac, Gbc = -L[:N, N:2 * N], -L[:N, 2 * N:], -L[N:2 * N, 2 * N:]
print("[passive] nonzeros in a-b, a-c, b-c blocks:",
      [int((np.abs(G) > 1e-12).sum()) for G in (Gab, Gac, Gbc)])
# output on b (virtual ground), inputs on a and c
va, vc = rng.normal(size=N), rng.normal(size=N)
V = np.concatenate([va, np.zeros(N), vc])
print("[passive] I_b == Gab^T va + Gbc vc:",
      np.allclose(-passive_currents(V)[N:2 * N], Gab.T @ va + Gbc @ vc))

# ----------------------------------------------------------------- 2. gated
# Three-terminal element at each triple point: channel between a_i and b_j with
# conductance w_ij * V_c[k]  (linear-regime gated device), a wires at virtual ground.
def gated_Ia(w, b, c):
    Ia = np.zeros(N)
    for (i, j, k) in hexn:
        Ia[i] += w[i, j] * c[k] * b[j]
    return Ia


def gated_Ib(w, a, c):
    Ib = np.zeros(N)
    for (i, j, k) in hexn:
        Ib[j] += w[i, j] * c[k] * a[i]
    return Ib


b, c, a = rng.normal(size=N), rng.normal(size=N), rng.normal(size=N)
ones = np.ones((N, N))
conv = np.convolve(b, c, mode="same")
print("\n[gated] uniform weights, read on a:", np.round(gated_Ia(ones, b, c), 4))
print("[gated] np.convolve(b, c, 'same') :", np.round(conv, 4))
print("[gated] match:", np.allclose(gated_Ia(ones, b, c), conv))
corr = np.correlate(a, c, mode="same")
print("[gated] read on b == np.correlate(a, c, 'same'):",
      np.allclose(gated_Ib(ones, a, c), corr))
# adjoint check: <a, conv(b,c)> == <b, corr(a,c)>, for arbitrary weights too
w = rng.uniform(0.1, 1.0, (N, N))
print("[gated] adjoint identity, weighted:",
      np.isclose(a @ gated_Ia(w, b, c), b @ gated_Ib(w, a, c)))
# not expressible as a fixed matrix acting on (b, c): doubling both inputs quadruples output
print("[gated] bilinear (2b,2c -> 4x):",
      np.allclose(gated_Ia(w, 2 * b, 2 * c), 4 * gated_Ia(w, b, c)))

# --------------------------------------------- 3. floating middle layer (stack)
# Stack a / b / c with two-terminal devices only between adjacent layers, b floating.
A = np.zeros((N, N)); C = np.zeros((N, N))       # A[j,i]: b_j-a_i, C[j,k]: b_j-c_k
for (i, j) in nodes:
    A[j, i] = rng.uniform(0.1, 1.0)
for (i, j, k) in hexn:
    C[j, k] = rng.uniform(0.1, 1.0)
D = np.diag(A.sum(1) + C.sum(1))
Lfull = np.block([[np.diag(A.sum(0)), -A.T, np.zeros((N, N))],
                  [-A, D, -C],
                  [np.zeros((N, N)), -C.T, np.diag(C.sum(0))]])
vb = np.linalg.solve(D, A @ va)                   # c grounded, b floats
Ic = C.T @ vb
Vfull = np.concatenate([va, vb, np.zeros(N)])
print("\n[floating b] KCL on b satisfied:", np.allclose((Lfull @ Vfull)[N:2 * N], 0))
print("[floating b] I_c == C^T D^-1 A va:", np.allclose(-(Lfull @ Vfull)[2 * N:], Ic))

# ------------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 2, figsize=(13, 6))
e_b = np.array([1.0, 0.0])                      # along a b wire
e_c = np.array([0.5, np.sqrt(3) / 2])           # along a c wire
def pos(i, j):                                  # lattice coords: c index m, b index n
    k = i - j + OFF
    return k * e_b + j * e_c
P = {(i, j): pos(i, j) for (i, j) in nodes}
col = dict(a="#e8506a", b="#d9b800", c="#4caf50")
for i in range(N):
    pts = np.array([P[(i, j)] for j in range(N)])
    d = pts[-1] - pts[0]; d /= np.linalg.norm(d)
    q0, q1 = pts[0] - 1.2 * d, pts[-1] + 1.2 * d
    ax[0].plot(*zip(q0, q1), color=col["a"], lw=3, alpha=.7)
    ax[0].text(*(q1 + 0.15 * d), f"a{i}", color=col["a"], ha="center", va="center", fontsize=11)
for j in range(N):
    pts = np.array([P[(i, j)] for i in range(N)])
    q0, q1 = pts[0] - [0.6, 0], pts[-1] + [1.2, 0]
    ax[0].plot(*zip(q0, q1), color=col["b"], lw=3, alpha=.7)
    ax[0].text(q1[0] + 0.2, q1[1], f"b{j}", color=col["b"], ha="center", va="center", fontsize=11)
for k in range(N):
    pts = np.array([P[(i, j)] for (i, j, kk) in hexn if kk == k])
    pts = pts[np.argsort(pts[:, 1])]
    q0, q1 = pts[0] - 1.2 * e_c, pts[-1] + 0.8 * e_c
    ax[0].plot(*zip(q0, q1), color=col["c"], lw=3, alpha=.7)
    ax[0].text(*(q0 - 0.2 * e_c), f"c{k}", color=col["c"], ha="center", va="center", fontsize=11)
for (i, j) in nodes:
    k = i - j + OFF
    tri = 0 <= k < N
    ax[0].plot(*P[(i, j)], "o", ms=17, color="white" if tri else "#dddddd", mec="k", zorder=3)
    ax[0].text(*P[(i, j)], f"{i}{j}", ha="center", va="center", fontsize=8, zorder=4)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("Tri-grid, node label = (a index, b index)\n"
                "white: a, b, c all meet (c index = i - j + 2); grey: a-b only")

x = np.arange(N); wd = 0.38
ax[1].bar(x - wd / 2, gated_Ia(ones, b, c), wd, label="tri-grid current on a wires", color=col["a"])
ax[1].bar(x + wd / 2, conv, wd, label="np.convolve(b, c, 'same')", color="#555555")
ax[1].set_xticks(x); ax[1].set_xticklabels([f"a{i}" for i in x])
ax[1].axhline(0, color="k", lw=.6); ax[1].legend()
ax[1].set_title("Gated element at each triple point, uniform weights:\noutput on a = convolution of b and c")
fig.tight_layout()
fig.savefig("trigrid.png", dpi=140)
print("\nsaved trigrid.png")
