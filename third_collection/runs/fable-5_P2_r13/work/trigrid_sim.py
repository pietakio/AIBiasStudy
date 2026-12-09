"""
Tri-grid (three-family) resistive network simulator.

Families: a (driven), b (hidden/floating), c (read at virtual ground).
Devices:  G_ab (na x nb), G_bc (nb x nc), G_ac (na x nc),
          G_bb (nb x nb, symmetric, zero diag)  -- intra-layer couplings,
          g_s  (nb,)  -- shunts from b-lines to ground.

We solve the exact Kirchhoff problem on the full graph Laplacian
(no approximations), then compare with the closed-form Schur predictions.
"""
import numpy as np

rng = np.random.default_rng(7)


def solve_trigrid(Va, G_ab, G_bc, G_ac, G_bb=None, g_s=None):
    """Exact circuit solve. Returns (I_c, V_b).
    a-nodes driven at Va, c-nodes at 0 V (virtual ground), b-nodes floating.
    """
    na, nb = G_ab.shape
    nc = G_bc.shape[1]
    if G_bb is None:
        G_bb = np.zeros((nb, nb))
    if g_s is None:
        g_s = np.zeros(nb)
    n = na + nb + nc + 1                      # +1 ground node for shunts
    W = np.zeros((n, n))
    A = slice(0, na); B = slice(na, na + nb); C = slice(na + nb, na + nb + nc)
    gnd = n - 1
    W[A, B] = G_ab;  W[B, C] = G_bc;  W[A, C] = G_ac
    W[B, B] = np.triu(G_bb)               # upper triangle only; W+W.T restores it
    W[na:na + nb, gnd] = g_s
    W = W + W.T                                # symmetric graph
    L = np.diag(W.sum(1)) - W                  # graph Laplacian
    # fixed nodes: a at Va, c and gnd at 0; free nodes: b
    Vfix = np.concatenate([Va, np.zeros(nc + 1)])
    fixed = np.r_[np.arange(na), np.arange(na + nb, n)]
    free = np.arange(na, na + nb)
    Vb = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fixed)] @ Vfix)
    V = np.zeros(n); V[fixed] = Vfix; V[free] = Vb
    # current absorbed by each grounded c-line = sum of currents flowing in
    I_c = W[C, :] @ V                          # since V_c = 0
    return I_c, Vb


# ----------------------------------------------------------------------
# TEST 1: floating middle layer == Schur complement / normalized product
# ----------------------------------------------------------------------
na, nb, nc = 5, 6, 4
G_ab = rng.uniform(0.1, 1.0, (na, nb))        # conductances in mS, say
G_bc = rng.uniform(0.1, 1.0, (nb, nc))
G_ac = rng.uniform(0.0, 0.3, (na, nc))
Va = rng.uniform(-1, 1, na)                   # differential encoding assumed

I_c, Vb = solve_trigrid(Va, G_ab, G_bc, G_ac)
D = np.diag(G_ab.sum(0) + G_bc.sum(1))
M_pred = G_ac.T + G_bc.T @ np.linalg.inv(D) @ G_ab.T
err1 = np.max(np.abs(I_c - M_pred @ Va)) / np.max(np.abs(I_c))
print(f"TEST 1  Schur-complement formula:   rel. error = {err1:.2e}")

# ----------------------------------------------------------------------
# TEST 2: shunt-equalized D  ->  exact scaled matrix product (1/d) W2 W1 x
# ----------------------------------------------------------------------
W1 = rng.uniform(0.05, 0.9, (nb, na))         # target first matrix
W2 = rng.uniform(0.05, 0.9, (nc, nb))         # target second matrix
G_ab2, G_bc2 = W1.T.copy(), W2.T.copy()
dsums = G_ab2.sum(0) + G_bc2.sum(1)
d = dsums.max() * 1.05
g_s = d - dsums                               # equalizing shunts (>=0)
x = rng.uniform(-1, 1, na)
I_c2, _ = solve_trigrid(x, G_ab2, G_bc2, np.zeros((na, nc)), g_s=g_s)
target = (W2 @ W1 @ x) / d
err2 = np.max(np.abs(I_c2 - target)) / np.max(np.abs(target))
print(f"TEST 2  one-shot product W2·W1·x:   rel. error = {err2:.2e}")
print(f"        digital  (W2 W1 x)/d : {np.array2string(target, precision=4)}")
print(f"        analog   I_c         : {np.array2string(I_c2,   precision=4)}")

