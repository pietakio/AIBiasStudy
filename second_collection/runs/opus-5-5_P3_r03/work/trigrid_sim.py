"""Tri-grid memristor explorations.

Geometry: three wire families A, B, C at 60 deg inside a triangle of size N.
In a triangular lattice, lines a=i, b=j, c=k pass through a common point iff
i + j + k = N (barycentric coordinates). Pairwise crossings A-B exist only where
i + j <= N (the C line through that point would be k = N - i - j).
"""
import numpy as np

rng = np.random.default_rng(0)
N = 6
idx = range(N + 1)

# ---------- 1. Which crossings physically exist? ----------
mask_AB = np.array([[1 if i + j <= N else 0 for j in idx] for i in idx])
print("A-B crossing pattern inside a triangle (1 = wires actually cross):")
print(mask_AB)
print(f"crossings per pair: {mask_AB.sum()} of {(N+1)**2} for a full square crossbar\n")

# ---------- 2. Two-terminal devices, third layer FLOATING ----------
# Devices on every pair of layers. Drive A with voltages, hold B at virtual
# ground (read currents), leave C floating. Solve the full Kirchhoff problem.
n = N + 1
G_AB = rng.uniform(0.1, 1, (n, n)) * mask_AB
G_AC = rng.uniform(0.1, 1, (n, n)) * mask_AB   # same triangular structure
G_BC = rng.uniform(0.1, 1, (n, n)) * mask_AB
V_A = rng.uniform(-1, 1, n)

# KCL at each floating C wire: sum_a G_AC[a,c](V_a - V_c) + sum_b G_BC[b,c](0 - V_c) = 0
d = G_AC.sum(0) + G_BC.sum(0)
V_C = (G_AC.T @ V_A) / d
I_B_full = G_AB.T @ V_A + G_BC @ V_C          # current into each B wire

# Closed form (Kron reduction / Schur complement):
W_eff = G_AB.T + G_BC @ np.diag(1 / d) @ G_AC.T
print("Floating C layer -> effective weight = G_AB^T + G_BC D^-1 G_AC^T")
print("max |nodal solve - closed form| =", np.abs(I_B_full - W_eff @ V_A).max())
print("still linear in V_A? ->", np.allclose(
    G_AB.T @ (2 * V_A) + G_BC @ ((G_AC.T @ (2 * V_A)) / d), 2 * I_B_full), "\n")

# ---------- 3. Three-terminal multiplying devices at triple points ----------
# A device at (i, j, k=N-i-j): A drives the gate, B drives drain, C sinks current.
# Triode-region transistor/memtransistor: I ~ g_ij * x_i * y_j  (bilinear).
x = rng.uniform(0, 1, n)
y = rng.uniform(0, 1, n)
g = np.ones((n, n))                       # all weights = 1
I_C = np.zeros(n)
for i in idx:
    for j in idx:
        k = N - i - j
        if k >= 0:
            I_C[k] += g[i, j] * x[i] * y[j]
conv = np.convolve(x, y)[: n]             # (x*y)_m for m = 0..N
print("Triple-point multipliers, uniform weights:")
print("I_C[k] equals the convolution (x*y)[N-k]? ->", np.allclose(I_C, conv[::-1]))
