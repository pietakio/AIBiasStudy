"""Tri-grid (triangular 3-family) resistive network model, matching the sketch.
Lines a_i (red, down-right), b_j (yellow, horizontal), c_k (green, up-right), i,j,k in 0..4.
Triple junctions where k = i - j + 2 (inferred from labels: R00 on c2, R02 on c0, R24 on c0).
Each junction = 3-terminal node; modeled as Y (star) of conductances to a floating center."""
import numpy as np
rng = np.random.default_rng(0)
N = 5
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("active triple junctions:", len(nodes))
# port index: a 0..4, b 5..9, c 10..14 ; hidden centers 15..
P = 3 * N; M = P + len(nodes)
G = rng.uniform(0.1, 1.0, size=(len(nodes), 3))  # Y-arm conductances (a,b,c)
L = np.zeros((M, M))
def add(u, v, g):
    L[u, u] += g; L[v, v] += g; L[u, v] -= g; L[v, u] -= g
for n, (i, j, k) in enumerate(nodes):
    add(P + n, i, G[n, 0]); add(P + n, N + j, G[n, 1]); add(P + n, 2 * N + k, G[n, 2])
# Kron-reduce hidden centers -> port Laplacian (15x15)
Lpp = L[:P, :P] - L[:P, P:] @ np.linalg.solve(L[P:, P:], L[P:, :P])
print("port Laplacian symmetric:", np.allclose(Lpp, Lpp.T), " zero row sums:", np.allclose(Lpp.sum(1), 0))
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
print("a-a, b-b, c-c blocks diagonal (no intra-family coupling):",
      all(np.allclose(Lpp[S, S], np.diag(np.diag(Lpp[S, S]))) for S in (A, B, C)))
Gab, Gac, Gbc = -Lpp[A, B], -Lpp[A, C], -Lpp[B, C]
print("G_ab sparsity (band |i-j|<=2):\n", (Gab > 1e-12).astype(int))
# Y-Delta check: G_ab = ga*gb/(ga+gb+gc)
n = 0; i, j, k = nodes[n]
print("Y-Delta check:", np.isclose(Gab[i, j], G[n, 0] * G[n, 1] / G[n].sum()))

# Mode 1: drive a, ground b & c, read I_c  -> ordinary MVM
Va = rng.normal(size=N)
V = np.zeros(P); V[A] = Va
I = Lpp @ V
print("read c, a driven: I_c = -G_ac^T Va :", np.allclose(I[C], -Gac.T @ Va))

# Mode 2: drive a, ground b, FLOAT c -> I_b = -(G_ab^T + G_bc D_c^-1 G_ac^T) Va
Dc = np.diag(Lpp[C, C])
Vc = np.linalg.solve(Lpp[C, C], -Lpp[C, A] @ Va)
V = np.zeros(P); V[A] = Va; V[C] = Vc
I = Lpp @ V
pred = -(Gab.T + Gbc @ np.diag(1 / Dc) @ Gac.T) @ Va
print("float c: I_b matches G_ab^T + G_bc Dc^-1 G_ac^T :", np.allclose(I[B], pred), " I_c=0:", np.allclose(I[C], 0))

# Mode 3: multiplicative (gated) junctions, uniform weight -> c-line sums are a correlation
x, y = rng.normal(size=N), rng.normal(size=N)
Ic = np.zeros(N)
for (i, j, k) in nodes: Ic[k] += x[i] * y[j]
full = np.correlate(x, y, mode="full")  # lag i-j = -4..4
print("gated-node c-currents = central 5 lags of xcorr(x,y):", np.allclose(Ic, full[2:7]))
