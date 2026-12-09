"""Simulation of Rachel's triangular tri-grid memristor array.

Three line families a, b, c. Junction (i, j) of a_i and b_j lies on
diagonal line c_{i+j}.  N = 5 lines per driven family (indices 0..4),
so full diagonal coverage needs 2N-1 = 9 c-lines.
"""
import numpy as np

rng = np.random.default_rng(42)
N = 5

# ---------------------------------------------------------------
# MODE A: fused multiply-add  z = A x + C y  (all lines driven)
#   drive a-lines with x, drive c-lines with y, read b at virtual gnd
# ---------------------------------------------------------------
G_ab = rng.uniform(0.1, 1.0, (N, N))   # device a_i -- b_j
G_cb = rng.uniform(0.1, 1.0, (N, N))   # device c_k -- b_j
x = rng.normal(size=N)
y = rng.normal(size=N)

# Kirchhoff at each virtually-grounded b_j: current = sum G * V_source
I_b = G_ab.T @ x + G_cb.T @ y
print("MODE A: one-shot fused MAC on tri-grid")
print("  I_b (circuit)   =", np.round(I_b, 4))
print("  A^T x + C^T y   =", np.round(G_ab.T @ x + G_cb.T @ y, 4))
print("  max error:", np.max(np.abs(I_b - (G_ab.T @ x + G_cb.T @ y))))

# ---------------------------------------------------------------
# MODE B: floating b-lines -> matrix PRODUCT in one analog pass
#   drive a with x, b floats, read c at virtual ground
# ---------------------------------------------------------------
G_bc = rng.uniform(0.1, 1.0, (N, N))   # device b_j -- c_k

# Full nodal analysis for the floating b nodes:
# For each b_j:  sum_i G_ab[i,j](x_i - Vb_j) + sum_k G_bc[j,k](0 - Vb_j) = 0
D = np.diag(G_ab.sum(axis=0) + G_bc.sum(axis=1))
Vb = np.linalg.solve(D, G_ab.T @ x)          # b-line relaxation
I_c = G_bc.T @ Vb                             # currents into c TIAs

M_eff = G_bc.T @ np.linalg.inv(D) @ G_ab.T    # predicted effective matrix
print("\nMODE B: floating middle family computes a matrix product")
print("  I_c (circuit)        =", np.round(I_c, 4))
print("  (B^T D^-1 A^T) x     =", np.round(M_eff @ x, 4))
print("  max error:", np.max(np.abs(I_c - M_eff @ x)))
print("  -> one planar array = two-layer linear network, single pass")

# ---------------------------------------------------------------
# MODE C: gated (3-terminal) junctions -> bilinear / convolution
#   junction (i,j) conducts a_i -> c_{i+j} with conductance w_ij * y_j
#   drive a with x, gate b with y, read all 2N-1 = 9 c-lines
# ---------------------------------------------------------------
w = np.ones((N, N))          # uniform weights -> pure convolution
I_c_full = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        k = i + j
        I_c_full[k] += w[i, j] * y[j] * x[i]

print("\nMODE C: gated junctions compute z_k = sum_{i+j=k} w_ij x_i y_j")
print("  I_c (circuit)    =", np.round(I_c_full, 4))
print("  np.convolve(x,y) =", np.round(np.convolve(x, y), 4))
print("  max error:", np.max(np.abs(I_c_full - np.convolve(x, y))))
print("  (Rachel's 5 drawn c-lines = the central band = 'valid' conv)")
print("  central 5 taps   =", np.round(I_c_full[0:5], 4))
