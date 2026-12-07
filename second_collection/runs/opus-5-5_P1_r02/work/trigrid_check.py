# Nodal analysis of a three-family resistive grid: A driven, B at virtual ground, C floating.
# Check: I_B = G_AB^T V + G_BC D^-1 G_AC^T V, where D = diag(column sums onto each C line)
import numpy as np
rng = np.random.default_rng(0)
N = 5
GAB, GAC, GBC = (rng.uniform(0.1, 1, (N, N)) for _ in range(3))
V = rng.uniform(-1, 1, N)
# Solve for floating C node voltages by KCL
D = GAC.sum(0) + GBC.sum(0)
vC = np.linalg.solve(np.diag(D), GAC.T @ V)
I_B = GAB.T @ V + GBC @ vC
pred = GAB.T @ V + GBC @ np.diag(1/D) @ GAC.T @ V
print("KCL result :", np.round(I_B, 6))
print("prediction :", np.round(pred, 6))
# Linearity check: scale input, output scales identically (no trilinear term possible)
print("linear in V:", np.allclose(GAB.T @ (2*V) + GBC @ np.diag(1/D) @ GAC.T @ (2*V), 2*I_B))
