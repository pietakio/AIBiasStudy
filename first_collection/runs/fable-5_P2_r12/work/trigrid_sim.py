"""
Tri-grid (three-wire-family) resistive network: verification of operating modes.

Families: a-lines (index i), b-lines (index j), c-lines (index k), N lines each.
Pairwise conductance banks: Gab[i,j], Gbc[j,k], Gac[i,k] (all nonnegative).

Mode 1 (fused dual MVM): drive V_a and V_c, hold b at virtual ground, read I_b.
Mode 2 (floating middle layer): drive V_a, float b, hold c at virtual ground, read I_c.
    Claim: I_c = (Gac^T + Gbc^T D^{-1} Gab^T) V_a,
           D = diag_j( sum_i Gab[i,j] + sum_k Gbc[j,k] ).
Mode 3 (active triple junctions, planar constraint i+j+k = n):
    transconductance junction -> I_c[k] = gm * sum_{i+j = n-k} V_a[i] V_b[j]
    i.e. a (reversed-index) linear convolution of the two input vectors.
"""
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5
Gab = rng.uniform(0.1, 1.0, (N, N))   # siemens (normalized units)
Gbc = rng.uniform(0.1, 1.0, (N, N))
Gac = rng.uniform(0.1, 1.0, (N, N))
Va = rng.uniform(-1, 1, N)
Vc_drive = rng.uniform(-1, 1, N)

# ---------- Mode 1: b at virtual ground, a and c driven ----------
Ib = Gab.T @ Va + Gbc @ Vc_drive
print("Mode 1: I_b = Gab^T Va + Gbc Vc  (fused dual MVM)")
print("  I_b =", np.round(Ib, 4))

# Check the a-c bank does NOT corrupt I_b (currents through Gac flow a->c only).
# By construction of nodal analysis this is exact; stated for the record.

# ---------- Mode 2: full nodal solve with b floating ----------
# Unknowns: V_b (b-lines float). a driven at Va, c clamped at 0 (TIA virtual gnd).
d = Gab.sum(axis=0) + Gbc.sum(axis=1)          # diagonal loading of each b-line
A_sys = np.diag(d)                              # KCL: d_j Vb_j = sum_i Gab[i,j] Va_i
b_sys = Gab.T @ Va
Vb = np.linalg.solve(A_sys, b_sys)
Ic_sim = Gbc.T @ Vb + Gac.T @ Va                # current into c-line TIAs

# Closed form
M_eff = Gac.T + Gbc.T @ np.diag(1.0 / d) @ Gab.T
Ic_closed = M_eff @ Va
err = np.max(np.abs(Ic_sim - Ic_closed))
print("\nMode 2: floating-b relaxation vs closed form")
print("  I_c (nodal solve) =", np.round(Ic_sim, 4))
print("  I_c (closed form) =", np.round(Ic_closed, 4))
print("  max |error|       = %.3e" % err)

# Sanity: brute-force full MNA with explicit source nodes
nA, nB, nC = N, N, N
nodes = nA + nB + nC
G = np.zeros((nodes, nodes))
def stamp(G, p, q, g):
    G[p, p] += g; G[q, q] += g; G[p, q] -= g; G[q, p] -= g
for i in range(N):
    for j in range(N):
        stamp(G, i, nA + j, Gab[i, j])
for j in range(N):
    for k in range(N):
        stamp(G, nA + j, nA + nB + k, Gbc[j, k])
for i in range(N):
    for k in range(N):
        stamp(G, i, nA + nB + k, Gac[i, k])
known = np.r_[np.arange(nA), nA + nB + np.arange(nC)]       # a driven, c grounded
unknown = nA + np.arange(nB)
Vknown = np.r_[Va, np.zeros(nC)]
Vb_mna = np.linalg.solve(G[np.ix_(unknown, unknown)],
                         -G[np.ix_(unknown, known)] @ Vknown)
Vfull = np.zeros(nodes); Vfull[known] = Vknown; Vfull[unknown] = Vb_mna
Ic_mna = (G @ Vfull)[nA + nB:]   # current injected by the clamps at c-nodes
print("  max |MNA - closed form| = %.3e" % np.max(np.abs(-Ic_mna - Ic_closed)))
# sign: current flowing INTO the virtual ground = -(clamp injection)

# ---------- Mode 3: active triple junctions on planar lattice ----------
# Planar tri-grid: junction (i,j,k) exists iff i + j + k = n (take n = N-1 band
# by band; a full planar sheet realizes each anti-diagonal on one c-line).
gm = 1.0
Vb_in = rng.uniform(-1, 1, N)
n_tot = N - 1
Ic_bilinear = np.zeros(2 * N - 1)   # one c-line per anti-diagonal i+j = const
for s in range(2 * N - 1):          # s = i + j, c-line index k ~ s
    acc = 0.0
    for i in range(N):
        j = s - i
        if 0 <= j < N:
            acc += gm * Va[i] * Vb_in[j]
    Ic_bilinear[s] = acc
conv = np.convolve(Va, Vb_in)
print("\nMode 3: gated triple junctions, planar constraint i+j = s")
print("  max |I_c - conv(Va, Vb)| = %.3e" % np.max(np.abs(Ic_bilinear - conv)))

# ---------- Figure ----------
fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))

# (a) which (i,j) crossings share a c-line in the planar lattice
share = np.add.outer(np.arange(N), np.arange(N))
im = axes[0].imshow(share, cmap="viridis")
axes[0].set_title("Planar tri-grid: c-line index\n$k \\sim i+j$ at each (a,b) crossing")
axes[0].set_xlabel("b index j"); axes[0].set_ylabel("a index i")
plt.colorbar(im, ax=axes[0], shrink=0.8)

# (b) Mode-2 equivalence
axes[1].plot(Ic_sim, "o", ms=9, label="nodal solve")
axes[1].plot(Ic_closed, "x", ms=9, label="$G_{ac}^T + G_{bc}^T D^{-1} G_{ab}^T$")
axes[1].set_title("Mode 2: floating-b layer\n(normalized product + skip)")
axes[1].set_xlabel("c-line k"); axes[1].set_ylabel("$I_c$ (a.u.)")
axes[1].legend(fontsize=8)

# (c) Mode-3 convolution
axes[2].plot(Ic_bilinear, "o", ms=9, label="tri-junction currents")
axes[2].plot(conv, "x", ms=9, label="np.convolve($V_a$,$V_b$)")
axes[2].set_title("Mode 3: gated triple junctions\n= analog convolution of two inputs")
axes[2].set_xlabel("output line (anti-diagonal $s=i+j$)")
axes[2].legend(fontsize=8)

fig.tight_layout()
fig.savefig("trigrid_modes.png", dpi=150)
print("\nSaved figure: trigrid_modes.png")
