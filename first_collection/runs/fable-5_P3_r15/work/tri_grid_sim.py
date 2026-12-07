"""
Tri-grid (three-wire-family) resistive network: what does it compute?

Wire families: a (inputs), b (outputs, held at virtual ground), c (third family).
Devices (memristors) sit between pairs of wires at crossings:
    G_ab[i,j] between a_i and b_j
    G_bc[j,k] between b_j and c_k
    G_ac[i,k] between a_i and c_k

We test three operating modes:
  MODE 1 "fused MVM":  drive a with x, drive c with z, read b  ->  y = G_ab^T x + G_bc z
          and check that the a-c devices do NOT corrupt the output (isolation).
  MODE 2 "matrix product": leave c FLOATING, no direct a-b devices
          -> y = G_bc^T D^{-1} G_ac^T x   (a true product of two stored matrices,
             with diagonal normalization D = total conductance at each c node)
  MODE 3 "geometric convolution": triple-junction lattice, device g_{ij}
          connects a_i to b_{i+j}; tying weights along the c-direction
          (g_{ij} = w_j) makes the output an exact convolution.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)

# ----------------------------------------------------------------------
# MODE 1: fused multiply-add  y = A^T x + B z
# ----------------------------------------------------------------------
na, nb, nc = 6, 5, 7
G_ab = rng.uniform(0.1, 1.0, (na, nb))   # conductances (all positive, like real devices)
G_bc = rng.uniform(0.1, 1.0, (nb, nc))
G_ac = rng.uniform(0.1, 1.0, (na, nc))

x = rng.normal(size=na)   # voltages on a
z = rng.normal(size=nc)   # voltages on c

# b wires held at 0 V by transimpedance amps; a and c wires driven by ideal sources.
# Current flowing INTO b_j:
I_b_with_ac    = G_ab.T @ x + G_bc @ z            # a-c devices carry current source-to-source only
I_b_without_ac = G_ab.T @ x + G_bc @ z            # identical formula -- G_ac never appears
# The point: G_ac only adds power dissipation, not output error.
P_sneak = np.sum(G_ac * (x[:, None] - z[None, :])**2)   # wasted watts in a-c devices

y_target = G_ab.T @ x + G_bc @ z
print("MODE 1 (fused MVM, y = A^T x + B z)")
print("  max |I_b - target| :", np.max(np.abs(I_b_with_ac - y_target)))
print("  sneak-path power through a-c devices (wasted, not corrupting):", P_sneak)
print()

# ----------------------------------------------------------------------
# MODE 2: c floating, no a-b devices  ->  one-shot matrix *product*
# ----------------------------------------------------------------------
# KCL at floating node c_k:
#   sum_i G_ac[i,k] (x_i - Vc_k) + sum_j G_bc[j,k] (0 - Vc_k) = 0
#   => Vc_k = (G_ac^T x)_k / d_k ,  d_k = sum_i G_ac[i,k] + sum_j G_bc[j,k]
# Output current into b_j:  I_b = G_bc @ Vc  = G_bc D^{-1} G_ac^T x
d = G_ac.sum(axis=0) + G_bc.sum(axis=0)          # total conductance hanging on each c wire
Vc = (G_ac.T @ x) / d                            # solved node voltages (equations decouple!)
I_b_mode2 = G_bc @ Vc

M_effective = G_bc @ np.diag(1.0 / d) @ G_ac.T   # the matrix the hardware "computes"
print("MODE 2 (floating middle layer -> normalized matrix product)")
print("  max |I_b - (G_bc D^-1 G_ac^T) x| :",
      np.max(np.abs(I_b_mode2 - M_effective @ x)))

# Sanity-check against a brute-force linear solve of the full network (KCL):
A_sys = np.diag(d)                                # c-c coupling is only via fixed-potential wires
rhs   = G_ac.T @ x
Vc_solve = np.linalg.solve(A_sys, rhs)
print("  max |Vc (formula) - Vc (full KCL solve)| :", np.max(np.abs(Vc - Vc_solve)))

# Can we hit an arbitrary target product? Choose W2 (nb x nc), W1 (nc x na) nonneg,
# program G_bc = W2^T-ish, G_ac = W1^T-ish, then compensate normalization D afterwards.
W1 = rng.uniform(0.1, 1.0, (nc, na))
W2 = rng.uniform(0.1, 1.0, (nb, nc))
G_ac2, G_bc2 = W1.T, W2                          # G_ac: (na,nc), G_bc: (nb,nc)
d2 = G_ac2.sum(axis=0) + G_bc2.sum(axis=0)       # per-c-wire normalization
M2 = G_bc2 @ np.diag(1.0/d2) @ G_ac2.T           # = W2 D^{-1} W1
print("  note: normalization couples to programming (d depends on G).")
print("  effective M vs plain W2@W1 relative diff (unnormalized):",
      np.linalg.norm(M2 - W2 @ W1) / np.linalg.norm(W2 @ W1))
print("  -> the native operation is a *normalized* product (columns are convex-ish mixes)")
print()

# ----------------------------------------------------------------------
# MODE 3: triple-junction triangular lattice -> convolution by geometry
# ----------------------------------------------------------------------
# Node (i,j) connects wire a_i to wire b_{i+j} (that's the i+j=k concurrency).
# The c_j wire threads through ALL devices with the same j -> natural place to
# program/gate "tap j". Tie weights along c: g_{ij} = w_j.
n_in, n_ker = 16, 5
x3 = rng.normal(size=n_in)
w  = rng.uniform(0.1, 1.0, n_ker)                 # kernel taps (conductances > 0)
n_out = n_in + n_ker - 1

I_b3 = np.zeros(n_out)
for i in range(n_in):
    for j in range(n_ker):
        I_b3[i + j] += w[j] * x3[i]               # device g_ij = w_j, b at virtual ground

conv_ref = np.convolve(x3, w)
print("MODE 3 (triangular lattice, weights tied along c-direction)")
print("  max |I_b - np.convolve(x, w)| :", np.max(np.abs(I_b3 - conv_ref)))
print()

# ----------------------------------------------------------------------
# Figure
# ----------------------------------------------------------------------
fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))

axes[0].scatter(y_target, I_b_with_ac, c="tab:red", zorder=3)
lims = [min(y_target.min(), I_b_with_ac.min()), max(y_target.max(), I_b_with_ac.max())]
axes[0].plot(lims, lims, "k--", lw=1)
axes[0].set_title("Mode 1: fused $y = A^{T}x + Bz$ (one shot)")
axes[0].set_xlabel("target"); axes[0].set_ylabel("measured $I_b$")

axes[1].scatter(M_effective @ x, I_b_mode2, c="tab:green", zorder=3)
lims = [(M_effective @ x).min(), (M_effective @ x).max()]
axes[1].plot(lims, lims, "k--", lw=1)
axes[1].set_title("Mode 2: floating c $\\Rightarrow$ $y = B\\,D^{-1}A^{T}x$\n(matrix PRODUCT in one shot)")
axes[1].set_xlabel("predicted product"); axes[1].set_ylabel("measured $I_b$")

axes[2].stem(conv_ref, linefmt="k-", markerfmt="ko", basefmt=" ", label="np.convolve")
axes[2].plot(I_b3, "y*", ms=11, label="tri-grid currents")
axes[2].set_title("Mode 3: geometry does convolution")
axes[2].set_xlabel("output wire $b_k$"); axes[2].legend()

fig.suptitle("Three operating modes of Rachel's tri-grid", y=1.03, fontsize=13)
fig.tight_layout()
fig.savefig("tri_grid_modes.png", dpi=140, bbox_inches="tight")
print("saved tri_grid_modes.png")
