import numpy as np
rng = np.random.default_rng(0)
N = 4
# --- 1) Linear pairwise tri-grid: families A,B,C, memristor at each pairwise crossing.
GAB, GAC, GBC = (rng.uniform(0.1, 1, (N, N)) for _ in range(3))
# Drive A with V, hold B at virtual ground, let C float. Solve KCL on C nodes.
V = rng.uniform(-1, 1, N)
# KCL on C_k: sum_i GAC[i,k](V_i - Vc_k) + sum_j GBC[j,k](0 - Vc_k) = 0
D = GAC.sum(0) + GBC.sum(0)
Vc = (GAC.T @ V) / D
IB_sim = GAB.T @ V + GBC @ Vc            # current into grounded B lines
# Kron reduction prediction: effective A->B coupling = GAB + GAC diag(1/D) GBC^T
IB_pred = (GAB + GAC @ np.diag(1 / D) @ GBC.T).T @ V
print("Kron reduction matches:", np.allclose(IB_sim, IB_pred))

# --- 2) Y-Delta: a 3-way junction made of linear conductances is just 3 pairwise ones
ga, gb, gc = 0.3, 0.7, 0.5
s = ga + gb + gc
print("Y->Delta pairwise conductances:", ga*gb/s, gb*gc/s, ga*gc/s)

# --- 3) Triangular lattice indexing: point (i,j) lies on A_i, B_j, C_{i+j}.
# With a multiplicative junction (current ~ w * V_A * V_B, collected on C):
x, y = rng.uniform(-1, 1, N), rng.uniform(-1, 1, N)
IC = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        IC[i + j] += 1.0 * x[i] * y[j]     # all weights = 1
print("Equal weights -> C currents == convolution(x, y):", np.allclose(IC, np.convolve(x, y)))
