import numpy as np
rng = np.random.default_rng(0)
nA, nB, nC = 4, 3, 5
G_AB = rng.uniform(0.1,1,(nA,nB)); G_BC = rng.uniform(0.1,1,(nB,nC)); G_AC = rng.uniform(0.1,1,(nA,nC))
V_A = rng.normal(size=nA)

# Full nodal analysis: A driven, C at virtual ground, B floating
D = G_AB.sum(0) + G_BC.sum(1)            # total conductance on each B wire
V_B = (G_AB.T @ V_A) / D                  # KCL on each floating B wire
I_C_full = G_AC.T @ V_A + G_BC.T @ V_B

# Closed form: direct term + normalized product of two stored matrices
M = G_AC.T + G_BC.T @ np.diag(1/D) @ G_AB.T
print("floating middle layer, closed form matches:", np.allclose(I_C_full, M @ V_A))

# Concurrent triangular lattice: point (i,j) lies on A_i, B_j, C_{i+j}
x = rng.normal(size=4); y = rng.normal(size=4)
out = np.zeros(7)
for i in range(4):
    for j in range(4):
        out[i+j] += 1.0 * x[i] * y[j]     # 3-terminal multiplier, unit weight
print("triple-point lattice = convolution:", np.allclose(out, np.convolve(x, y)))
