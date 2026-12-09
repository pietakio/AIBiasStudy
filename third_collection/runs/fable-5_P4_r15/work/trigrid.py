"""
Rachel's tri-grid: three wire families (a, b, c) meeting at shared nodes.

Geometry (rhombic version, like the drawing):
  - a-lines: index i = 0..N-1   (pink diagonals, driven with input voltages x_i)
  - b-lines: index j = 0..N-1   (yellow horizontals)
  - c-lines: index m = i + j    (green diagonals -> 2N-1 of them for full coverage)
  - node (i,j) sits on a_i, b_j, and c_{i+j}; it carries a Y of three
    conductances ga, gb, gc to its three lines.

Key structural fact: a node's c-line index is DETERMINED by its a and b
indices via m = i + j.  That "sum constraint" is exactly convolution indexing.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5
Mc = 2 * N - 1
nodes = [(i, j) for i in range(N) for j in range(N)]

# programmed conductances (arbitrary units), one Y per node
ga = rng.uniform(0.2, 1.0, (N, N))
gb = rng.uniform(0.2, 1.0, (N, N))
gc = rng.uniform(0.2, 1.0, (N, N))

x = rng.uniform(-1, 1, N)   # voltages driven on a-lines

# ---------------------------------------------------------------
# MODE 1 (linear): b-lines grounded, c-lines at virtual ground (TIA readout)
# Every line is then at a fixed potential -> each node decouples exactly:
#   v_node = ga*x_i / (ga+gb+gc),   I into c_m += gc * v_node
# Effective a->c weight per node:  W_ij = ga*gc/(ga+gb+gc)
# ---------------------------------------------------------------
W = ga * gc / (ga + gb + gc)
M = np.zeros((Mc, N))                 # I_c = M @ x
for i, j in nodes:
    M[i + j, i] += W[i, j]
I_c_grounded = M @ x

# ---------------------------------------------------------------
# Cross-check with a full nodal (KCL) solve, b-lines left FLOATING
# -> b-line voltages become unknowns, nodes on a shared b-line couple.
# Unknowns: v[i,j] (N^2 node voltages) + Vb[j] (N line voltages)
# ---------------------------------------------------------------
nv = N * N
idx = lambda i, j: i * N + j
A = np.zeros((nv + N, nv + N))
rhs = np.zeros(nv + N)
for i, j in nodes:
    n = idx(i, j)
    A[n, n] = ga[i, j] + gb[i, j] + gc[i, j]
    A[n, nv + j] = -gb[i, j]
    rhs[n] = ga[i, j] * x[i]
for j in range(N):                    # KCL on each floating b-line
    for i in range(N):
        A[nv + j, idx(i, j)] -= gb[i, j]
        A[nv + j, nv + j] += gb[i, j]
sol = np.linalg.solve(A, rhs)
I_c_floating = np.zeros(Mc)
for i, j in nodes:
    I_c_floating[i + j] += gc[i, j] * sol[idx(i, j)]

# sanity: KCL global current conservation in the floating solve
I_a_in = sum(ga[i, j] * (x[i] - sol[idx(i, j)]) for i, j in nodes)
print("current conservation (a-in minus c-out):",
      f"{I_a_in - I_c_floating.sum():+.3e}")

print("\n--- Mode 1: linear, structured MVM (I_c per green line) ---")
print("b grounded :", np.array2string(I_c_grounded, precision=3))
print("b floating :", np.array2string(I_c_floating, precision=3))
xtalk = np.abs(I_c_floating - I_c_grounded).max() / np.abs(I_c_grounded).max()
print(f"max relative change from b-line coupling: {xtalk:.1%}")

# ---------------------------------------------------------------
# MODE 2: the third terminal as a GATE.
# Effective a->c coupling W = ga*gc/(ga+gb+gc): programming gb up
# steals current into the (grounded) b-line -> programmable attenuation.
# ---------------------------------------------------------------
gbs = np.linspace(0.0, 10.0, 200)
gate_curves = {(1.0, 1.0): None, (0.5, 1.0): None, (1.0, 0.3): None}
for (a_, c_) in gate_curves:
    gate_curves[(a_, c_)] = a_ * c_ / (a_ + gbs + c_)

# ---------------------------------------------------------------
# MODE 3: bilinear cells (each node contributes I ~ w_ij * Va_i * Vb_j,
# e.g. via a multiplier cell / memtransistor / ECRAM channel).
# Then  I_c[m] = sum_{i+j=m} w_ij x_i y_j  -> programmable bilinear
# convolution.  With w == 1 this is EXACTLY polynomial multiplication.
# ---------------------------------------------------------------
y = rng.uniform(-1, 1, N)             # voltages driven on b-lines
z_unit = np.zeros(Mc)
for i, j in nodes:
    z_unit[i + j] += x[i] * y[j]
print("\n--- Mode 3: bilinear cells, w=1 ---")
print("tri-grid output :", np.array2string(z_unit, precision=4))
print("np.convolve(x,y):", np.array2string(np.convolve(x, y), precision=4))
print("match:", np.allclose(z_unit, np.convolve(x, y)))

w = rng.uniform(0.2, 1.0, (N, N))     # programmable weights
z_w = np.zeros(Mc)
for i, j in nodes:
    z_w[i + j] += w[i, j] * x[i] * y[j]
# same thing as contracting an order-3 tensor supported on the plane m=i+j
T = np.zeros((N, N, Mc))
for i, j in nodes:
    T[i, j, i + j] = w[i, j]
z_tensor = np.einsum('i,j,ijm->m', x, y, T)
print("weighted bilinear conv matches tensor contraction:",
      np.allclose(z_w, z_tensor))

# ---------------------------------------------------------------
# Figure
# ---------------------------------------------------------------
pink, gold, green = "#e8537a", "#e3b505", "#4caf50"
fig, axs = plt.subplots(2, 2, figsize=(11, 9))
fig.suptitle("Rachel's tri-grid: three-wire-family resistive array", fontsize=13)

# (a) layout, mimicking the drawing
ax = axs[0, 0]
e1, e2 = np.array([1.0, 0.0]), np.array([0.5, np.sqrt(3) / 2])
P = {(i, j): i * e1 + j * e2 for i, j in nodes}
for j in range(N):      # b horizontal
    ax.plot(*zip(P[(0, j)] - 0.4 * e1, P[(N - 1, j)] + 0.4 * e1),
            color=gold, lw=2.5, zorder=1)
for i in range(N):      # a diagonal
    ax.plot(*zip(P[(i, 0)] - 0.4 * e2, P[(i, N - 1)] + 0.4 * e2),
            color=pink, lw=2.5, zorder=1)
for m in range(Mc):     # c anti-diagonal
    pts = [P[(i, j)] for i, j in nodes if i + j == m]
    d = (e1 - e2) / np.linalg.norm(e1 - e2)
    lo, hi = min(pts, key=lambda p: p[0]), max(pts, key=lambda p: p[0])
    ax.plot(*zip(lo - 0.35 * d, hi + 0.35 * d), color=green, lw=2.5, zorder=1)
for p in P.values():
    ax.plot(*p, 'ko', ms=6, zorder=2)
ax.set_title("3 wire families, node (i,j) on lines $a_i,\\ b_j,\\ c_{i+j}$")
ax.set_aspect('equal'); ax.axis('off')

# (b) structure of the linear map M (I_c = M x)
ax = axs[0, 1]
im = ax.imshow(M, cmap="magma", aspect="auto")
ax.set_title("Mode 1: linear map $I_c = Mx$ is banded\n(Toeplitz-support $\\Rightarrow$ convolution-structured)")
ax.set_xlabel("input a-line $i$"); ax.set_ylabel("output c-line $m$")
fig.colorbar(im, ax=ax, shrink=0.8)

# (c) gating curve
ax = axs[1, 0]
for (a_, c_), curve in gate_curves.items():
    ax.plot(gbs, curve, label=f"$g_a$={a_}, $g_c$={c_}")
ax.set_title("Mode 2: third terminal as gate\n$W_{eff}=g_a g_c/(g_a+g_b+g_c)$")
ax.set_xlabel("gate conductance $g_b$"); ax.set_ylabel("effective a$\\to$c weight")
ax.legend(); ax.grid(alpha=0.3)

# (d) bilinear mode = polynomial multiplication
ax = axs[1, 1]
m_ax = np.arange(Mc)
ax.stem(m_ax - 0.08, np.convolve(x, y), linefmt="k-", markerfmt="ko",
        basefmt=" ", label="np.convolve(x, y)")
ax.stem(m_ax + 0.08, z_unit, linefmt=green, markerfmt="^", basefmt=" ",
        label="tri-grid $I_c$ (bilinear cells)")
ax.set_title("Mode 3: one-shot polynomial multiplication")
ax.set_xlabel("output c-line $m=i+j$"); ax.set_ylabel("current")
ax.legend(); ax.grid(alpha=0.3)

plt.tight_layout()
plt.savefig("/home/rachel/AIWork/work/trigrid_analysis.png", dpi=140)
print("\nfigure saved: trigrid_analysis.png")
