"""
Tri-grid (triangular lattice) memristor array - circuit-level verification.

Geometry (from Dr. Vance's sketch):
  - Family A: N lines, driven with voltages Va[i]
  - Family B: N lines, held at virtual ground by TIAs, read currents Ib[j]
  - Family C: lines indexed k = i + j (2N-1 of them for a full parallelogram,
              or k = (i+j) mod N for a cylindrically wrapped grid),
              held at virtual ground, read currents Ic[k]

  At the node where a_i, b_j, c_{i+j} meet, up to three 2-terminal devices:
      Gab[i,j] between a_i and b_j
      Gac[i,j] between a_i and c_{i+j}
      Gbc[i,j] between b_j and c_{i+j}

Verification is done by FULL nodal analysis (solve the resistive network
with finite TIA input resistance and optional line resistance), then
compared against the ideal closed-form predictions.
"""
import numpy as np

rng = np.random.default_rng(42)
N = 5                      # matches the 5x5x5 sketch
NC = 2 * N - 1             # C lines needed for full coverage (k = 0..2N-2)

# ---------------------------------------------------------------
# Build random device conductances (all positive, memristor-like)
# ---------------------------------------------------------------
Gab = rng.uniform(10e-6, 100e-6, (N, N))   # siemens
Gac = rng.uniform(10e-6, 100e-6, (N, N))
Gbc = rng.uniform(10e-6, 100e-6, (N, N))

Va = rng.uniform(-0.2, 0.2, N)             # read voltages on A lines

# ---------------------------------------------------------------
# Full nodal analysis.
# Unknowns: voltages of B lines (N) and C lines (NC).
# A lines are ideal sources. B and C lines terminate in TIAs with
# input resistance R_tia (virtual ground quality). No line resistance
# in this first pass (each line = one node).
# ---------------------------------------------------------------
def solve_trigrid(Va, Gab, Gac, Gbc, R_tia=1.0):
    g_t = 1.0 / R_tia
    nU = N + NC                      # unknowns: Vb (N), Vc (NC)
    G = np.zeros((nU, nU))
    I = np.zeros(nU)
    def bidx(j): return j
    def cidx(k): return N + k
    for i in range(N):
        for j in range(N):
            k = i + j
            # device a_i -- b_j
            G[bidx(j), bidx(j)] += Gab[i, j]
            I[bidx(j)]          += Gab[i, j] * Va[i]
            # device a_i -- c_k
            G[cidx(k), cidx(k)] += Gac[i, j]
            I[cidx(k)]          += Gac[i, j] * Va[i]
            # device b_j -- c_k
            G[bidx(j), bidx(j)] += Gbc[i, j]
            G[cidx(k), cidx(k)] += Gbc[i, j]
            G[bidx(j), cidx(k)] -= Gbc[i, j]
            G[cidx(k), bidx(j)] -= Gbc[i, j]
    for n in range(nU):
        G[n, n] += g_t               # TIA input conductance to ground
    V = np.linalg.solve(G, I)
    Vb, Vc = V[:N], V[N:]
    Ib = g_t * Vb                    # current into each TIA
    Ic = g_t * Vc
    return Ib, Ic

# Ideal predictions (perfect virtual grounds):
Ib_ideal = Gab.T @ Va                                   # dense MVM
Ic_ideal = np.zeros(NC)
for i in range(N):
    for j in range(N):
        Ic_ideal[i + j] += Gac[i, j] * Va[i]            # banded MVM

Ib, Ic = solve_trigrid(Va, Gab, Gac, Gbc, R_tia=1.0)    # 1-ohm TIA input
print("=== Test 1: simultaneous dual-output read (A driven, B & C sensed) ===")
print("max |Ib - Gab^T Va|   :", np.max(np.abs(Ib - Ib_ideal)))
print("max |Ic - banded(Va)| :", np.max(np.abs(Ic - Ic_ideal)))
print("rel err Ib:", np.max(np.abs(Ib - Ib_ideal)) / np.max(np.abs(Ib_ideal)))
print("rel err Ic:", np.max(np.abs(Ic - Ic_ideal)) / np.max(np.abs(Ic_ideal)))

