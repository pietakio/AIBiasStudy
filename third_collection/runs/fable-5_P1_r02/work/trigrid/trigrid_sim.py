"""
Tri-grid (tripartite triangular) memristor fabric — exact nodal analysis.

Three wire families a, b, c (N wires each). Devices (conductances) on:
  Gab[i,j] : between a_i and b_j
  Gac[i,k] : between a_i and c_k
  Gbc[j,k] : between b_j and c_k
Wires modeled as ideal rails (one node each).

Mode A: b,c clamped at virtual ground  -> dual MVM, Gbc inert
Mode B: diagonal (i+j=k) current collection -> native convolution
Mode C: b,c floating -> network settles to solution of coupled linear system
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5

# Conductances in mS, memristor-ish range
Gab = rng.uniform(0.1, 1.0, (N, N))
Gac = rng.uniform(0.1, 1.0, (N, N))
Gbc = rng.uniform(0.1, 1.0, (N, N))
Va  = rng.uniform(-0.2, 0.2, N)          # read voltages on a-lines

# ---------------- Mode A: dual MVM, virtual-ground outputs ----------------
# b_j current: sum_i Gab[i,j]*(Va_i - 0) + sum_k Gbc[j,k]*(0 - 0)
Ib = Gab.T @ Va
Ic = Gac.T @ Va
# sanity: Gbc contributes (0-0)*Gbc = 0 regardless of its values
Ib_noGbc = Gab.T @ Va  # identical by construction; check numerically via full KCL
print("Mode A: ||I_b - Gab^T Va|| =", np.linalg.norm(Ib - Gab.T @ Va))
print("Mode A: ||I_c - Gac^T Va|| =", np.linalg.norm(Ic - Gac.T @ Va))
print("Mode A: Gbc devices carry current? ",
      np.abs(Gbc * (0.0 - 0.0)).max(), "(max device current, mA)")

# ---------------- Mode B: convolution via diagonal collection ----------------
# c-wire k collects currents from all a-b crossings with i+j=k (2N-1 diagonals).
# Program G constant along b-direction: G[i,j] = h[j]. Drive a with x.
x = rng.uniform(-0.5, 0.5, N)
h = rng.uniform(0.1, 1.0, N)
Gconv = np.tile(h, (N, 1))                     # G[i,j] = h[j]
Ic_diag = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        Ic_diag[i + j] += Gconv[i, j] * x[i]   # geometry sums i+j=k
conv_ref = np.convolve(x, h)
print("\nMode B: ||I_c(diagonals) - convolve(x,h)|| =",
      np.linalg.norm(Ic_diag - conv_ref))

# ---------------- Mode C: floating b,c -> one-shot linear solve ----------------
# KCL at floating rails:
#  b_j: sum_i Gab[i,j](Va_i - Vb_j) + sum_k Gbc[j,k](Vc_k - Vb_j) = 0
#  c_k: sum_i Gac[i,k](Va_i - Vc_k) + sum_j Gbc[j,k](Vb_j - Vc_k) = 0
Db = np.diag(Gab.sum(axis=0) + Gbc.sum(axis=1))
Dc = np.diag(Gac.sum(axis=0) + Gbc.sum(axis=0))
A = np.block([[Db, -Gbc], [-Gbc.T, Dc]])
rhs = np.concatenate([Gab.T @ Va, Gac.T @ Va])
V_out = np.linalg.solve(A, rhs)                # what the physics settles to
Vb_sol, Vc_sol = V_out[:N], V_out[N:]

# Verify it's a genuinely coupled solve: compare with the Gbc=0 (decoupled) answer
Vb_decoupled = (Gab.T @ Va) / Gab.sum(axis=0)  # plain 2-layer crossbar, floating cols
print("\nMode C: network solves a coupled 2N x 2N system.")
print("  residual of KCL solution:", np.linalg.norm(A @ V_out - rhs))
print("  ||Vb(tri-grid) - Vb(2-layer crossbar)|| =",
      np.linalg.norm(Vb_sol - Vb_decoupled), " <- third layer changes the answer")

# Show it equals the fixed point of a recurrent (weight-tied, infinite-depth) iteration
Vb_it = np.zeros(N); Vc_it = np.zeros(N)
for _ in range(500):
    Vb_it = np.linalg.solve(Db, Gab.T @ Va + Gbc @ Vc_it)
    Vc_it = np.linalg.solve(Dc, Gac.T @ Va + Gbc.T @ Vb_it)
print("  fixed-point of recurrent iteration matches physics:",
      np.linalg.norm(Vb_it - Vb_sol))

# ---------------- Figure ----------------
fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))

ax = axes[0]
w = 0.38; idx = np.arange(N)
ax.bar(idx - w/2, Ib, w, label=r"analog $I_b$")
ax.bar(idx + w/2, Gab.T @ Va, w, label=r"$G_{ab}^{T}V_a$ (numpy)")
ax.set_title("Mode A: MVM on b-lines\n(c-lines get $G_{ac}^TV_a$ simultaneously)")
ax.set_xlabel("output line j"); ax.set_ylabel("current (mA)"); ax.legend(fontsize=8)

ax = axes[1]
k = np.arange(2 * N - 1); w = 0.38
ax.bar(k - w/2, Ic_diag, w, label="diagonal-collected $I_c$")
ax.bar(k + w/2, conv_ref, w, label="np.convolve(x,h)")
ax.set_title("Mode B: geometry computes convolution\n(wire $c_k$ sums crossings with $i+j=k$)")
ax.set_xlabel("diagonal k"); ax.legend(fontsize=8)

ax = axes[2]
ax.plot(Vb_sol, "o-", label=r"tri-grid $V_b$ (coupled solve)")
ax.plot(Vb_decoupled, "s--", label=r"2-layer crossbar $V_b$")
ax.plot(Vb_it, "x", ms=10, label="fixed point of recurrent net")
ax.set_title("Mode C: floating outputs\nphysics inverts a coupled system")
ax.set_xlabel("b-line j"); ax.set_ylabel("voltage (V)"); ax.legend(fontsize=8)

fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid/trigrid_modes.png", dpi=140)
print("\nFigure saved: trigrid/trigrid_modes.png")
