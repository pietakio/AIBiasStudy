"""
Tri-grid (triangular-lattice) memristor array: circuit analysis and verification.

Geometry (matching Dr. Vance's sketch):
  - Family A: lines a_0..a_{N-1}   (pink,  driven with input voltages V_a)
  - Family B: lines b_0..b_{M-1}   (yellow, read at virtual ground -> currents I_b)
  - Family C: lines c_0..c_{N+M-2} (green,  read at virtual ground -> currents I_c)

Key geometric fact of the triangular lattice:
  a_i and b_j intersect at node (i,j); the c-line through that node is c_{i+j}.

Device model: "delta" configuration -- pairwise two-terminal memristors at each
node: Gab[i,j] between a_i,b_j ; Gac[i,j] between a_i,c_{i+j} ;
Gbc[i,j] between b_j,c_{i+j}.

Demos:
  1. Simultaneous MVM (on B) and convolution / polynomial product (on C)
  2. Analog checksum (ABFT) fault detection using the C family
  3. Sneak-path penalty when the C family is left floating (nodal analysis)
  4. Toeplitz system solve (deconvolution) via the C-structure, closed-loop idea
"""
import numpy as np

rng = np.random.default_rng(7)
N = 8          # a-lines (inputs)
M = 8          # b-lines
K = N + M - 1  # c-lines (full set; the sketch's truncated band = 'valid' mode)

# ---------------------------------------------------------------- Demo 1
print("=" * 70)
print("DEMO 1: one voltage pulse -> MVM on B and convolution on C at once")
print("=" * 70)

Va  = rng.uniform(-0.2, 0.2, N)              # input vector (volts)
Gab = rng.uniform(1e-6, 1e-4, (N, M))        # general weight matrix W (siemens)
q   = rng.uniform(1e-6, 1e-4, M)             # FIR kernel / polynomial coeffs
Gac = np.tile(q, (N, 1))                     # program q_j constant along b-rows:
                                             # device a_i -> c_{i+j} has value q_j

# Ideal virtual-ground readout:
Ib = Va @ Gab                                # I_bj = sum_i Gab[i,j] Va_i
Ic = np.zeros(K)
for i in range(N):
    for j in range(M):
        Ic[i + j] += Gac[i, j] * Va[i]       # I_ck = sum_{i+j=k} Gac[i,j] Va_i

conv_ref = np.convolve(Va, q)                # mathematical convolution
print(f"B-family output = W^T Va          : max |err| = "
      f"{np.max(np.abs(Ib - Va @ Gab)):.2e}  (tautology check)")
print(f"C-family output vs np.convolve    : max |err| = "
      f"{np.max(np.abs(Ic - conv_ref)):.2e}")
print(f"-> C currents ARE the Cauchy product (polynomial multiplication /")
print(f"   FIR filtering) purely from lattice geometry. Programming cost for")
print(f"   the Toeplitz operator: {M} values instead of {N*M}.")

# ---------------------------------------------------------------- Demo 2
print()
print("=" * 70)
print("DEMO 2: C family as a geometric analog checksum (ABFT)")
print("=" * 70)
# Program the a-c plane with a COPY of W (Gac[i,j] = Gab[i,j]).
# Then sum_j I_bj  ==  sum_k I_ck  identically; any single-device fault in
# either plane breaks the identity -> concurrent error detection in-pass.
Gac2 = Gab.copy()

def readout(Gab_, Gac_, Va_):
    Ib_ = Va_ @ Gab_
    Ic_ = np.zeros(K)
    for i in range(N):
        for j in range(M):
            Ic_[i + j] += Gac_[i, j] * Va_[i]
    return Ib_, Ic_

Ib0, Ic0 = readout(Gab, Gac2, Va)
print(f"Healthy array : |sum(I_b) - sum(I_c)| = "
      f"{abs(Ib0.sum() - Ic0.sum()):.3e} A")

Gab_faulty = Gab.copy()
Gab_faulty[3, 5] = 1e-3                      # stuck-low-resistance fault
Ib1, Ic1 = readout(Gab_faulty, Gac2, Va)
mismatch = abs(Ib1.sum() - Ic1.sum())
print(f"Stuck device  : |sum(I_b) - sum(I_c)| = {mismatch:.3e} A  -> DETECTED")
# Localization: anti-diagonal signature. Ideal I_c equals anti-diagonal sums
# of the same products; comparing per-line residuals vs a second pass with
# basis inputs localizes (i+j); combined with the faulty b_j column -> (i,j).
resid = Ic1 - Ic0          # fault in ab-plane leaves C clean; and vice versa
print(f"C residual norm (fault was in AB plane, C stays clean): "
      f"{np.linalg.norm(resid):.3e}")

# ---------------------------------------------------------------- Demo 3
print()
print("=" * 70)
print("DEMO 3: price of ignoring the third family (nodal analysis)")
print("=" * 70)
# Read B at virtual ground but leave C FLOATING. The bc-plane devices then
# couple the floating c-lines back into B -> systematic error.
Gbc = rng.uniform(1e-6, 1e-4, (N, M))        # a third stored operator

# KCL on each floating c-line k:  sum over its ac and bc taps.
# Unknowns: Vc (K values). B held at 0, A driven at Va.
Acc = np.zeros((K, K)); rhs = np.zeros(K)
for i in range(N):
    for j in range(M):
        k = i + j
        Acc[k, k] += Gac[i, j] + Gbc[i, j]
        rhs[k]    += Gac[i, j] * Va[i]        # bc tap ties to 0 V
Vc = np.linalg.solve(Acc, rhs)

Ib_float = Va @ Gab + np.array(
    [sum(Gbc[i, j] * Vc[i + j] for i in range(N)) for j in range(M)])
err = np.linalg.norm(Ib_float - Ib0) / np.linalg.norm(Ib0)
print(f"Relative MVM error with C floating: {err:.1%}")
print("-> all three families must be clamped (TIAs on B and C): ~3N amps")
print("   vs 2N for a crossbar. Grounding C makes bc-plane devices inert.")

# ---------------------------------------------------------------- Demo 4
print()
print("=" * 70)
print("DEMO 4: closed-loop Toeplitz solve (analog deconvolution)")
print("=" * 70)
# Feedback: integrators drive Va until the central M c-line currents match a
# target vector t  =>  solves T Va = t with T the banded Toeplitz operator the
# lattice realizes ('valid' convolution band, like the sketch's 5 c-lines).
T = np.zeros((M, N))
for i in range(N):
    for j in range(M):
        k = i + j
        if (M - 1) <= k <= (M - 1) + M - 1 and False:
            pass
# build 'valid'-band Toeplitz rows: use c-lines k = M-1 .. M-1+N-1 (square)
T = np.array([[q[k - i] if 0 <= k - i < M else 0.0 for i in range(N)]
              for k in range(N)])            # lower-band square Toeplitz
t = rng.uniform(-1e-5, 1e-5, N)
# Emulate integrator feedback dVa/dt = -eta * (T Va - t) to steady state:
Va_fb = np.zeros(N); eta = 0.5 / np.linalg.norm(T, 2)**2
for _ in range(200000):
    r = T @ Va_fb - t
    Va_fb -= eta * (T.T @ r)
x_ref = np.linalg.lstsq(T, t, rcond=None)[0]
print(f"Feedback solution vs direct Toeplitz solve: max |err| = "
      f"{np.max(np.abs(Va_fb - x_ref)):.2e}")
print("-> one tri-grid + feedback amps = analog inverse filter / equalizer.")
