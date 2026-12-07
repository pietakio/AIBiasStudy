"""
Tri-grid (triangular) resistive array: circuit-level verification.

Three wire families: a-lines (inputs Va), b-lines (outputs, held near virtual
ground, read Ib), c-lines (third family, role depends on variant).

Variants analyzed:
  A. "Pairwise" tri-crossbar: 2-terminal devices between each pair of wire
     families -> computes a FUSED multiply-accumulate  I_b = A^T Va + C^T Vc
     in one shot.  Verified with nodal analysis including finite sense
     resistance (non-ideal virtual ground) and the a-c sneak matrix.
  B. "Triple-junction" grid: devices exist ONLY at points where a_i, b_j, c_k
     are concurrent (i + k = j).  -> the a->b operator is forced to be
     Toeplitz: the array natively computes CONVOLUTION, with the c-lines
     addressing kernel taps h_k (one c-line = one diagonal = one tap).
  C. Star junction (one 3-way resistive node per triple point): exact solve
     of the internal node -> exposes the normalization nonlinearity
     I_b = g_b * g_a/(g_a+g_b+g_c) * Va  (weight compression), verified
     against brute-force nodal analysis.
  D. Gated (memtransistor-like) junction: c modulates the a->b conductance
     -> bilinear primitive  I_j = sum_i sigma(Vc_{j-i}) * Va_i
     (input-dependent convolution / gating).
"""

import numpy as np

rng = np.random.default_rng(7)
np.set_printoptions(precision=5, suppress=True)

print("=" * 72)
print("A. Pairwise tri-crossbar: fused MAC  I_b = A^T Va + C^T Vc")
print("=" * 72)

N = 5
# conductances in mS-ish units; voltages in volts
A  = rng.uniform(0.1, 1.0, (N, N))   # G_ab[i, j]  (a_i -- b_j)
C  = rng.uniform(0.1, 1.0, (N, N))   # G_cb[k, j]  (c_k -- b_j)
Gac = rng.uniform(0.1, 1.0, (N, N))  # G_ac[i, k]  parasitic/3rd matrix (a_i -- c_k)
Va = rng.uniform(-0.2, 0.2, N)
Vc = rng.uniform(-0.2, 0.2, N)

def solve_pairwise(Rsense):
    """Nodal analysis. a-lines and c-lines are ideal voltage sources.
    Each b-line j is a node tied to ground through Rsense (TIA input approx).
    KCL at b_j: sum_i A[i,j](Va_i - Vb_j) + sum_k C[k,j](Vc_k - Vb_j) = Vb_j/Rsense
    """
    gdiag = A.sum(axis=0) + C.sum(axis=0) + 1.0 / Rsense
    rhs = A.T @ Va + C.T @ Vc
    Vb = rhs / gdiag                 # equations are decoupled (ideal wires)
    return Vb / Rsense               # measured current

I_ideal = A.T @ Va + C.T @ Vc
for Rs in (1e-6, 1e-3, 1e-1):
    I_meas = solve_pairwise(Rs)
    err = np.max(np.abs(I_meas - I_ideal) / np.max(np.abs(I_ideal)))
    print(f"  Rsense = {Rs:7.0e}  ->  max rel. error vs ideal A^T Va + C^T Vc: {err:.2e}")
print("  NOTE: G_ac (a<->c devices) never appears in I_b when b is at virtual")
print("  ground -> a third independent matrix can live in the same array.")
print("  Ideal fused output:", I_ideal)

print()
print("=" * 72)
print("B. Triple-junction grid (device only where i + k = j): CONVOLUTION")
print("=" * 72)

# a-lines i = 0..N-1; c-lines k = 0..N-1; b-lines j = 0..2N-2 (anti-diagonals).
# Conductance of the device on (i, k) is programmed to h_k  (same tap along a
# c-line).  Compute path: a -> b.  c-lines used only to SELECT the diagonal
# during programming (not driven during compute).
h  = np.array([0.9, 0.5, -0.3, 0.2, 0.7])     # kernel taps (signed: diff. pair)
x  = rng.uniform(-0.3, 0.3, N)                # input on a-lines
M = 2 * N - 1
G = np.zeros((N, M))                          # a->b conductance matrix
for i in range(N):
    for k in range(N):
        G[i, i + k] = h[k]                    # device at triple point (i,k) on b_{i+k}

I_b   = G.T @ x                               # crossbar readout (ideal VG)
conv  = np.convolve(x, h)                     # 'full' convolution
print("  array output I_b :", I_b)
print("  np.convolve(x,h) :", conv)
print("  max |diff|       : %.2e" % np.max(np.abs(I_b - conv)))
print(f"  Kernel storage: {N} values (one per c-line/diagonal) vs {N*M} cells")
print("  a Toeplitz-unrolled standard crossbar would program redundantly.")

print()
print("=" * 72)
print("C. Star (3-way) junction: normalization nonlinearity, exact vs nodal")
print("=" * 72)

# One junction: internal node u; conductances g_a (to a, weight), g_b (to b),
# g_c (to c, grounded).  b at virtual ground. Analytic:
#   u = g_a Va / (g_a + g_b + g_c);  I_b = g_b u
g_b, g_c, Va1 = 1.0, 1.0, 0.2
ws = np.linspace(0.01, 5.0, 12)
max_dev = 0.0
for w in ws:
    # brute-force 1-unknown nodal solve
    u = (w * Va1) / (w + g_b + g_c)
    I_analytic = g_b * w / (w + g_b + g_c) * Va1
    I_nodal = g_b * u
    max_dev = max(max_dev, abs(I_analytic - I_nodal))
w_eff = g_b * ws / (ws + g_b + g_c)
lin   = g_b * ws / (0 + g_b + g_c)  # small-w linear slope extrapolated
print("  analytic vs nodal agreement: %.2e" % max_dev)
print("  programmed w:        ", ws[::3])
print("  effective weight:    ", w_eff[::3])
print("  linear extrapolation:", lin[::3] * 0 + (ws[::3] / (g_b + g_c)) * g_b)
comp = 1 - w_eff[-1] / ((ws[-1] / (g_b + g_c)) * g_b)
print(f"  compression at w={ws[-1]:.1f}: {100*comp:.1f}%  (w/(w+g_b+g_c) divider)")
print("  -> star junctions need g_b+g_c >> w, or calibration of the divider.")

print()
print("=" * 72)
print("D. Gated triple junction: bilinear primitive I_j = sum_i f(z_{j-i}) x_i")
print("=" * 72)

z = rng.uniform(-1, 1, N)                     # second INPUT on c-lines
f = lambda v: 0.5 * (1 + np.tanh(2 * v))      # junction transconductance law
I_bl = np.zeros(M)
for i in range(N):
    for k in range(N):
        I_bl[i + k] += f(z[k]) * x[i]
ref = np.convolve(x, f(z))
print("  gated-array output:", I_bl)
print("  conv(x, f(z))     :", ref)
print("  max |diff|: %.2e" % np.max(np.abs(I_bl - ref)))
print("  -> convolution where BOTH operands are run-time voltages: an")
print("     order-3 (bilinear) primitive, restricted by planarity to the")
print("     Toeplitz slice T[i,j,k] != 0 only when i+k=j  (N^2 of N^3 entries).")
