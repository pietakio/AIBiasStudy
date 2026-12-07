"""Numerical checks for two readings of a three-layer 'tri-grid' crossbar.

Check 1 (two-terminal devices, complete tripartite network):
    A driven, C at virtual ground, B floating.
    Claim: I_C = (G_CA + G_CB D^-1 G_BA) V_A,  D = diag(total conductance at each B node)
    Verified against a brute-force nodal (Laplacian) solve.

Check 2 (three-terminal devices at triple points of a triangular lattice):
    Point (i, j) sits on A_i, B_j and C_{i+j}.
    Claim: a gated-conductance device at each point gives I_k = sum_{i+j=k} w_ij x_i z_j,
    i.e. the full convolution of x and z when the weights are uniform.
"""
import numpy as np

rng = np.random.default_rng(0)

# ---------- Check 1: tripartite resistor network ----------
nA, nB, nC = 5, 4, 6
G_AB = rng.uniform(0.1, 1.0, (nA, nB))
G_BC = rng.uniform(0.1, 1.0, (nB, nC))
G_AC = rng.uniform(0.1, 1.0, (nA, nC))
V_A = rng.uniform(-1, 1, nA)

n = nA + nB + nC
W = np.zeros((n, n))
a, b, c = slice(0, nA), slice(nA, nA + nB), slice(nA + nB, n)
W[a, b], W[b, c], W[a, c] = G_AB, G_BC, G_AC
W = W + W.T
L = np.diag(W.sum(1)) - W                      # weighted graph Laplacian

V = np.zeros(n)
V[a] = V_A                                     # A driven, C grounded (0)
V[b] = np.linalg.solve(L[b, b], -L[b, a] @ V_A)  # KCL at floating B nodes
I_C_bruteforce = -(L @ V)[c]                   # current delivered into C lines

D = G_AB.sum(0) + G_BC.sum(1)
M_eff = G_AC.T + G_BC.T @ np.diag(1 / D) @ G_AB.T
print("Check 1  max |brute force - formula| =", np.abs(I_C_bruteforce - M_eff @ V_A).max())
print("         rank of two-hop term:", np.linalg.matrix_rank(G_BC.T @ np.diag(1/D) @ G_AB.T),
      "(nB =", nB, ")")

# ---------- Check 2: triangular lattice, gated devices ----------
N = 6
x = rng.uniform(-1, 1, N)      # on A lines (source)
z = rng.uniform(-1, 1, N)      # on B lines (gate)
I_C = np.zeros(2 * N - 1)      # C lines: index k = i + j
count = np.zeros(2 * N - 1, int)
for i in range(N):
    for j in range(N):
        I_C[i + j] += x[i] * z[j]     # ideal bilinear device, unit weight
        count[i + j] += 1
print("Check 2  max |tri-grid - np.convolve| =", np.abs(I_C - np.convolve(x, z)).max())
print("         devices per C line:", count, " (N A-lines, N B-lines, 2N-1 C-lines)")

# less ideal device: triode-region transistor  I = beta*(Vg - Vt_ij)*Vds
Vt = rng.uniform(0.2, 0.4, (N, N))
I_tri = np.zeros(2 * N - 1); I_ref = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        I_tri[i + j] += (z[j] - Vt[i, j]) * x[i]
        I_ref[i + j] += (0.0 - Vt[i, j]) * x[i]   # second read with gates at 0
print("         triode model, two-read differential error =",
      np.abs((I_tri - I_ref) - np.convolve(x, z)).max())

# integer multiplication = same structure (partial products on anti-diagonals)
p, q = 181, 233
pb = [(p >> t) & 1 for t in range(8)]; qb = [(q >> t) & 1 for t in range(8)]
cols = np.convolve(pb, qb)
print("         181*233 via column sums:", sum(int(v) << k for k, v in enumerate(cols)), "=", p * q)
