"""Tri-grid memristor network: quick checks of two claims.
Geometry: rhombus patch of a triangular lattice. Family A lines i, family B lines j,
family C lines k = i + j. Every A-B crossing is a triple point lying on exactly one C line.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 6

# ---- Claim 1: passive devices, B family left floating -> Kron reduction = matrix product
GAB = rng.uniform(0.1, 1.0, (N, N))          # device between A_i and B_j at site (i,j)
GBC = np.zeros((N, 2*N-1))                    # device between B_j and C_k at site (i,j), k=i+j
for i in range(N):
    for j in range(N):
        GBC[j, i+j] += rng.uniform(0.1, 1.0)
# pad each floating B line to ground so every B line has the same total conductance S
tot = GAB.sum(0) + GBC.sum(1)
S = tot.max() * 1.05
Gpad = S - tot

VA = rng.uniform(-1, 1, N)                    # A driven, C held at virtual ground (0 V)
# KCL at floating B nodes: sum_i GAB[i,j](VA_i - VB_j) + sum_k GBC[j,k](0 - VB_j) + Gpad_j(0 - VB_j) = 0
VB = (GAB.T @ VA) / S
IC = GBC.T @ VB                               # current flowing into each grounded C line
pred = (GBC.T @ GAB.T @ VA) / S
print("Claim 1  (floating middle layer computes a product of two stored matrices)")
print("  max |I_C - (1/S) G_CB G_BA V_A| =", np.abs(IC - pred).max())
print("  signal attenuation factor ~ G/S =", round(GAB.mean()/S, 3))

# ---- Claim 2: multiplicative 3-terminal device at each triple point, output on C
x = rng.uniform(-1, 1, N); y = rng.uniform(-1, 1, N)
W = np.ones((N, N))                           # uniform weights
IC2 = np.zeros(2*N-1)
for i in range(N):
    for j in range(N):
        IC2[i+j] += W[i, j] * x[i] * y[j]
print("Claim 2  (uniform multiplicative triple points = convolution)")
print("  max |I_C - conv(x,y)| =", np.abs(IC2 - np.convolve(x, y)).max())

# ---- Coverage: how many sites each C line touches in the rhombus (intrinsic sparsity)
print("Sites per C line k=0..2N-2:", [min(k+1, 2*N-1-k) for k in range(2*N-1)])
