"""Tri-grid (tripartite) memristor network demo.

Mode 1: all three families driven -> superposed MVMs.
Mode 2: c-family floating -> Schur complement = one-shot matrix product B D^-1 A.
Mode 3: three-terminal devices at triple points (i+j+k=N) -> convolution.
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5  # 5 wires per family, like Rachel's drawing (indices 0..4)

# Programmed conductances (all positive, like real memristors), in mS
G_ac = rng.uniform(0.05, 1.0, (N, N))   # device between a_i and c_k
G_bc = rng.uniform(0.05, 1.0, (N, N))   # device between b_j and c_k
G_ab = np.zeros((N, N))                 # no direct a-b devices (Mode 2 config)
g_shunt = rng.uniform(0.1, 0.5, N)      # programmable shunt on each c wire

# ---- Build full Kirchhoff (Laplacian) system over all 3N nodes ----
# Node order: [a (0..N-1), b (N..2N-1), c (2N..3N-1)]
L = np.zeros((3 * N, 3 * N))
def add_device(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g

for i in range(N):
    for k in range(N):
        add_device(i, 2 * N + k, G_ac[i, k])
for j in range(N):
    for k in range(N):
        add_device(N + j, 2 * N + k, G_bc[j, k])
for k in range(N):
    L[2 * N + k, 2 * N + k] += g_shunt[k]  # shunt c_k to ground

x = rng.uniform(-1, 1, N)  # input voltages on a-wires

# ---- Mode 2: drive a with x, hold b at virtual ground, float c ----
# Unknowns: V_c. KCL at c nodes: L_ca x + L_cc V_c = 0
L_cc = L[2*N:, 2*N:]
L_ca = L[2*N:, :N]
V_c = np.linalg.solve(L_cc, -L_ca @ x)
# Measured current flowing into each b virtual ground:
I_b_physical = G_bc @ V_c   # V_b = 0, so I into b_j = sum_k G_bc[j,k] * V_ck

# Prediction: I_b = B D^-1 A x, with D = diag(total conductance on each c wire)
D = np.diag(G_ac.sum(axis=0) + G_bc.sum(axis=0) + g_shunt)
M_eff = G_bc @ np.linalg.inv(D) @ G_ac.T
I_b_predicted = M_eff @ x

print("=== Mode 2: floating c-wires compute B D^-1 A in one shot ===")
print("I_b from full Kirchhoff solve :", np.round(I_b_physical, 6))
print("I_b from  B D^-1 A x formula  :", np.round(I_b_predicted, 6))
print("max |error| =", np.max(np.abs(I_b_physical - I_b_predicted)))

# ---- Mode 1 sanity check: all families driven -> superposed MVMs ----
V_b_in = rng.uniform(-1, 1, N)
V_c_in = rng.uniform(-1, 1, N)
V_all = np.concatenate([x, V_b_in, V_c_in])
I_all = L @ V_all
I_b_mode1 = I_all[N:2*N]
D_b = np.diag(G_ab.sum(axis=0) + G_bc.sum(axis=1))
# L V gives current flowing OUT of each node, so flip sign for delivered current
I_b_block = -(G_ab.T @ x + G_bc @ V_c_in - D_b @ V_b_in)
print("\n=== Mode 1: all driven -> I_b = G_ab^T x + G_bc V_c - D_b V_b ===")
print("max |error| =", np.max(np.abs(I_b_mode1 - I_b_block)))

# ---- Mode 3: triple-point tensor (support i+j+k = N-1... use i+j+k = N_tp) ----
# Devices only where lines are concurrent: i + j + k = N - 1 (0-indexed).
# Unit weights -> output on c is exactly (reversed-index) convolution x*y.
Ntp = N - 1
t = np.zeros((N, N, N))
for i in range(N):
    for j in range(N):
        k = Ntp - i - j
        if 0 <= k < N:
            t[i, j, k] = 1.0
y = rng.uniform(-1, 1, N)
z = np.einsum('ijk,i,j->k', t, x, y)          # what the gated tri-grid computes
conv = np.convolve(x, y)[:N]                   # (x*y)_m = sum_{i+j=m} x_i y_j
print("\n=== Mode 3: triple-point geometry hardwires convolution ===")
print("tri-grid output z (k reversed):", np.round(z[::-1], 6))
print("np.convolve(x, y)[:N]         :", np.round(conv, 6))
print("max |error| =", np.max(np.abs(z[::-1] - conv)))