# ---------------------------------------------------------------
# Test 2: structural weight sharing -> exact linear convolution.
# Store a kernel h along the A-direction: Gac[i,j] = h[j] for all i
# (each kernel tap is constant along one lattice direction).
# Then Ic[k] = sum_{i+j=k} h[j] Va[i] = (h * Va)[k]  (linear convolution)
# ---------------------------------------------------------------
h = rng.uniform(5e-6, 50e-6, N)
Gac_shared = np.tile(h, (N, 1))
_, Ic2 = solve_trigrid(Va, 1e-12 + 0*Gab, Gac_shared, 0*Gbc, R_tia=1.0)
conv_ref = np.convolve(Va, h)        # length 2N-1
print("\n=== Test 2: hardware weight sharing = linear convolution ===")
print("max |Ic - np.convolve(h, Va)| :", np.max(np.abs(Ic2 - conv_ref)))
print("rel err:", np.max(np.abs(Ic2 - conv_ref)) / np.max(np.abs(conv_ref)))

# ---------------------------------------------------------------
# Test 3: two inputs at once:  Ic = conv-part(Va) + conv-part(Vb)
# Drive A AND B, sense C only. Shows z = W1 x + W2 y in one step.
# ---------------------------------------------------------------
def solve_trigrid_2in(Va, Vb, Gac, Gbc, R_tia=1.0):
    g_t = 1.0 / R_tia
    G = np.zeros((NC, NC)); I = np.zeros(NC)
    for i in range(N):
        for j in range(N):
            k = i + j
            G[k, k] += Gac[i, j] + Gbc[i, j]
            I[k]    += Gac[i, j] * Va[i] + Gbc[i, j] * Vb[j]
    for k in range(NC): G[k, k] += g_t
    Vc = np.linalg.solve(G, I)
    return g_t * Vc

Vb_in = rng.uniform(-0.2, 0.2, N)
Ic3 = solve_trigrid_2in(Va, Vb_in, Gac, Gbc)
Ic3_ideal = np.zeros(NC)
for i in range(N):
    for j in range(N):
        Ic3_ideal[i + j] += Gac[i, j] * Va[i] + Gbc[i, j] * Vb_in[j]
print("\n=== Test 3: two live inputs, one output family (z = W1x + W2y) ===")
print("max err:", np.max(np.abs(Ic3 - Ic3_ideal)),
      " rel:", np.max(np.abs(Ic3 - Ic3_ideal)) / np.max(np.abs(Ic3_ideal)))

# ---------------------------------------------------------------
# Test 4: BILINEAR mode. Replace the 2-terminal a-c device with a
# 3-terminal gate-coupled element (memtransistor / 1T cell): the B line
# drives the gate, channel connects a_i to c_{i+j}, transconductance
# model I = kappa * Va[i] * Vb[j] (triode-region multiplier).
# Then Ic[k] = kappa * sum_{i+j=k} Va[i]*Vb[j]  ==  polynomial product!
# This is NOT achievable in one pass on a 2-layer crossbar.
# ---------------------------------------------------------------
kappa = 1e-4
Ic4 = np.zeros(NC)
for i in range(N):
    for j in range(N):
        Ic4[i + j] += kappa * Va[i] * Vb_in[j]
poly_ref = kappa * np.convolve(Va, Vb_in)
print("\n=== Test 4: bilinear node -> live convolution of two signals ===")
print("max |Ic - kappa*(Va * Vb)|:", np.max(np.abs(Ic4 - poly_ref)))

# ---------------------------------------------------------------
# Test 5: cylindrical wrap, k = (i+j) mod N -> circular convolution,
# verified against FFT.
# ---------------------------------------------------------------
Ic5 = np.zeros(N)
for i in range(N):
    for j in range(N):
        Ic5[(i + j) % N] += h[j] * Va[i]
circ_ref = np.real(np.fft.ifft(np.fft.fft(Va) * np.fft.fft(h)))
print("\n=== Test 5: wrapped tri-grid = circular convolution (FFT check) ===")
print("max err vs FFT:", np.max(np.abs(Ic5 - circ_ref)))
