"""Verification of tri-grid (triangular lattice) analog computing claims.

Topology T1 (concurrent): nodes at (i,j), i,j in 0..N-1.
  a-line i  : all nodes (i, *)
  b-line j  : all nodes (*, j)
  c-line k  : all nodes with i + j = k   (k = 0 .. 2N-2, so 2N-1 c-lines)
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5
K = 2 * N - 1  # number of c-lines

# ---------------------------------------------------------------- Claim A
# Each node = 3-resistor star (legs ga->a_i, gb->b_j, gc->c_{i+j}).
# Drive V_a = x, V_b = y, hold c-lines at virtual ground (0 V).
# Full nodal analysis of star centers vs. star-delta prediction
#   I_c = A x + B y,  A[k,i] = g_ac at node (i,k-i),  B[k,j] = g_bc at (k-j,j)
ga = rng.uniform(0.1, 1.0, (N, N))   # siemens (arbitrary units)
gb = rng.uniform(0.1, 1.0, (N, N))
gc = rng.uniform(0.1, 1.0, (N, N))
x = rng.uniform(-1, 1, N)            # negative values fine: linearity
y = rng.uniform(-1, 1, N)

# exact nodal analysis: each star center is an internal node
Ic_exact = np.zeros(K)
for i in range(N):
    for j in range(N):
        s = ga[i, j] + gb[i, j] + gc[i, j]
        v_center = (ga[i, j] * x[i] + gb[i, j] * y[j]) / s  # c-line at 0 V
        Ic_exact[i + j] += gc[i, j] * v_center              # current into c-line

# star->delta equivalent pairwise conductances
A = np.zeros((K, N)); B = np.zeros((K, N))
for i in range(N):
    for j in range(N):
        s = ga[i, j] + gb[i, j] + gc[i, j]
        A[i + j, i] += ga[i, j] * gc[i, j] / s
        B[i + j, j] += gb[i, j] * gc[i, j] / s
Ic_pred = A @ x + B @ y
print("Claim A  (I_c = A x + B y via star-delta):",
      "max |err| =", np.max(np.abs(Ic_exact - Ic_pred)))

# ---------------------------------------------------------------- Claim B
# Weight-tying along b-lines: effective a->c conductance at node (i,j) = h[j]
# => I_c = h * x  (discrete convolution), length 2N-1
h = rng.uniform(0.1, 1.0, N)
Ic = np.zeros(K)
for i in range(N):
    for j in range(N):
        Ic[i + j] += h[j] * x[i]
print("Claim B  (weight-tied readout = convolution):",
      "max |err| =", np.max(np.abs(Ic - np.convolve(x, h))))

# ---------------------------------------------------------------- Claim C
# Bilinear 3-terminal junction, ideal:  I_node = w_ij * x_i * y_j  -> c-line
w = np.ones((N, N))
xp = rng.uniform(0.0, 0.1, N)        # small drive amplitudes (volts)
yp = rng.uniform(0.0, 1.0, N)
Ic = np.zeros(K)
for i in range(N):
    for j in range(N):
        Ic[i + j] += w[i, j] * xp[i] * yp[j]
print("Claim C1 (ideal bilinear junction = x conv y):",
      "max |err| =", np.max(np.abs(Ic - np.convolve(xp, yp))))

# Realistic device: FET in triode, I_D = beta*((Vgs-Vt)*Vds - Vds^2/2)
# gate   <- b-line: Vg = yp[j] + Vt   (level-shifted)
# drain  <- a-line: Vds = xp[i]       (kept small; c at virtual ground)
beta, Vt = 1.0, 0.6
Ic_fet = np.zeros(K)
for i in range(N):
    for j in range(N):
        Vgs, Vds = yp[j] + Vt, xp[i]
        Ic_fet[i + j] += beta * ((Vgs - Vt) * Vds - 0.5 * Vds**2)
ref = np.convolve(xp, yp)
rel = np.max(np.abs(Ic_fet - ref)) / np.max(np.abs(ref))
print(f"Claim C2 (triode-FET junctions, Vds<=0.1 V): max rel err = {rel:.2%}")
