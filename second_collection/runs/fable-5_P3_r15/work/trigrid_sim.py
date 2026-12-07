"""
Tri-grid analog computing simulation
------------------------------------
Three wire families (a: pink, b: yellow, c: green) meeting at triple
junctions on a triangular lattice. Junction (i, j) of families a and b
also lies on green line k = i + j   (the 60-degree concurrency constraint).

We treat drivers as ideal voltage sources and read-out lines as ideal
virtual grounds (standard TIA read-out, same assumption as a crossbar),
so each line is one circuit node and KCL gives the read-out currents.
"""

import numpy as np

rng = np.random.default_rng(7)
N = 5                      # lines per family (like Rachel's sketch)
K = 2 * N - 1              # green lines needed to cover ALL junctions

print("=" * 64)
print(f"Tri-grid: {N} pink (a), {N} yellow (b), {K} green (c) lines")
print(f"Junctions: {N*N}, each on green line k = i + j")
print("=" * 64)

# ---------------------------------------------------------------
# DEMO 1 — pairwise devices at each junction: ONE input vector,
#          TWO simultaneous read-outs (yellow and green), from the
#          same physical plane.
# ---------------------------------------------------------------
g_ab = rng.uniform(0.1, 1.0, (N, N))   # device a_i <-> b_j at junction
g_ac = rng.uniform(0.1, 1.0, (N, N))   # device a_i <-> c_{i+j} at junction
x    = rng.uniform(-1, 1, N)           # input voltages on pink lines
# b and c lines held at virtual ground -> currents by KCL:
I_b = np.array([sum(g_ab[i, j] * x[i] for i in range(N)) for j in range(N)])
I_c = np.zeros(K)
for i in range(N):
    for j in range(N):
        I_c[i + j] += g_ac[i, j] * x[i]

# what are these, algebraically?
M1 = g_ab.T                                     # ordinary matrix
M2 = np.zeros((K, N))                           # 'anti-diagonal-folded' matrix
for i in range(N):
    for j in range(N):
        M2[i + j, i] += g_ac[i, j]
print("\nDEMO 1: dual simultaneous read-out from one input")
print("  I_b == (G_ab^T) x  ->", np.allclose(I_b, M1 @ x))
print("  I_c == (fold G_ac) x ->", np.allclose(I_c, M2 @ x))
print("  => two different matvecs, one input broadcast, one plane")

# ---------------------------------------------------------------
# DEMO 2 — THE HEADLINE: native convolution.
# Program the a<->c device at junction (i,j) to kernel value w[j].
# Crucially, all devices with the same j sit on ONE yellow line,
# so each kernel tap is programmed with a single write line: O(N)
# writes for the whole N x N array.
# Drive pink with signal x, read green currents.
# ---------------------------------------------------------------
w = rng.uniform(0.1, 1.0, N)            # kernel, one tap per yellow line
g = np.zeros((N, N))
for j in range(N):
    g[:, j] = w[j]                      # one write pulse per yellow line
I_c = np.zeros(K)
for i in range(N):
    for j in range(N):
        I_c[i + j] += g[i, j] * x[i]    # physics: KCL at green lines

print("\nDEMO 2: convolution in one shot")
print("  tri-grid I_c  :", np.round(I_c, 4))
print("  np.convolve   :", np.round(np.convolve(x, w), 4))
print("  match ->", np.allclose(I_c, np.convolve(x, w)))

# ---------------------------------------------------------------
# DEMO 3 — green lines as DIAGONAL write lines for an a->b crossbar:
# set all a<->b devices on green line k to h[k]  (one write per green
# line) => G_ab is a HANKEL matrix, and I_b = correlation of x with h.
# A structured N x N matrix programmed in 2N-1 writes instead of N^2.
# ---------------------------------------------------------------
h = rng.uniform(0.1, 1.0, K)
G = np.array([[h[i + j] for j in range(N)] for i in range(N)])  # Hankel
I_b = G.T @ x
ref = np.array([sum(h[i + j] * x[i] for i in range(N)) for j in range(N)])
corr = np.correlate(h, x, mode="valid")   # (h \star x)[j] = sum_i h[i+j] x[i]
print("\nDEMO 3: Hankel matrix via diagonal (green) write lines")
print("  I_b == cross-correlation of h with x ->",
      np.allclose(I_b, corr), " (and KCL check:", np.allclose(I_b, ref), ")")
print(f"  writes needed: tri-grid {K} vs crossbar {N*N}")

# ---------------------------------------------------------------
# DEMO 4 — circulant (torus) variant: k = (i+j) mod N.
# Only N green lines needed (matches Rachel's 5!), and the computed
# operation is CIRCULAR convolution -> diagonalized by the DFT.
# ---------------------------------------------------------------
I_c_mod = np.zeros(N)
for i in range(N):
    for j in range(N):
        I_c_mod[(i + j) % N] += w[j] * x[i]
ref_circ = np.real(np.fft.ifft(np.fft.fft(x) * np.fft.fft(w)))
print("\nDEMO 4: wrap-around green lines => circular convolution")
print("  match vs FFT-based circular conv ->", np.allclose(I_c_mod, ref_circ))

# ---------------------------------------------------------------
# DEMO 5 — robustness sanity check: 5% lognormal device variation
# on the convolution engine (analog reality check).
# ---------------------------------------------------------------
trials = 2000
errs = []
for _ in range(trials):
    gn = g * rng.lognormal(0, 0.05, (N, N))
    Ic = np.zeros(K)
    for i in range(N):
        for j in range(N):
            Ic[i + j] += gn[i, j] * x[i]
    ref = np.convolve(x, w)
    errs.append(np.linalg.norm(Ic - ref) / np.linalg.norm(ref))
print("\nDEMO 5: 5% device-to-device variation")
print(f"  median relative output error: {np.median(errs)*100:.2f}%")
