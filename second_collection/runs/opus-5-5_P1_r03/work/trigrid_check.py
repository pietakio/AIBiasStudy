# Three wire families A, B, C; memristors (two-terminal) on A-B, B-C, A-C crossings.
# Drive A, hold C at virtual ground, leave B floating. Solve full nodal analysis
# and compare with the predicted Schur-complement form.
import numpy as np
rng = np.random.default_rng(0)
N = 5
GAB, GBC, GAC = (rng.uniform(1e-6, 1e-4, (N, N)) for _ in range(3))
VA = rng.uniform(-0.2, 0.2, N)
# KCL at floating B nodes: sum_a GAB[a,b](VA_a - VB_b) + sum_c GBC[b,c](0 - VB_b) = 0
D = np.diag(GAB.sum(0) + GBC.sum(1))
VB = np.linalg.solve(D, GAB.T @ VA)
IC_full = GAC.T @ VA + GBC.T @ VB              # current into grounded C lines
IC_pred = (GAC.T + GBC.T @ np.linalg.inv(D) @ GAB.T) @ VA
print("max |diff|:", np.abs(IC_full - IC_pred).max())
# linearity check: doubling input doubles output -> still a pure linear map
print("linear:", np.allclose(2*IC_pred, (GAC.T + GBC.T@np.linalg.inv(D)@GAB.T)@(2*VA)))
