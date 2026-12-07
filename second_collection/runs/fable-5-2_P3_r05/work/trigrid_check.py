"""Numerical sanity checks for the tri-grid ideas.
Check 1: three wire families A, B, C with ordinary 2-terminal conductances
         between every pair (tripartite network). Float the B layer and
         compare the solved circuit against  I_C = (G_CA + G_CB D^-1 G_BA) V_A.
Check 2: triple-point geometry (lines a, b, k meet iff k = a + b) with a
         gated 3-terminal element at each vertex -> convolution.
"""
import numpy as np
rng = np.random.default_rng(0)

# ---------- Check 1: full nodal solve of the tripartite resistor network ----
N, r = 6, 3                       # A and C have N wires, floating B has r
G_AB = rng.uniform(0.1, 1, (N, r))
G_BC = rng.uniform(0.1, 1, (r, N))
G_AC = rng.uniform(0.1, 1, (N, N))
n = N + r + N                     # node order: A, B, C
W = np.zeros((n, n))
A, B, C = slice(0, N), slice(N, N + r), slice(N + r, n)
W[A, B] = G_AB; W[B, C] = G_BC; W[A, C] = G_AC
W = W + W.T
L = np.diag(W.sum(1)) - W         # Laplacian: I = L V

V_A = rng.normal(size=N)
# A driven, C held at 0 V (virtual ground), B floating (zero net current)
V_B = np.linalg.solve(L[B, B], -L[B, A] @ V_A)
V = np.concatenate([V_A, V_B, np.zeros(N)])
I_C = -(L @ V)[C]                 # current flowing into the C virtual grounds

D = np.diag(G_AB.sum(0) + G_BC.sum(1))
W_eff = G_AC.T + G_BC.T @ np.linalg.inv(D) @ G_AB.T
print("Check 1  max |circuit - formula| =", np.abs(I_C - W_eff @ V_A).max())
print("         rank of two-hop part    =", np.linalg.matrix_rank(G_BC.T @ np.linalg.inv(D) @ G_AB.T), "(r =", r, ")")

# ---------- Check 2: triple points + gated device = convolution -------------
N = 8
x = rng.normal(size=N)            # voltages on A lines (channel input)
y = rng.uniform(0, 1, size=N)     # gate signals on B lines
g = np.ones((N, N))               # programmable weight at vertex (a, b)
I_K = np.zeros(2 * N - 1)         # K lines (third direction) at virtual ground
for a in range(N):
    for b in range(N):
        k = a + b                 # the ONLY third-family line through this vertex
        I_K[k] += g[a, b] * y[b] * (x[a] - 0.0)   # I = G(V_gate) * (V_a - V_k)
print("Check 2  max |tri-grid - np.convolve| =", np.abs(I_K - np.convolve(x, y)).max())

# count: triple points in a rhombus patch vs. entries of a full 3-index tensor
print(f"         wires: {N}+{N}+{2*N-1}, triple points: {N*N}, full tensor would need: {N*N*(2*N-1)}")
