"""
Tri-grid (three-wire-family) resistive array: numerical verification.

Geometry assumed (per Dr. Vance's sketch):
  - a-lines (pink diagonals), driven with voltage vector x
  - b-lines (yellow horizontals), held at virtual ground, currents I_b read out
  - c-lines (green diagonals), either driven with y, or terminated/floating
  - Junction devices are pairwise conductances Gab[j,i], Gbc[j,k], Gac[i,k]
    (a linear 3-terminal Y-junction is equivalent to a delta of pairwise
    conductances, so this covers that case too).

Claims verified:
  (1) With a and c both driven, b at virtual ground:
        I_b = Gab @ x + Gbc @ y          (two MVMs summed in one shot)
  (2) With c-lines terminated by conductances g_k to bias voltages u_k:
        I_b = (Gab + Gbc D^{-1} Gac^T) x + Gbc D^{-1} diag(g) u
      where D = diag(d), d_k = sum_i Gac[i,k] + sum_j Gbc[j,k] + g_k.
      -> effective matrix is a rank-<=Nc modulation of Gab, tunable at
         runtime via terminations WITHOUT reprogramming any memristor,
         plus a programmable affine bias term.
  (3) d/dg_k of the effective matrix is rank-1 (one knob = one rank-1 dial).
  (4) Triangular-lattice (6-point hex) Laplacian stencil has isotropic
      leading-order error, unlike the square 5-point stencil.
"""
import numpy as np

rng = np.random.default_rng(7)
Na, Nb, Nc = 6, 5, 4

Gab = rng.uniform(0.1, 1.0, (Nb, Na))   # S, between a_i and b_j
Gbc = rng.uniform(0.1, 1.0, (Nb, Nc))   # S, between b_j and c_k
Gac = rng.uniform(0.1, 1.0, (Na, Nc))   # S, between a_i and c_k

x = rng.normal(size=Na)                 # operand 1 on a-lines
y = rng.normal(size=Nc)                 # operand 2 on c-lines

# ---------- (1) dual-operand mode: a and c driven, b at virtual ground ----
# KCL at each b node (held at 0 V by TIA): current into TIA is
I_b_pred = Gab @ x + Gbc @ y
# Full nodal check: all node voltages known (a=x, b=0, c=y); compute branch
# currents explicitly and sum into b nodes.
I_b_full = np.zeros(Nb)
for j in range(Nb):
    I_b_full[j] = sum(Gab[j, i] * (x[i] - 0.0) for i in range(Na)) \
                + sum(Gbc[j, k] * (y[k] - 0.0) for k in range(Nc))
print("(1) dual-MVM mode   max|err| =", np.max(np.abs(I_b_pred - I_b_full)))

# ---------- (2) c-lines as a runtime modulation layer ---------------------
g = rng.uniform(0.0, 2.0, Nc)           # termination conductances on c
u = rng.normal(size=Nc)                 # termination bias voltages

# Direct nodal solve for floating c-line voltages Vc:
# KCL at c_k: sum_i Gac[i,k](x_i - Vc_k) + sum_j Gbc[j,k](0 - Vc_k)
#             + g_k (u_k - Vc_k) = 0
d = Gac.sum(axis=0) + Gbc.sum(axis=0) + g
Vc = (Gac.T @ x + g * u) / d
I_b_direct = Gab @ x + Gbc @ Vc

# Closed-form effective affine map:
M_eff = Gab + Gbc @ np.diag(1.0 / d) @ Gac.T
b_off = Gbc @ np.diag(g / d) @ u
I_b_formula = M_eff @ x + b_off
print("(2) modulation mode max|err| =", np.max(np.abs(I_b_direct - I_b_formula)))

# Rank of the modulation term:
upd = Gbc @ np.diag(1.0 / d) @ Gac.T
print("    rank of (M_eff - Gab) =", np.linalg.matrix_rank(upd),
      " (Nc =", Nc, ")")

# ---------- (3) one termination knob = one rank-1 dial ---------------------
k0 = 1
eps = 1e-6
g2 = g.copy(); g2[k0] += eps
d2 = Gac.sum(axis=0) + Gbc.sum(axis=0) + g2
M2 = Gab + Gbc @ np.diag(1.0 / d2) @ Gac.T
dM = (M2 - M_eff) / eps
print("(3) rank of dM/dg_k =", np.linalg.matrix_rank(dM, tol=1e-9))

# ---------- (4) stencil isotropy: square vs triangular lattice -------------
h = 1.0
kmag = 0.5  # |k| h = 0.5
angles = np.linspace(0, 2 * np.pi, 721)
hexdirs = np.array([[np.cos(t), np.sin(t)]
                    for t in np.arange(6) * np.pi / 3])

err_sq, err_hex = [], []
for th in angles:
    kv = kmag * np.array([np.cos(th), np.sin(th)])
    s_sq = (2 / h**2) * ((np.cos(kv[0] * h) - 1) + (np.cos(kv[1] * h) - 1))
    s_hex = (2 / (3 * h**2)) * np.sum(np.cos(h * hexdirs @ kv) - 1)
    err_sq.append(s_sq + kmag**2)    # deviation from exact symbol -|k|^2
    err_hex.append(s_hex + kmag**2)
err_sq, err_hex = np.array(err_sq), np.array(err_hex)

def aniso(e):  # relative spread of the discretization error with angle
    return (e.max() - e.min()) / np.abs(e).mean()

print("(4) square 5-pt stencil error anisotropy :", f"{aniso(err_sq):.3f}")
print("    hex    7-pt stencil error anisotropy :", f"{aniso(err_hex):.2e}")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(subplot_kw={"projection": "polar"}, figsize=(5, 5))
ax.plot(angles, np.abs(err_sq), label="square 5-point")
ax.plot(angles, np.abs(err_hex), label="triangular 6-neighbor")
ax.set_title("|discretization error| of Laplacian symbol vs. direction\n"
             r"($|k|h=0.5$)", fontsize=10)
ax.legend(loc="lower left", bbox_to_anchor=(-0.1, -0.12), fontsize=9)
fig.tight_layout()
fig.savefig("stencil_isotropy.png", dpi=150)
print("    wrote stencil_isotropy.png")
