"""
Tri-grid (triangular memristor lattice) demo
--------------------------------------------
Geometry: a-lines (i = 0..N-1), c-lines (j = 0..N-1), and a third family of
b-lines threading the anti-diagonals: b_m touches every node with i + j = m,
so m = 0..2N-2.

Experiment 1 (linear mode): devices a_i--b_m and c_j--b_m at every node.
  Drive a-lines with x, c-lines with z, read b-lines through small sense
  resistors (approximate virtual ground). Full Kirchhoff solve (MNA).
  Prediction: I_b[m] = sum_{i+j=m} ( G_ab[i,j]*x[i] + G_cb[i,j]*z[j] )
  i.e. ONE grid computes  y = A x + B z  in a single shot, where A and B are
  independent banded ("position-varying FIR") matrices.

Experiment 2 (gated mode): each node is a channel a_i -> c_j whose
  conductance is modulated by the local b-line voltage (transistor-like /
  3rd-terminal memristor):  g = g0 * (1 + alpha * w[i+j]).
  Drive a with x, gates with w, read c at virtual ground:
  I_c[j] = g0*sum(x) + alpha*g0 * sum_i w[i+j] x[i]
  -> after removing the common-mode term, the output IS the live
  cross-correlation of the two input vectors. No stored weights needed!
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 8                 # a-lines and c-lines
M = 2 * N - 1         # b-lines (anti-diagonals), full coverage

# ---------------- Experiment 1: linear mode ----------------
uS = 1e-6
G_ab = rng.uniform(1, 100, (N, N)) * uS   # device a_i -- b_{i+j} at node (i,j)
G_cb = rng.uniform(1, 100, (N, N)) * uS   # device c_j -- b_{i+j} at node (i,j)
x = rng.uniform(-0.2, 0.2, N)             # drive voltages on a-lines
z = rng.uniform(-0.2, 0.2, N)             # drive voltages on c-lines

# Ideal prediction (perfect virtual ground on b-lines)
I_ideal = np.zeros(M)
for i in range(N):
    for j in range(N):
        m = i + j
        I_ideal[m] += G_ab[i, j] * x[i] + G_cb[i, j] * z[j]

# Full nodal analysis: b-lines tied to ground via sense conductance
G_sense = 1e-2  # 100 ohm sense resistor (TIA-ish)
Gdiag = np.full(M, G_sense)
rhs = np.zeros(M)
for i in range(N):
    for j in range(N):
        m = i + j
        Gdiag[m] += G_ab[i, j] + G_cb[i, j]
        rhs[m]   += G_ab[i, j] * x[i] + G_cb[i, j] * z[j]
Vb = rhs / Gdiag                 # b-lines are independent nodes -> diagonal solve
I_sim = Vb * G_sense             # current into the sense resistors

err1 = np.max(np.abs(I_sim - I_ideal)) / np.max(np.abs(I_ideal))
print("Experiment 1: tri-grid computes y = A x + B z on the b-lines")
print(f"  max relative error vs ideal (finite virtual ground): {err1:.2e}")

# Show it really is TWO independent banded matvecs sharing outputs:
A = np.zeros((M, N)); B = np.zeros((M, N))
for i in range(N):
    for j in range(N):
        A[i + j, i] += G_ab[i, j]
        B[i + j, j] += G_cb[i, j]
assert np.allclose(A @ x + B @ z, I_ideal)
print("  verified algebra: I_b = A@x + B@z with banded A, B  [OK]")

# ---------------- Experiment 2: gated (bilinear) mode ----------------
g0, alpha = 50 * uS, 0.5
w = rng.uniform(-1, 1, M)        # gate vector on the b-lines (live input!)
x2 = rng.uniform(-0.2, 0.2, N)   # drive on a-lines

I_c = np.zeros(N)
for j in range(N):
    for i in range(N):
        g = g0 * (1 + alpha * w[i + j])
        I_c[j] += g * x2[i]      # c_j at virtual ground

common_mode = g0 * np.sum(x2)            # same for every output column
corr_analog = (I_c - common_mode) / (alpha * g0)
corr_numpy = np.correlate(w, x2, mode="valid")   # sum_i w[i+j] x2[i]

err2 = np.max(np.abs(corr_analog - corr_numpy)) / np.max(np.abs(corr_numpy))
print("\nExperiment 2: gated tri-grid computes live cross-correlation of inputs")
print(f"  max relative error vs numpy.correlate: {err2:.2e}")

# ---------------- plot ----------------
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
ax = axes[0]
mm = np.arange(M)
ax.bar(mm - 0.18, I_ideal * 1e6, width=0.36, label="ideal  A·x + B·z", color="#e4572e")
ax.bar(mm + 0.18, I_sim * 1e6, width=0.36, label="Kirchhoff sim (100 Ω sense)", color="#2e86ab")
ax.set_xlabel("b-line index m (anti-diagonal)")
ax.set_ylabel("current (µA)")
ax.set_title("Linear mode: one grid, two matvecs,\nshared outputs  y = A·x + B·z")
ax.legend(fontsize=8)

ax = axes[1]
jj = np.arange(N)
ax.plot(jj, corr_numpy, "o-", label="numpy.correlate(w, x)", color="#e4572e")
ax.plot(jj, corr_analog, "s--", label="analog tri-grid (gated)", color="#2e86ab")
ax.set_xlabel("output line j")
ax.set_ylabel("correlation value")
ax.set_title("Gated mode: live cross-correlation\nof two input vectors (no stored weights)")
ax.legend(fontsize=8)

fig.suptitle("Triangular memristor grid — two operating modes", y=1.02)
fig.tight_layout()
fig.savefig("trigrid_demo.png", dpi=140, bbox_inches="tight")
print("\nsaved trigrid_demo.png")
