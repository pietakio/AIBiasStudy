"""
Nodal analysis of Rachel's tri-grid: three wire families (a, b, c), N wires each,
with memristive conductances at pairwise crossings:
    G_ab[i,j] between a_i and b_j
    G_bc[j,k] between b_j and c_k
    G_ac[i,k] between a_i and c_k
Each wire is treated as an ideal equipotential node (wire resistance ignored for now).
We solve the full Kirchhoff problem and compare against closed-form predictions
for several operating modes.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
N = 5

# Memristive conductance range: 1 uS .. 100 uS (10 kOhm .. 1 MOhm), typical for RRAM
def rand_G(shape):
    return 10.0 ** rng.uniform(-6, -4, size=shape)

G_ab = rand_G((N, N))
G_bc = rand_G((N, N))
G_ac = rand_G((N, N))

def solve_trigrid(G_ab, G_bc, G_ac, Va=None, Vb=None, Vc=None):
    """
    Va/Vb/Vc: array of fixed node voltages for that family, or None => floating.
    Virtual-ground read = pass zeros (TIA holds wire at 0 V and measures current).
    Returns (V, I_in) where I_in[node] = current flowing INTO the node from the
    external source/TIA (only meaningful for fixed nodes).
    """
    n = 3 * N
    L = np.zeros((n, n))
    def stamp(G, offA, offB):
        for i in range(G.shape[0]):
            for j in range(G.shape[1]):
                g = G[i, j]
                A, B = offA + i, offB + j
                L[A, A] += g; L[B, B] += g
                L[A, B] -= g; L[B, A] -= g
    stamp(G_ab, 0, N)
    stamp(G_bc, N, 2 * N)
    stamp(G_ac, 0, 2 * N)

    V = np.full(n, np.nan)
    fixed = np.zeros(n, dtype=bool)
    for off, Vf in ((0, Va), (N, Vb), (2 * N, Vc)):
        if Vf is not None:
            V[off:off + N] = Vf
            fixed[off:off + N] = True
    F = ~fixed
    if F.any():
        V[F] = np.linalg.solve(L[np.ix_(F, F)], -L[np.ix_(F, fixed)] @ V[fixed])
    # current delivered by source into each fixed node
    I_in = L @ V   # = current flowing OUT of node into network = source current
    return V, I_in

Va = rng.uniform(-0.2, 0.2, N)   # small read voltages (keep memristors linear)
Vb = rng.uniform(-0.2, 0.2, N)
zeros = np.zeros(N)

print("=" * 72)
print("MODE 1: drive a, virtual-ground b and c  (broadcast: two MVMs at once)")
V, I = solve_trigrid(G_ab, G_bc, G_ac, Va=Va, Vb=zeros, Vc=zeros)
Ib_sim, Ic_sim = -I[N:2*N] * -1, I[2*N:]  # current into TIA at grounded nodes
Ib_sim = I[N:2*N] * -1  # L@V at a 0V node = -(current arriving); flip sign
Ic_sim = I[2*N:] * -1
Ib_th = G_ab.T @ Va
Ic_th = G_ac.T @ Va
print("  I_b = G_ab^T V_a   max rel err:", np.max(np.abs(Ib_sim - Ib_th)) / np.max(np.abs(Ib_th)))
print("  I_c = G_ac^T V_a   max rel err:", np.max(np.abs(Ic_sim - Ic_th)) / np.max(np.abs(Ic_th)))

print("=" * 72)
print("MODE 2: drive a AND b, virtual-ground c  (fused y = A x1 + B x2)")
V, I = solve_trigrid(G_ab, G_bc, G_ac, Va=Va, Vb=Vb, Vc=zeros)
Ic_sim2 = I[2*N:] * -1
Ic_th2 = G_ac.T @ Va + G_bc.T @ Vb
print("  I_c = G_ac^T V_a + G_bc^T V_b   max rel err:",
      np.max(np.abs(Ic_sim2 - Ic_th2)) / np.max(np.abs(Ic_th2)))

print("=" * 72)
print("MODE 3: drive a, LEAVE b FLOATING, virtual-ground c")
print("        (single-shot normalized two-matrix product)")
# Use G_ac = 0 (devices OFF / not fabricated on a-c crossings) to isolate the effect
G_ac0 = np.zeros((N, N))
V, I = solve_trigrid(G_ab, G_bc, G_ac0, Va=Va, Vb=None, Vc=zeros)
Ic_sim3 = I[2*N:] * -1
D = np.diag(G_ab.sum(axis=0) + G_bc.sum(axis=1))   # row-sum normalizer at each b node
M_eff = G_bc.T @ np.linalg.inv(D) @ G_ab.T          # effective matrix: normalized product
Ic_th3 = M_eff @ Va
print("  I_c = G_bc^T D^-1 G_ab^T V_a   max rel err:",
      np.max(np.abs(Ic_sim3 - Ic_th3)) / np.max(np.abs(Ic_th3)))
print("  (D = diag of total conductance hanging off each b wire -> divisive norm)")
Vb_internal = V[N:2*N]
print("  floating b-wire voltages (the 'hidden layer'):", np.round(Vb_internal, 4))

print("=" * 72)
print("MODE 4: triple-point / convolution mode")
print("  In a true triangular grid, lines a_i, b_j, c_k are concurrent iff i+j=k.")
print("  Gated device at each triple point: G_ac[i,k] = beta * h[j], j = k - i")
print("  => I_c[k] = beta * sum_i h[k-i] x_i  = beta * (h * x)[k]  (convolution)")
Nc = 2 * N - 1  # output lines needed for full convolution
h = np.array([0.25, 1.0, 0.5, -0.3, 0.1])    # kernel, programmed via the 5 b-lines
x = rng.uniform(-0.2, 0.2, N)                # signal on the a-lines
beta = 50e-6                                 # transconductance scale (S per unit h)
G_conv = np.zeros((N, Nc))
for i in range(N):
    for j in range(N):
        G_conv[i, i + j] = beta * h[j]       # device on a_i -- c_{i+j}, gated by b_j
# solve as an a--c crossbar (b carries only gate voltages, no current)
n = N + Nc
L = np.zeros((n, n))
for i in range(N):
    for k in range(Nc):
        g = G_conv[i, k]
        L[i, i] += g; L[N + k, N + k] += g
        L[i, N + k] -= g; L[N + k, i] -= g
Vfull = np.concatenate([x, np.zeros(Nc)])
Ic_conv = -(L @ Vfull)[N:]
conv_ref = beta * np.convolve(x, h)
print("  I_c vs beta*np.convolve(x,h)  max rel err:",
      np.max(np.abs(Ic_conv - conv_ref)) / np.max(np.abs(conv_ref)))

print("=" * 72)
print("SNEAK-PATH CHECK: what if c is read through a load resistor instead of a TIA?")
# Read c through 10 kOhm loads to ground instead of ideal virtual ground:
R_load = 1e4
G_load = np.eye(N) / R_load
# emulate by adding load conductances from c to an extra grounded node:
# simplest: treat loads as devices from c to a grounded "d" family folded into b? Do directly:
nL = 3 * N + 1  # extra ground node
L2 = np.zeros((nL, nL))
def stamp2(L2, G, offA, offB):
    for i in range(G.shape[0]):
        for j in range(G.shape[1]):
            g = G[i, j]
            A, B = offA + i, offB + j
            L2[A, A] += g; L2[B, B] += g
            L2[A, B] -= g; L2[B, A] -= g
stamp2(L2, G_ab, 0, N); stamp2(L2, G_bc, N, 2*N); stamp2(L2, G_ac, 0, 2*N)
for k in range(N):  # loads c_k -> ground node (index 3N)
    g = 1 / R_load
    L2[2*N+k, 2*N+k] += g; L2[3*N, 3*N] += g
    L2[2*N+k, 3*N] -= g; L2[3*N, 2*N+k] -= g
Vv = np.full(nL, np.nan); fx = np.zeros(nL, dtype=bool)
Vv[:N] = Va; fx[:N] = True          # drive a
Vv[N:2*N] = zeros; fx[N:2*N] = True # ground b
Vv[3*N] = 0.0; fx[3*N] = True       # ground reference
Fm = ~fx
Vv[Fm] = np.linalg.solve(L2[np.ix_(Fm, Fm)], -L2[np.ix_(Fm, fx)] @ Vv[fx])
Ic_load = Vv[2*N:3*N] / R_load
err_load = np.max(np.abs(Ic_load - Ic_th)) / np.max(np.abs(Ic_th))
print(f"  10k load instead of virtual ground: output error = {100*err_load:.1f}%")
print("  (c wires float up, b-c devices steal current -> must use virtual ground)")

# ---------------- figure ----------------
fig, axes = plt.subplots(2, 2, figsize=(11, 8))
ax = axes[0, 0]
w = 0.35; idx = np.arange(N)
ax.bar(idx - w/2, Ib_th * 1e6, w, label=r"theory $G_{ab}^T V_a$")
ax.bar(idx + w/2, Ib_sim * 1e6, w, label="circuit sim")
ax.set_title("Mode 1: broadcast — $I_b$ (and $I_c$) from one input")
ax.set_xlabel("output line $j$"); ax.set_ylabel(r"$I_b$ ($\mu$A)"); ax.legend()

ax = axes[0, 1]
ax.bar(idx - w/2, Ic_th2 * 1e6, w, label=r"theory $G_{ac}^TV_a + G_{bc}^TV_b$")
ax.bar(idx + w/2, Ic_sim2 * 1e6, w, label="circuit sim")
ax.set_title("Mode 2: fused sum of two mat-vec products")
ax.set_xlabel("output line $k$"); ax.set_ylabel(r"$I_c$ ($\mu$A)"); ax.legend()

ax = axes[1, 0]
ax.bar(idx - w/2, Ic_th3 * 1e6, w, label=r"theory $G_{bc}^T D^{-1} G_{ab}^T V_a$")
ax.bar(idx + w/2, Ic_sim3 * 1e6, w, label="circuit sim (b floating)")
ax.set_title("Mode 3: single-shot normalized matrix product")
ax.set_xlabel("output line $k$"); ax.set_ylabel(r"$I_c$ ($\mu$A)"); ax.legend()

ax = axes[1, 1]
idx2 = np.arange(Nc)
ax.bar(idx2 - w/2, conv_ref * 1e6, w, label=r"$\beta\,(h\ast x)$ (numpy)")
ax.bar(idx2 + w/2, Ic_conv * 1e6, w, label="tri-grid triple points")
ax.set_title("Mode 4: convolution from $i+j=k$ concurrency")
ax.set_xlabel("output line $k$"); ax.set_ylabel(r"$I_c$ ($\mu$A)"); ax.legend()

fig.suptitle("Tri-grid (tripartite crossbar) — Kirchhoff simulation, N=5", fontsize=13)
fig.tight_layout()
fig.savefig("trigrid_modes.png", dpi=140)
print("saved trigrid_modes.png")
