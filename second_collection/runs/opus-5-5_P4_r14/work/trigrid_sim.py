"""
Tri-grid toy model: three line families A (rows), B (cols), C (diagonals, i+j = k)
on a rhombic patch of a triangular lattice. Every node (i,j) sits on A_i, B_j, C_{i+j}.

Two junction types are compared:
  1. Passive: three memristors in a star (Y) joining the three lines at each node.
  2. Multiplicative: a 3-terminal device (e.g. transistor in triode) whose
     A->C conductance is gated by the B-line voltage.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5                      # lines per family in A and B
K = 2 * N - 1              # diagonal lines C_0 .. C_{2N-2}

# ---------- 1. Passive Y-junctions: Y-Delta reduces everything to pairwise ----------
gA, gB, gC = (rng.uniform(0.5, 2.0, (N, N)) for _ in range(3))
# Star-mesh transform at each node: pairwise conductance = g_x * g_y / (gA+gB+gC)
S = gA + gB + gC
G_AB, G_BC, G_CA = gA * gB / S, gB * gC / S, gC * gA / S

# Build the full nodal Laplacian on (A lines, B lines, C lines, star centres) and
# eliminate the internal star centres (Kron reduction) to confirm the equivalence.
nA, nB, nC, nS = N, N, K, N * N
n = nA + nB + nC + nS
L = np.zeros((n, n))
def add(u, v, g):
    L[u, u] += g; L[v, v] += g; L[u, v] -= g; L[v, u] -= g
for i in range(N):
    for j in range(N):
        s = nA + nB + nC + i * N + j
        add(i, s, gA[i, j]); add(nA + j, s, gB[i, j]); add(nA + nB + i + j, s, gC[i, j])
ext = np.arange(nA + nB + nC); inn = np.arange(nA + nB + nC, n)
L_red = L[np.ix_(ext, ext)] - L[np.ix_(ext, inn)] @ np.linalg.solve(L[np.ix_(inn, inn)], L[np.ix_(inn, ext)])
# Off-diagonal block A-B of the reduced Laplacian should equal -G_AB
print("Passive Y-junction == pairwise couplings only?",
      np.allclose(-L_red[:nA, nA:nA + nB], G_AB))
print("  -> currents are LINEAR in line voltages: I = L_red @ V (no true 3-way product)\n")

# ---------- 2. Multiplicative junctions: dynamic x dynamic convolution ----------
# I through node (i,j) into C_{i+j}  =  W_ij * x_i * y_j   (x on A lines, y on B gates)
W = np.ones((N, N))                       # uniform weights
x = rng.normal(size=N); y = rng.normal(size=N)
I_C = np.zeros(K)
for i in range(N):
    for j in range(N):
        I_C[i + j] += W[i, j] * x[i] * y[j]
print("Uniform weights: C-line currents == np.convolve(x, y)?",
      np.allclose(I_C, np.convolve(x, y)))

# Non-uniform stored weights: a 'learned' bilinear map with convolutional wiring
W = rng.uniform(0, 1, (N, N))
I_C = np.array([sum(W[i, k - i] * x[i] * y[k - i] for i in range(N) if 0 <= k - i < N)
                for k in range(K)])
T = np.zeros((K, N, N))                   # equivalent 3-tensor T[k,i,j]
for i in range(N):
    for j in range(N):
        T[i + j, i, j] = W[i, j]
print("Weighted case equals contraction with sparse 3-tensor T[k,i,j] (nonzero only on i+j=k)?",
      np.allclose(I_C, np.einsum('kij,i,j->k', T, x, y)))
print(f"  tensor entries a full cube would need: {K*N*N}, devices on tri-grid: {N*N}")
