"""Tri-grid (triangular memristor mesh) — computational properties.

Geometry: nodes (i,j), i,j = 0..N-1.
  a-line i  (like Rachel's Va_i), b-line j (Vb_j), c-line k = i+j (Vc_k).
Delta model: at each node, up to three devices between wire pairs:
  Gab[i,j], Gbc[i,j], Gca[i,j].
Wires are ideal (equipotential).
"""
import numpy as np

rng = np.random.default_rng(7)
N = 8

# ---------------------------------------------------------------- Mode 1:
# Drive a-lines with signal V, ground b and c. Read c currents.
# Program Gca[i,j] = h[j]  (same value along each b-line -> programmable
# in parallel using the b-line as the programming electrode!)
V = rng.normal(size=N)
h = rng.uniform(0.1, 1.0, size=N)          # kernel, stored as conductances
Gca = np.tile(h, (N, 1))                   # Gca[i,j] = h[j]

I_c = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        I_c[i + j] += Gca[i, j] * V[i]     # device current into grounded c-line

conv = np.convolve(h, V)                   # 'full' convolution, length 2N-1
print("Mode 1 — convolution by geometry:")
print("  max |I_c - np.convolve(h,V)| =", np.max(np.abs(I_c - conv)))

# ---------------------------------------------------------------- Mode 2:
# Same drive, but read b AND c currents simultaneously:
# two different linear maps of the same input, one shot, two ports.
Gab = rng.uniform(0.1, 1.0, size=(N, N))
I_b = np.zeros(N)
for i in range(N):
    for j in range(N):
        I_b[j] += Gab[i, j] * V[i]         # ordinary crossbar MVM on port b
M1 = Gab.T
print("\nMode 2 — simultaneous dual read:")
print("  max |I_b - M1 @ V| =", np.max(np.abs(I_b - M1 @ V)),
      " (while I_c above is still the convolution)")

# ---------------------------------------------------------------- Mode 3:
# Let the b-lines FLOAT. Drive a, ground c. The mesh physically relaxes:
# b-lines become hidden units with divisive normalization (a Schur
# complement of the full conductance Laplacian).
Gbc = rng.uniform(0.1, 1.0, size=(N, N))

# Closed form from Kirchhoff at each floating b-line:
Vb = (Gab * V[:, None]).sum(axis=0) / (Gab + Gbc).sum(axis=0)
I_c3 = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        I_c3[i + j] += Gca[i, j] * V[i] + Gbc[i, j] * Vb[j]

# Brute-force check: build the full wire-level Laplacian and solve.
nA, nB, nC = N, N, 2 * N - 1
n = nA + nB + nC
L = np.zeros((n, n))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i in range(N):
    for j in range(N):
        a, b, c = i, nA + j, nA + nB + i + j
        add(a, b, Gab[i, j]); add(b, c, Gbc[i, j]); add(c, a, Gca[i, j])
known = np.r_[V, np.zeros(nC)]             # a driven, c grounded
idxA = np.arange(nA); idxB = np.arange(nA, nA + nB)
idxC = np.arange(nA + nB, n)
idxK = np.r_[idxA, idxC]
Vb_full = np.linalg.solve(L[np.ix_(idxB, idxB)],
                          -L[np.ix_(idxB, idxK)] @ known)
Vall = np.zeros(n); Vall[idxA] = V; Vall[idxB] = Vb_full
I_c_full = (L @ Vall)[idxC]                # current drawn at c terminals

print("\nMode 3 — floating middle family (passive relaxation):")
print("  max |closed form Vb - Kirchhoff solve| =",
      np.max(np.abs(Vb - Vb_full)))
print("  max |I_c (2-layer net form) - full solve| =",
      np.max(np.abs(I_c3 - (-I_c_full))))
print("  -> I_c = Schur complement (L_ca - L_cb L_bb^-1 L_ba) acting on V")
print("  -> equivalently: hidden layer Vb_j = (sum_i Gab_ij V_i) /"
      " (sum_i Gab_ij + Gbc_ij)   [division! by passive physics]")

# ---------------------------------------------------------------- Y-node:
# Variant: one memristive dot per node, all three wires contact it
# (star). Floating center -> divisive normalization / gain control.
print("\nY-node variant — divisive normalization:")
ga, gc = 1.0, 1.0
for gb, Vbg in [(0.2, 1.0), (1.0, 1.0), (5.0, 1.0)]:
    Va_test = 1.0
    u = (ga * Va_test + gb * Vbg) / (ga + gb + gc)
    print(f"  gb={gb:4.1f}:  I_c per unit Va = {ga*gc/(ga+gb+gc):.3f}"
          f"   (gain shrinks as 'inhibitory' gb grows)")
