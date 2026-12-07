"""
Tri-grid analog computing: three wire families (a, b, c) in a triangular lattice.

Geometry (matching Rachel's sketch):
  - a-lines: i = 0..N-1   (one diagonal family, driven with input voltages x_i)
  - b-lines: j = 0..N-1   (horizontal family, held at virtual ground, currents read)
  - c-lines: s = 0..2N-2  (other diagonal family)
  - Junction (i, j) exists for all i, j; the c-line through it is s = i + j.
    => N^2 junctions, each touching exactly THREE wires.

Device model at each junction: a "delta" of three two-terminal conductances
  Gab[i,j] between a_i and b_j
  Gac[i,j] between a_i and c_{i+j}
  Gbc[i,j] between b_j and c_{i+j}
(Ideal wires; wire resistance ignored for clarity.)

Experiments:
  1. All three families clamped -> clean superposition: I_b = Gab @ x + T(y) contribution
  2. c-lines FLOATING -> sneak paths through third family corrupt the matvec
  3. Gated (memtransistor) junctions: c-line voltage multiplies a->b conductance
     -> one-shot convolution/correlation of two LIVE vectors (no reprogramming)
"""
import numpy as np

rng = np.random.default_rng(7)
N = 8
Nc = 2 * N - 1

# ---------------------------------------------------------------- experiment 1
print("=" * 72)
print("EXP 1: linear tri-grid, all wire families clamped (b at virtual ground)")
print("=" * 72)
Gab = rng.uniform(0.1, 1.0, (N, N))     # programmed weights (mS, say)
Gac = rng.uniform(0.1, 1.0, (N, N))
Gbc = rng.uniform(0.1, 1.0, (N, N))
x = rng.uniform(-1, 1, N)               # a-line drive
y = rng.uniform(-1, 1, Nc)              # c-line drive

# Analog output: current into each grounded b-line
I_b = np.zeros(N)
for i in range(N):
    for j in range(N):
        s = i + j
        I_b[j] += Gab[i, j] * (x[i] - 0.0) + Gbc[i, j] * (y[s] - 0.0)

# Prediction: I_b = Gab^T x + M y, where M[j,s] = sum_i Gbc[i,j] [s==i+j]
M = np.zeros((N, Nc))
for i in range(N):
    for j in range(N):
        M[j, i + j] += Gbc[i, j]
pred = Gab.T @ x + M @ y
print(f"max |I_b - (Gab^T x + M y)| = {np.abs(I_b - pred).max():.2e}")
print("-> tri-grid computes a SUM of two matvecs in one shot;")
print("   the c-contribution matrix M is 'anti-diagonal addressed':")
print("   entry (j,s) can only be nonzero if s-j in 0..N-1  (Toeplitz support)")

# ---------------------------------------------------------------- experiment 2
print()
print("=" * 72)
print("EXP 2: c-lines left FLOATING -> sneak paths through the third family")
print("=" * 72)
# Intended operation: I_b = Gab^T x. But current also leaks a->c, and the
# floating c-lines redistribute it into b via Gbc. Full nodal analysis:
# unknowns = c-line potentials Vc. KCL on each c-line s:
#   sum over junctions (i,j) with i+j=s of [Gac(x_i - Vc_s) + Gbc(0 - Vc_s)] = 0
A_sys = np.zeros((Nc, Nc))
rhs = np.zeros(Nc)
for i in range(N):
    for j in range(N):
        s = i + j
        A_sys[s, s] += Gac[i, j] + Gbc[i, j]
        rhs[s] += Gac[i, j] * x[i]
Vc = np.linalg.solve(A_sys, rhs)

I_b_sneak = np.zeros(N)
for i in range(N):
    for j in range(N):
        s = i + j
        I_b_sneak[j] += Gab[i, j] * x[i] + Gbc[i, j] * (Vc[s] - 0.0)
ideal = Gab.T @ x
err = np.linalg.norm(I_b_sneak - ideal) / np.linalg.norm(ideal)
print(f"relative error of matvec with floating c-lines: {err:.1%}")
print("-> every junction is part of a triangle loop; the third family is a")
print("   sneak-path superhighway. All three families must be clamped (or")
print("   junctions need selectors). This is WORSE than a square crossbar.")

# ---------------------------------------------------------------- experiment 3
print()
print("=" * 72)
print("EXP 3: gated junctions (memtransistor): c-line GATES the a->b conductance")
print("=" * 72)
# Device: I(a->b) at junction (i,j) = G[i,j] * g(Vc_{i+j}) * Va_i
# Take G[i,j] = 1 (unprogrammed!) and gate transconductance linear in Vc.
kernel = rng.uniform(-1, 1, Nc)   # LIVE signal on c-lines, changes every cycle
signal = rng.uniform(-1, 1, N)    # LIVE signal on a-lines

I_b_gated = np.zeros(N)
for i in range(N):
    for j in range(N):
        I_b_gated[j] += 1.0 * kernel[i + j] * signal[i]

# claim: I_b[j] = sum_i x_i k_{i+j}  == correlation of signal with kernel
ref = np.correlate(kernel, signal, mode="valid")  # length Nc-N+1 = N
print(f"max |I_b - correlate(kernel, signal)| = {np.abs(I_b_gated - ref).max():.2e}")
print("-> with G=1 everywhere, the tri-grid computes the full correlation /")
print("   convolution of two LIVE vectors in ONE analog step. Neither operand")
print("   is stored in device conductance; both ride on wires at signal speed.")

# and with programmed G too: I_b[j] = sum_i G[i,j] k_{i+j} x_i
G = rng.uniform(0.1, 1.0, (N, N))
I_b_full = np.array([sum(G[i, j] * kernel[i + j] * signal[i] for i in range(N))
                     for j in range(N)])
# = (G ⊙ Hankel(kernel))^T x  : a stored matrix Hadamard-masked by a live
# Toeplitz/Hankel mask -- a trilinear primitive no crossbar has.
H = np.array([[kernel[i + j] for j in range(N)] for i in range(N)])
pred_full = (G * H).T @ signal
print(f"max |I_b - (G ⊙ Hankel(kernel))^T x| = {np.abs(I_b_full - pred_full).max():.2e}")
print("-> general op: y = (G ⊙ H(m))^T x, a 3-way tensor contraction with the")
print("   constraint slice i+j=s. Crossbar does bilinear (matvec); tri-grid")
print("   does this TRILINEAR form natively.")

# ---------------------------------------------------------------- device count
print()
print("=" * 72)
print("RESOURCE COMPARISON: length-N convolution, kernel changing every cycle")
print("=" * 72)
print(f"  square crossbar : program N x (2N-1) = {N*(2*N-1)} devices with Toeplitz")
print(f"                    copies of kernel; REWRITE all on kernel change")
print(f"                    (memristor write: ~us-ms, finite endurance)")
print(f"  tri-grid (gated): {N*N} junctions, ZERO writes; kernel is a voltage")
print(f"                    vector on {Nc} c-lines, swappable at signal speed")
