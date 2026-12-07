"""Two checks for the tri-grid idea.
1. Pairwise (two-terminal) tri-grid: drive A, ground C, float B.
   Full nodal analysis vs. the closed form  I_C = (G_AC^T + G_BC^T D^-1 G_AB^T) V_A
2. Triple-junction tri-grid with gated (three-terminal) devices:
   lines A_i (gate), B_j (drain), C_k (source, virtual ground), k = i + j.
   Square-law triode model: I = beta * (Vov * Vd - Vd^2 / 2).
"""
import numpy as np
rng = np.random.default_rng(0)

# ---------- 1. tripartite resistor network ----------
nA, nB, nC = 5, 3, 4
G_AB = rng.uniform(0.1, 1.0, (nA, nB))
G_BC = rng.uniform(0.1, 1.0, (nB, nC))
G_AC = rng.uniform(0.1, 1.0, (nA, nC))
N = nA + nB + nC
W = np.zeros((N, N))
A = slice(0, nA); B = slice(nA, nA + nB); C = slice(nA + nB, N)
W[A, B] = G_AB; W[B, C] = G_BC; W[A, C] = G_AC
W = W + W.T
L = np.diag(W.sum(1)) - W                      # graph Laplacian
V_A = rng.normal(size=nA)
# B floats (net current 0), A = V_A, C = 0
V_B = np.linalg.solve(L[B, B], -L[B, A] @ V_A)
V = np.concatenate([V_A, V_B, np.zeros(nC)])
I_C_full = -(L @ V)[C]                         # current flowing into the grounded C lines
D = np.diag(G_AB.sum(0) + G_BC.sum(1))
I_C_formula = (G_AC.T + G_BC.T @ np.linalg.inv(D) @ G_AB.T) @ V_A
print("1. floating-middle-layer check")
print("   max |nodal - formula| =", np.abs(I_C_full - I_C_formula).max())
print("   B voltages inside range of A voltages and ground:",
      bool((V_B <= max(V_A.max(), 0)).all() and (V_B >= min(V_A.min(), 0)).all()))
M_bottleneck = G_BC.T @ np.linalg.inv(D) @ G_AB.T
print("   rank of the through-B path:", np.linalg.matrix_rank(M_bottleneck), "(nB =", nB, ")")

# ---------- 2. gated triple junctions ----------
n = 8
a = rng.uniform(-0.3, 0.3, n)                  # signal on A lines (gate)
b = rng.uniform(-0.1, 0.1, n)                  # signal on B lines (drain)
beta = np.ones((n, n))                         # uniform stored weights
def run(vov, vd, beta):
    out = np.zeros(2 * n - 1)
    for i in range(n):
        for j in range(n):
            out[i + j] += beta[i, j] * (vov[i] * vd[j] - vd[j] ** 2 / 2)
    return out
bias = 0.5
single = run(bias + a, b, beta)
diff = (run(bias + a, b, beta) - run(bias - a, b, beta)) / 2
target = np.convolve(a, b)
print("2. gated triple-junction check (uniform weights)")
print("   single-ended  max error vs conv(a,b):", np.abs(single - target).max())
print("   differential  max error vs conv(a,b):", np.abs(diff - target).max())
# role swap: drive A and read along the other family -> correlation
Wt = rng.uniform(0.5, 1.5, (n, n))
diffW = (run(bias + a, b, Wt) - run(bias - a, b, Wt)) / 2
ref = np.array([sum(Wt[i, k - i] * a[i] * b[k - i] for i in range(n) if 0 <= k - i < n)
                for k in range(2 * n - 1)])
print("   weighted version matches sum_{i+j=k} W_ij a_i b_j:", np.allclose(diffW, ref))
# fixed b turns the array into a linear map on a
Mmat = np.zeros((2 * n - 1, n))
for i in range(n):
    for j in range(n):
        Mmat[i + j, i] = b[j]
print("   with b held fixed, map a -> c is the banded (Toeplitz) matrix of b:",
      np.allclose(Mmat @ a, target))