# ----------------------------------------------------------------------
# TEST 3: intra-layer couplings -> one-step M-matrix system solve
#         (1-D Poisson problem solved by the physics)
# ----------------------------------------------------------------------
nb3 = 30
g = 1.0                                        # chain coupling
G_bb = np.diag(np.full(nb3 - 1, g), 1); G_bb = G_bb + G_bb.T
eps = 1e-3                                     # weak readout taps
G_ab3 = eps * np.eye(nb3)                      # inject source pattern
G_bc3 = eps * np.eye(nb3)                      # read solution
xs = np.linspace(0, 1, nb3)
rho = np.exp(-((xs - 0.35) / 0.08) ** 2) + 0.5 * np.exp(-((xs - 0.75) / 0.05) ** 2)
gs3 = np.zeros(nb3); gs3[0] = gs3[-1] = 50.0   # near-Dirichlet boundary pins
_, Vb3 = solve_trigrid(rho, G_ab3, G_bc3, np.zeros((nb3, nb3)), G_bb=G_bb, g_s=gs3)
# digital reference: (D - G_bb)^{-1} G_ab^T rho with same D
D3 = np.diag(G_ab3.sum(0) + G_bc3.sum(1) + G_bb.sum(1) + gs3)
ref = np.linalg.solve(D3 - G_bb, G_ab3.T @ rho)
err3 = np.max(np.abs(Vb3 - ref)) / np.max(np.abs(ref))
print(f"TEST 3  one-step Poisson solve:     rel. error = {err3:.2e}")

# ----------------------------------------------------------------------
# TEST 4: role permutation -- same devices, swap driven/hidden/read roles
# ----------------------------------------------------------------------
# reuse TEST 1 devices, now drive c, float b, read a:
I_a, _ = solve_trigrid(Va[:nc] if nc <= na else None, G_bc.T, G_ab.T, G_ac.T)
M_pred_rev = G_ac + G_ab @ np.linalg.inv(D) @ G_bc
err4 = np.max(np.abs(I_a - M_pred_rev @ Va[:nc])) / np.max(np.abs(I_a))
print(f"TEST 4  role-permuted operator:     rel. error = {err4:.2e}")

# ----------------------------------------------------------------------
# signal attenuation vs. depth (cascaded hidden layers, all passive)
# ----------------------------------------------------------------------
gains = []
depths = range(1, 7)
for depth in depths:
    nmid = 8
    v = rng.uniform(0.5, 1.0, nmid)
    gain = 1.0
    for _ in range(depth):
        Gf = rng.uniform(0.1, 1.0, (nmid, nmid))
        Gb = rng.uniform(0.1, 1.0, (nmid, nmid))
        Dd = Gf.sum(0) + Gb.sum(1)
        v = (Gf.T @ v) / Dd
        gain = np.max(np.abs(v))
    gains.append(gain)
print("Depth vs. residual signal fraction:",
      [f"{d}:{g:.3f}" for d, g in zip(depths, gains)])

# ----------------------------------------------------------------------
# Figure
# ----------------------------------------------------------------------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, ax = plt.subplots(1, 3, figsize=(13, 3.8))

w = 0.38
idx = np.arange(nc)
ax[0].bar(idx - w / 2, target, w, label=r"digital $(W_2W_1x)/d$", color="#4878a8")
ax[0].bar(idx + w / 2, I_c2, w, label=r"analog tri-grid $I_c$", color="#e07b54")
ax[0].set_xlabel("output line $k$"); ax[0].set_ylabel("current (a.u.)")
ax[0].set_title("One-shot matrix product (Mode 2)"); ax[0].legend(fontsize=8)

ax[1].plot(xs, ref / ref.max(), "k-", lw=2, label="digital $(D-G_{bb})^{-1}\\rho$")
ax[1].plot(xs, Vb3 / ref.max(), "o", ms=4, mfc="none", mec="#e07b54",
           label="floating-layer voltages $V_b$")
ax[1].plot(xs, rho / rho.max() * 0.3, ":", color="gray", label=r"source $\rho$ (scaled)")
ax[1].set_xlabel("position"); ax[1].set_ylabel("normalized $V$")
ax[1].set_title("One-step Poisson solve (Mode 3)"); ax[1].legend(fontsize=8)

ax[2].semilogy(list(depths), gains, "s-", color="#4878a8")
ax[2].set_xlabel("number of cascaded floating layers")
ax[2].set_ylabel("residual signal fraction")
ax[2].set_title("Cost: passive attenuation vs. depth")
ax[2].grid(alpha=0.3)

fig.suptitle("Tri-grid (three-family) resistive network: exact circuit solution vs. theory", y=1.02)
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid_results.png", dpi=150, bbox_inches="tight")
print("Figure saved: trigrid_results.png")
