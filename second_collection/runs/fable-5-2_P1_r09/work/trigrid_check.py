"""Numerical checks for two readings of a three-layer 'tri-grid' array.

Case 1: two-terminal memristors between wire families A, B, C (pairwise crossings).
        Drive A, ground C, leave B floating. Claim:
            I_C = (G_CA + G_CB D_B^-1 G_BA) V_A,  D_B = diag(row sums of G_BA and G_BC)
        i.e. the Schur complement (Kron reduction) of the network Laplacian.

Case 2: one three-terminal multiplying device at each triple crossing of a triangular
        lattice. Geometry forces the third wire index to be k = i + j. Claim:
            reading on the 'sum' family gives a weighted convolution,
            reading on another family gives a weighted correlation.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 6

# ---------- Case 1: brute-force nodal analysis vs closed form ----------
G_AB = rng.uniform(0.1, 1.0, (N, N))   # A_i -- B_j
G_BC = rng.uniform(0.1, 1.0, (N, N))   # B_j -- C_k
G_AC = rng.uniform(0.1, 1.0, (N, N))   # A_i -- C_k
V_A = rng.normal(size=N)

# Full Laplacian over nodes [A | B | C]
W = np.zeros((3 * N, 3 * N))
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
W[A, B] = G_AB; W[B, A] = G_AB.T
W[B, C] = G_BC; W[C, B] = G_BC.T
W[A, C] = G_AC; W[C, A] = G_AC.T
L = np.diag(W.sum(1)) - W

# Solve for floating B with A driven and C at 0 V
V_B = np.linalg.solve(L[B, B], -L[B, A] @ V_A)
V = np.concatenate([V_A, V_B, np.zeros(N)])
I_C_brute = -(L @ V)[C]                 # current delivered into the grounded C wires

D_B = np.diag(G_AB.sum(0) + G_BC.sum(1))
I_C_formula = (G_AC.T + G_BC.T @ np.linalg.inv(D_B) @ G_AB.T) @ V_A
print("Case 1 max |brute - formula| :", np.abs(I_C_brute - I_C_formula).max())

# Linearity in the inputs (it must be: all devices are ohmic)
V2 = rng.normal(size=N)
f = lambda v: (G_AC.T + G_BC.T @ np.linalg.inv(D_B) @ G_AB.T) @ v
print("Case 1 linear in V_A        :", np.allclose(f(V_A + 2 * V2), f(V_A) + 2 * f(V2)))

# ---------- Case 2: triple points, device current = G_ij * a_i * b_j onto wire k=i+j ----------
a = rng.normal(size=N)
b = rng.normal(size=N)
G = np.ones((N, N))

# Explicit sum over physical lattice sites (i, j); C has 2N-1 wires
I_sum_family = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        I_sum_family[i + j] += G[i, j] * a[i] * b[j]
print("Case 2 uniform G == np.convolve:", np.allclose(I_sum_family, np.convolve(a, b)))

# Same lattice, now drive A and C, read B:  I_j = sum_i G_ij a_i c_{i+j}
c = rng.normal(size=2 * N - 1)
I_B = np.array([sum(G[i, j] * a[i] * c[i + j] for i in range(N)) for j in range(N)])
print("Case 2 read other family == correlation:",
      np.allclose(I_B, np.correlate(c, a, mode="valid")))

# Effective matrix seen by 'a' is G (stored) Hadamard a Hankel matrix set by live voltages c
H = np.array([[c[i + j] for i in range(N)] for j in range(N)])
Gw = rng.uniform(0.1, 1.0, (N, N))
I_B_w = np.array([sum(Gw[i, j] * a[i] * c[i + j] for i in range(N)) for j in range(N)])
print("Case 2 effective matrix = G.T * Hankel(c):", np.allclose(I_B_w, (Gw.T * H) @ a))

# Tie C wire k to k+N at the edge -> cyclic convolution (index arithmetic mod N)
cyc = np.zeros(N)
for k in range(2 * N - 1):
    cyc[k % N] += I_sum_family[k]
print("Case 2 wrapped == cyclic conv (FFT):",
      np.allclose(cyc, np.fft.ifft(np.fft.fft(a) * np.fft.fft(b)).real))

# Counting: programmable devices vs entries of a general order-3 tensor
print(f"Devices at triple points: {N*N}; general 3-tensor entries: {N*N*(2*N-1)}")
