"""
Tri-grid crossbar, indexed the way Rachel drew it:
  a_i (i=0..4), b_j (j=0..4), c_k (k=0..4)
  a triple point exists at (i, j) when the c-wire k = i - j + 2 exists (0 <= k <= 4)
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5
OFF = N // 2
nodes = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
print(f"triple points: {len(nodes)} of {N*N} a-b crossings")

# ---------------------------------------------------------------- 1. linear
# Each triple point = star of three ohmic memristors meeting at a floating node.
# Full nodal solve: terminals [a(5), b(5), c(5)] + one internal node per triple point.
nT, nI = 3 * N, len(nodes)
L = np.zeros((nT + nI, nT + nI))
gstar = rng.uniform(0.2, 1.0, size=(nI, 3))


def stamp(L, p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g


for n, (i, j, k) in enumerate(nodes):
    for t, term in enumerate((i, N + j, 2 * N + k)):
        stamp(L, term, nT + n, gstar[n, t])

# Kron-reduce the internal nodes -> terminal admittance matrix Y (I = Y V)
Y = L[:nT, :nT] - L[:nT, nT:] @ np.linalg.solve(L[nT:, nT:], L[nT:, :nT])

# Same thing predicted by star-delta: pairwise conductances g_p g_q / sum
Yd = np.zeros((nT, nT))
for n, (i, j, k) in enumerate(nodes):
    ga, gb, gc = gstar[n]; s = ga + gb + gc
    stamp(Yd, i, N + j, ga * gb / s)
    stamp(Yd, N + j, 2 * N + k, gb * gc / s)
    stamp(Yd, i, 2 * N + k, ga * gc / s)
print("star network == pairwise (delta) network:", np.allclose(Y, Yd))

A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
Gab, Gbc, Gac = -Y[A, B], -Y[B, C], -Y[A, C]
print("a-b matrix is banded (|i-j|<=2):",
      all((Gab[i, j] > 0) == (abs(i - j) <= OFF) for i in range(N) for j in range(N)))

# Mode: drive a, FLOAT b (I_b = 0), hold c at virtual ground, read I_c
Va = rng.normal(size=N)
Vb = np.linalg.solve(Y[B, B], -Y[B, A] @ Va)          # b settles by itself
Ic = Y[C, A] @ Va + Y[C, B] @ Vb
Db = np.diag(np.diag(Y[B, B]))
pred = -(Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va
print("floating-b mode:  I_c = -(Gac^T + Gbc^T Db^-1 Gab^T) Va :", np.allclose(Ic, pred))
print("floating b voltages are conductance-weighted averages (rows of Db^-1 Gab^T sum to):",
      np.round((np.linalg.inv(Db) @ (Gab.T + Gbc)).sum(1), 6))

# ---------------------------------------------------------------- 2. gated
# Three-terminal device: a-b conductance tuned by the c-wire acting as a gate.
#   G_ij = g0_ij + gamma_ij * Vc[k(i,j)]
def Ib_gated(Va, Vc, g0, gamma):
    Ib = np.zeros(N)
    for (i, j, k) in nodes:
        Ib[j] += (g0[i, j] + gamma[i, j] * Vc[k]) * Va[i]   # b at virtual ground
    return Ib


g0 = rng.uniform(0.2, 1.0, size=(N, N))
Va, Vc = rng.normal(size=N), rng.normal(size=N)

gamma = np.ones((N, N))
# differential read (+Vc, -Vc) cancels the ordinary g0 matrix-vector term
bil = 0.5 * (Ib_gated(Va, Vc, g0, gamma) - Ib_gated(Va, -Vc, g0, gamma))
print("\ngated, uniform gamma:")
print("  I_b (bilinear part)      =", np.round(bil, 4))
print("  np.correlate(Va,Vc,same) =", np.round(np.correlate(Va, Vc, "same"), 4))
print("  match:", np.allclose(bil, np.correlate(Va, Vc, "same")))

# linear devices can never do this: check superposition on the linear network
f = lambda va, vc: Y[B, A] @ va + Y[B, C] @ vc
print("linear network has zero bilinear term:",
      np.allclose(f(Va, Vc) - f(Va, 0 * Vc) - f(0 * Va, Vc) + f(0 * Va, 0 * Vc), 0))

# general size: full N x N programmable block needs 2N-1 wires in the third family
for n in (5, 8, 64):
    print(f"  N={n}: full a-b coverage needs {2*n-1} c-wires; "
          f"N c-wires cover {sum(1 for i in range(n) for j in range(n) if abs(i-j) <= n//2)} of {n*n}")

# ---------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 2, figsize=(12, 5.4))
pos = lambda i, j: np.array([i - 0.5 * j, j * np.sqrt(3) / 2])
# position chosen so: b-wires horizontal (fixed j), a-wires run up-left (fixed i),
# c-wires run up-right (fixed i-j)
cols = plt.cm.viridis(np.linspace(0.1, 0.9, N))
for (i, j, k) in nodes:
    p = pos(i, j)
    ax[0].scatter(*p, s=520, color=cols[k], zorder=3, edgecolor="k")
    ax[0].text(*p, f"R{i}{j}\nc{k}", ha="center", va="center", fontsize=7.5, color="w", zorder=4)
for (i, j) in [(i, j) for i in range(N) for j in range(N) if abs(i - j) > OFF]:
    p = pos(i, j)
    ax[0].scatter(*p, s=420, color="0.88", zorder=2, edgecolor="0.6")
    ax[0].text(*p, f"R{i}{j}", ha="center", va="center", fontsize=7.5, color="0.4", zorder=4)
ax[0].set_title("Your drawing, re-indexed: colour = which c-wire touches the node\n"
                "(c index = i − j + 2; grey = a–b crossings with no c-wire)", fontsize=10)
ax[0].set_aspect("equal"); ax[0].axis("off")

x = np.arange(N); w = 0.38
ax[1].bar(x - w / 2, bil, w, label="tri-grid read-out  I_b[j]")
ax[1].bar(x + w / 2, np.correlate(Va, Vc, "same"), w, label="np.correlate(Va, Vc, 'same')")
ax[1].set_xticks(x); ax[1].set_xticklabels([f"b{j}" for j in x])
ax[1].axhline(0, color="k", lw=0.6); ax[1].legend(fontsize=9)
ax[1].set_title("Gated devices, uniform γ: one settle = cross-correlation", fontsize=10)
plt.tight_layout(); plt.savefig("/home/rachel/AIWork/work/trigrid.png", dpi=140)
print("\nsaved trigrid.png")
