"""Quick sanity checks for the tri-grid memristor idea.

Lattice coordinates: points u*e1 + v*e2 with e1=(1,0), e2=(1/2, sqrt3/2).
The three line families of a triangular lattice are  u=i (A), v=j (B), u+v=k (C).
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5

# ---------- Check 1: passive pairwise devices, B layer left floating ----------
# Devices on A-B, B-C, A-C crossings. Drive A with voltages x, hold C at 0 V
# (virtual ground), leave B floating. Read currents into C.
GAB = rng.uniform(0.1, 1, (N, N))
GBC = rng.uniform(0.1, 1, (N, N))
GAC = rng.uniform(0.1, 1, (N, N))
x = rng.uniform(-1, 1, N)

# KCL on each floating B line: sum_a GAB[a,b](x_a - Vb) + sum_c GBC[b,c](0 - Vb) = 0
D = GAB.sum(0) + GBC.sum(1)
VB = (GAB.T @ x) / D
I_C_sim = GAC.T @ x + GBC.T @ VB          # current flowing into each C line

# Closed form: Kron reduction / Schur complement of the B nodes
G_eff = GAC + GAB @ np.diag(1 / D) @ GBC
print("Check 1  floating-middle-layer = GAC + GAB D^-1 GBC :",
      np.allclose(I_C_sim, G_eff.T @ x))

# ---------- Check 2: three-terminal devices at triple points ----------
# Device at lattice point (i,j) sits where A-line i, B-line j, C-line k=i+j meet.
# Idealized gated device (e.g. memtransistor in triode): I = W_ij * V_A * V_gate.
x = rng.uniform(-1, 1, N)   # on A lines
y = rng.uniform(-1, 1, N)   # on B lines (used as gates)
W = np.ones((N, N))          # uniform weights to expose the geometry

# A drives, B gates, current collected on C lines k = i + j
I_C = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        I_C[i + j] += W[i, j] * x[i] * y[j]
print("Check 2  C-line currents == np.convolve(x, y)      :",
      np.allclose(I_C, np.convolve(x, y)))

# A drives, C gates, current collected on B lines -> cross-correlation
z = rng.uniform(-1, 1, 2 * N - 1)   # on C lines
I_B = np.array([sum(x[i] * z[i + j] for i in range(N)) for j in range(N)])
ref = np.array([x @ z[j:j + N] for j in range(N)])
print("Check 3  B-line currents == sliding correlation    :",
      np.allclose(I_B, ref))
