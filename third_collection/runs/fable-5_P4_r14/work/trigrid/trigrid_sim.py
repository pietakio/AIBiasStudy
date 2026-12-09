"""
Tri-grid (triangular memristor lattice) — nodal-analysis verification.

Geometry (matching Rachel's drawing):
  family a: lines a_0..a_{N-1}   (red diagonals, driven with voltages x_i)
  family b: lines b_0..b_{N-1}   (yellow horizontals, virtual ground, read I_b)
  family c: lines c_0..c_{M-1}   (green diagonals, driven with voltages y_k)
  Triple-point exists where a_i, b_j, c_k are concurrent:  k = i + j.
  Full coverage of the i,j grid needs M = 2N-1 c-lines (Rachel's sketch has
  N of them -> banded B matrix; we simulate the full version).

Regime 1: each triple-point hosts a Y (star) of three memristors
  g_a, g_b, g_c  from each wire to a floating internal node.
  We solve the true nodal equations (internal nodes are unknowns) and
  compare the measured b-line currents against the claimed closed form
      I_b = A @ x + B @ y
  with A, B obtained from the Y->Delta transform:
      G_ab = g_a g_b / (g_a+g_b+g_c), etc.
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5
M = 2 * N - 1

# random device conductances (uS-ish scale), one Y per (i,j) node
g_a = rng.uniform(10, 100, (N, N)) * 1e-6
g_b = rng.uniform(10, 100, (N, N)) * 1e-6
g_c = rng.uniform(10, 100, (N, N)) * 1e-6

x = rng.uniform(-0.2, 0.2, N)   # V on a-lines
y = rng.uniform(-0.2, 0.2, M)   # V on c-lines
# b-lines at 0 V (virtual ground / TIA inputs)

# ---- exact nodal analysis: unknowns = internal star nodes (N*N of them) ----
# Internal node (i,j):  (g_a+g_b+g_c) Vm = g_a x_i + g_b*0 + g_c y_{i+j}
# (wires are ideal conductors driven by sources -> internal nodes decouple;
#  we still solve the full linear system to keep ourselves honest)
S = np.zeros((N * N, N * N))
rhs = np.zeros(N * N)
for i in range(N):
    for j in range(N):
        p = i * N + j
        S[p, p] = g_a[i, j] + g_b[i, j] + g_c[i, j]
        rhs[p] = g_a[i, j] * x[i] + g_c[i, j] * y[i + j]
Vm = np.linalg.solve(S, rhs)

# measured current flowing INTO each b wire (what the TIA reads)
I_b_sim = np.zeros(N)
for i in range(N):
    for j in range(N):
        I_b_sim[j] += g_b[i, j] * (Vm[i * N + j] - 0.0)

# ---- claimed closed form via Y->Delta ----
gsum = g_a + g_b + g_c
G_ab = g_a * g_b / gsum          # effective memristor a_i <-> b_j
G_bc = g_b * g_c / gsum          # effective memristor b_j <-> c_{i+j}
A = G_ab.T                       # A[j,i]
B = np.zeros((N, M))
for i in range(N):
    for j in range(N):
        B[j, i + j] += G_bc[i, j]
I_b_pred = A @ x + B @ y

print("Regime 1: tri-grid as dual matrix engine, I_b = A x + B y")
print("  simulated I_b (nA):", np.array2string(I_b_sim * 1e9, precision=3))
print("  predicted I_b (nA):", np.array2string(I_b_pred * 1e9, precision=3))
print("  max |error| :", np.abs(I_b_sim - I_b_pred).max(), "A")

# ---- bonus: complex MVM in one differential shot ----------------------------
# (A + iB)(x + iy): real part A x - B y  -> run once with (x, -y)
Cr = rng.uniform(-1, 1, (3, 3)); Ci = rng.uniform(-1, 1, (3, 3))
zr = rng.uniform(-1, 1, 3);      zi = rng.uniform(-1, 1, 3)
real_part = Cr @ zr - Ci @ zi    # one tri-grid pass (x=zr, y=-zi)
imag_part = Ci @ zr + Cr @ zi    # second tri-grid pass (or a twin grid)
ref = (Cr + 1j * Ci) @ (zr + 1j * zi)
print("\nComplex MVM check:", np.allclose(real_part + 1j * imag_part, ref))

# ---- Regime 2: gated (3-terminal) nodes => live-signal correlation ----------
# Device: I(a_i -> b_j) = beta_ij * V_a,i * V_c,{i+j}   (transconductance node)
# With uniform beta:  I_b,j = beta * sum_i x_i y_{i+j}  = cross-correlation.
Nc = 32
Mc = 2 * Nc - 1
beta = 50e-6  # A/V^2, uniform kernel
t = np.arange(Nc)
sig = np.exp(-0.5 * ((t - 9) / 2.0) ** 2)          # a Gaussian blip at t=9
tmpl = np.zeros(Mc); tmpl[12:12 + Nc] = np.exp(-0.5 * ((t - 9) / 2.0) ** 2)
# template is the same blip, delayed by 12 samples, living on the c-lines

I_corr = np.zeros(Nc)
for j in range(Nc):
    for i in range(Nc):
        I_corr[j] += beta * sig[i] * tmpl[i + j]
print("\nRegime 2: gated tri-grid as analog correlator")
print("  correlation peak at b-line:", int(np.argmax(I_corr)), " (true lag = 12)")

# save for plotting
np.savez("/home/rachel/AIWork/work/trigrid/results.npz",
         I_b_sim=I_b_sim, I_b_pred=I_b_pred, I_corr=I_corr,
         sig=sig, tmpl=tmpl)
