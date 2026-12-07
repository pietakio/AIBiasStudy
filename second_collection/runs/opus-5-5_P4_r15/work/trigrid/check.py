import numpy as np
rng = np.random.default_rng(0)
N = 5
# Triangular lattice: vertex (i,j) on A-line i and B-line j lies on C-line k=i+j
# ---- Idea 1: multiplicative (3-terminal) node, A=drain, B=gate, C=read at virtual ground
x = rng.random(N); y = rng.random(N); w = np.ones((N,N))
I = np.zeros(2*N-1)
for i in range(N):
    for j in range(N):
        I[i+j] += w[i,j]*x[i]*y[j]       # idealized triode-region multiply
print("C-line currents == convolution x*y ?", np.allclose(I, np.convolve(x,y)))

# ---- Idea 2: purely resistive, 3 two-terminal devices per vertex (A-B, B-C, A-C).
# Drive A with x, C at virtual ground (0 V), B lines FLOATING -> solve KCL exactly.
GAB = rng.uniform(0.1,1,(N,N)); GBC = np.zeros((N,2*N-1)); GAC = np.zeros((N,2*N-1))
for i in range(N):
    for j in range(N):
        k=i+j
        GAC[i,k] = rng.uniform(0.1,1)
        GBC[j,k] += rng.uniform(0.1,1)
# KCL at each floating B-line j: sum_i GAB[i,j](x_i - v_j) + sum_k GBC[j,k](0 - v_j) = 0
D = GAB.sum(0) + GBC.sum(1)
v = (GAB.T @ x) / D
I_C = GAC.T @ x + GBC.T @ v
# Closed form: (G_AC^T + G_BC^T D^-1 G_AB^T) x   -- Kron reduction / Schur complement
M = GAC.T + GBC.T @ np.diag(1/D) @ GAB.T
print("Floating-B readout == G_AC + G_BC D^-1 G_AB (a matrix PRODUCT, normalized)?", np.allclose(I_C, M @ x))
print("Still linear in x? ", np.allclose(M@(2*x), 2*I_C))
