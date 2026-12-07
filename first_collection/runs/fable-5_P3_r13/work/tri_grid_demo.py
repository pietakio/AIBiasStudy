"""
Tri-grid (triangular 3-wire-family) resistive array — numerical check.

Geometry: wire families a_i (i=0..N-1), b_j (j=0..N-1), c_k (k=0..2N-2).
Lattice node (i,j) sits where a_i crosses b_j, and lies ON line c_{i+j}
(the anti-diagonal). Devices at node (i,j):
    G_ab[i,j] between a_i and b_j     (classic crossbar pair)
    G_ac[i,j] between a_i and c_{i+j}
    G_bc[i,j] between b_j and c_{i+j}

Read ports are held at virtual ground (TIA), drive ports are voltage sources.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 6
K = 2 * N - 1          # number of c-lines = anti-diagonals = conv output length!

x = rng.normal(size=N)  # voltages on a-lines
y = rng.normal(size=N)  # voltages on b-lines

# ---------------------------------------------------------------
# DEMO 1 — linear devices, read C port:  I_c = A x + B y  (fused MAC)
# ---------------------------------------------------------------
Gac = rng.uniform(0.1, 1.0, (N, N))
Gbc = rng.uniform(0.1, 1.0, (N, N))

# physical currents summed on each grounded c-line
Ic = np.zeros(K)
for i in range(N):
    for j in range(N):
        Ic[i + j] += Gac[i, j] * x[i] + Gbc[i, j] * y[j]

# equivalent "what matrices did the hardware apply" view
A = np.zeros((K, N)); B = np.zeros((K, N))
for i in range(N):
    for j in range(N):
        A[i + j, i] += Gac[i, j]
        B[i + j, j] += Gbc[i, j]

print("DEMO 1: fused two-matrix MAC on C port")
print("  I_c == A x + B y :", np.allclose(Ic, A @ x + B @ y))
print("  support of A (a->c map) — note the banded/Toeplitz-shaped mask:")
print((A != 0).astype(int))

# If Gac is constant along b-lines, Gac[i,j] = h[j], the a->c map IS convolution:
h = rng.normal(size=N)
Ic_h = np.zeros(K)
for i in range(N):
    for j in range(N):
        Ic_h[i + j] += h[j] * x[i]          # linear resistors, h programmed per b-line
print("  Toeplitz-programmed a->c map == np.convolve(x,h):",
      np.allclose(Ic_h, np.convolve(x, h)))

# ---------------------------------------------------------------
# DEMO 2 — affine bias for free: drive all c-lines at Vref, read B port
# ---------------------------------------------------------------
Gab = rng.uniform(0.1, 1.0, (N, N))
Vref = 1.0
Ib = np.zeros(N)
for i in range(N):
    for j in range(N):
        Ib[j] += Gab[i, j] * x[i] + Gbc[i, j] * Vref   # c-line k=i+j sits at Vref
W = Gab.T
bias = Gbc.sum(axis=0) * Vref
print("\nDEMO 2: affine map on B port (third rail = bias)")
print("  I_b == W x + b     :", np.allclose(Ib, W @ x + bias))

# ---------------------------------------------------------------
# DEMO 3 — gated (3-terminal) devices: one-shot convolution of TWO live signals
# conductance a_i -> c_{i+j} modulated by the b_j gate voltage:
#     G(i,j) = g0 * (1 + alpha * y[j])     (simple memtransistor model)
# ---------------------------------------------------------------
g0, alpha = 0.5, 0.2
Ic_gated = np.zeros(K)
for i in range(N):
    for j in range(N):
        Ic_gated[i + j] += g0 * (1 + alpha * y[j]) * x[i]

baseline = g0 * np.convolve(x, np.ones(N))      # the ungated part, subtract it
z_circuit = (Ic_gated - baseline) / (g0 * alpha)
z_true = np.convolve(x, y)
print("\nDEMO 3: gated tri-grid computes x*y (polynomial product) in one step")
print("  circuit == np.convolve(x, y):", np.allclose(z_circuit, z_true))
print("  max abs error:", np.max(np.abs(z_circuit - z_true)))

fig, ax = plt.subplots(figsize=(7, 4))
ax.stem(np.arange(K), z_true, linefmt="C0-", markerfmt="C0o", basefmt="k-",
        label="np.convolve(x, y)")
ax.plot(np.arange(K), z_circuit, "C3x", ms=10, mew=2,
        label="tri-grid readout on C port")
ax.set_xlabel("c-line index k  (anti-diagonal i+j=k)")
ax.set_ylabel("z[k]")
ax.set_title("Tri-grid with gated devices: one-shot convolution of two live vectors")
ax.legend()
fig.tight_layout()
fig.savefig("tri_grid_conv.png", dpi=130)
print("\nSaved plot: tri_grid_conv.png")
