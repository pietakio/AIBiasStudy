import numpy as np
rng = np.random.default_rng(0)
N = 5
# Node (i,j) sits on a-line i, b-line j, c-line k = i - j + 2 (as in the sketch); keep |i-j|<=2 -> 19 nodes
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if abs(i - j) <= 2]
print("triple nodes:", len(nodes))

# Claim 1: gated node (c-line = gate). Current into b_j = sum g_ij * s_k * x_i (triode-region multiplier)
x = rng.normal(size=N); s = rng.normal(size=N)
g = np.ones((N, N))
y = np.zeros(N)
for i, j, k in nodes:
    y[j] += g[i, j] * s[k] * x[i]
# compare with a direct correlation sum: y_j = sum_i s[i-j+2] x_i
y_ref = np.array([sum(s[i - j + 2] * x[i] for i in range(N) if abs(i - j) <= 2) for j in range(N)])
print("gated tri-grid == correlation of two *input* vectors:", np.allclose(y, y_ref))

# Claim 2: passive delta nodes, c-lines floating -> effective a-b conductance is the Kron reduction
G_ab = rng.uniform(0.1, 1, (N, N)); G_ac = rng.uniform(0.1, 1, (N, N)); G_bc = rng.uniform(0.1, 1, (N, N))
# full nodal analysis: a,b driven, b at virtual ground, c floating
xa = rng.normal(size=N)
Dc = G_ac.sum(0) + G_bc.sum(0)
Vc = (G_ac.T @ xa) / Dc                       # KCL on floating c-lines (b at 0 V)
I_b = G_ab.T @ xa + G_bc @ Vc                 # current collected on b-lines
G_eff = G_ab + G_ac @ np.diag(1 / Dc) @ G_bc.T
print("floating c-layer adds a matrix PRODUCT G_ac D^-1 G_cb:", np.allclose(I_b, G_eff.T @ xa))
