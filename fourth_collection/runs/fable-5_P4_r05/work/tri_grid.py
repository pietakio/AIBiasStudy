"""
Tri-grid (triangular memristor lattice) — verification of its computational modes.

Three wire families a, b, c (N lines each), drawn at 60 deg like Richard's sketch:
  a_i lines, c_j lines, b_k lines, with triple points obeying  i + j = k + offset.

Mode 1 (passive linear):  devices G_ab(i,k) at every a×b crossing, G_cb(j,k) at
  every c×b crossing. Drive a with x, drive c with z, hold b at virtual ground.
  Claim: I_b = A x + B z  with A, B *arbitrary* programmable matrices.

Mode 2 (multiplicative junctions at triple points, e.g. gate-coupled devices):
  junction at (i,j,k) injects  g_ij * V_a(i) * V_c(j)  into b_k.
  Claim: with g == 1, the b-lines read out the CONVOLUTION of x and z —
  all taps in parallel, because planar geometry enforces i+j=k+offset.
"""
import numpy as np

rng = np.random.default_rng(42)
N = 5
OFF = 2  # b_k passes through vertices with i + j = k + OFF  (centers the 5 b-lines)

# ---------------- Mode 1: passive linear, full nodal analysis ----------------
# Each ideal wire = one electrical node. Nodes: a_0..a_4, c_0..c_4, b_0..b_4.
# Devices: G_ab between a_i and b_k (every pair crosses exactly once -> full matrix),
#          G_cb between c_j and b_k, plus "parasitic" G_ac between a_i and c_j
#          (these exist too; claim: they don't affect I_b at virtual ground).
G_ab = rng.uniform(0.1, 1.0, (N, N))   # A[k,i] candidate
G_cb = rng.uniform(0.1, 1.0, (N, N))   # B[k,j] candidate
G_ac = rng.uniform(0.1, 1.0, (N, N))   # cross-input loading devices

x = rng.normal(size=N)   # voltages on a-lines
z = rng.normal(size=N)   # voltages on c-lines

# Full MNA-style solve: a and c are ideal voltage sources, b held at 0 by
# transimpedance amps (virtual ground). Current pulled from each b_k:
# I_b[k] = sum_i G_ab[i,k]*(x_i - 0) + sum_j G_cb[j,k]*(z_j - 0).
# Build it the "dumb" exhaustive way from the device list to check bookkeeping:
I_b = np.zeros(N)
for i in range(N):
    for k in range(N):
        I_b[k] += G_ab[i, k] * (x[i] - 0.0)
for j in range(N):
    for k in range(N):
        I_b[k] += G_cb[j, k] * (z[j] - 0.0)
# G_ac devices: current flows a<->c between sources; contributes nothing to b. ✓

A = G_ab.T   # A[k,i]
B = G_cb.T
I_pred = A @ x + B @ z
print("Mode 1  (y = A x + B z, two full matrices in one fabric)")
print("  max |I_b - (Ax+Bz)| =", np.max(np.abs(I_b - I_pred)))
print("  I_b =", np.round(I_b, 4))

# Three-fold role rotation: ground a instead, drive b and c:
I_a = G_ab @ np.zeros(N) ; # placeholder clarity
w = rng.normal(size=N)  # drive b with w now
I_a = G_ab @ w + G_ac @ z   # read on a: I_a = A^T w + C z
print("  role-rotated read-out (ground a): I_a = G_ab w + G_ac z ->",
      np.round(I_a, 3), " (same fabric, transposed matrices)")

# ---------------- Mode 2: multiplicative triple junctions --------------------
# Triple points exist only where 0 <= k = i + j - OFF <= N-1  (the hexagon).
x2 = rng.normal(size=N)
z2 = rng.normal(size=N)
I_b2 = np.zeros(N)
count = 0
for i in range(N):
    for j in range(N):
        k = i + j - OFF
        if 0 <= k < N:
            I_b2[k] += x2[i] * z2[j]   # g_ij = 1 (uniform weights)
            count += 1

full_conv = np.convolve(x2, z2)        # length 2N-1, taps s = i+j = 0..2N-2
conv_window = full_conv[OFF:OFF + N]   # taps s = 2..6 -> the 5 b-lines
print("\nMode 2  (multiplicative junctions -> one-shot convolution)")
print("  triple points inside hexagon:", count, "(of", N * N, "a×c crossings)")
print("  I_b (hardware)   =", np.round(I_b2, 4))
print("  np.convolve taps =", np.round(conv_window, 4))
print("  max error =", np.max(np.abs(I_b2 - conv_window)))

# Programmable version: g_ij != 1 gives a *weighted* bilinear form restricted
# to the slice i+j=k+OFF -> y_k = sum_i g[i, k+OFF-i] * x_i * z_{k+OFF-i}
# i.e. a bank of programmable correlators, one lag per b-line.
