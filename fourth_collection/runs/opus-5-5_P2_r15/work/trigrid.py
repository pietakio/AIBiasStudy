"""Nodal analysis of a 3-family (triangular) crossbar, 5 lines per family.
Node (i,j) sits at a_i ∩ b_j ∩ c_k with k = i - j + 2 (read off the sketch:
rows b0..b4 contain 3,4,5,4,3 nodes -> 19-node hexagon)."""
import numpy as np
rng = np.random.default_rng(0)
N = 5
nodes = [(i, j, i - j + 2) for j in range(N) for i in range(N) if 0 <= i - j + 2 < N]
print("nodes:", len(nodes))

# --- 1. Passive linear Y (star) device at each node: arms g_a, g_b, g_c to a floating centre
g = rng.uniform(1, 10, size=(len(nodes), 3))          # arbitrary units (uS)
P = 3 * N                                              # ports: a0..a4, b0..b4, c0..c4
port = lambda fam, idx: fam * N + idx
# Full nodal matrix: ports + one internal node per device, then Schur-complement the internals
M = len(nodes); Y = np.zeros((P + M, P + M))
for n, ((i, j, k), gs) in enumerate(zip(nodes, g)):
    for fam, idx, gg in zip(range(3), (i, j, k), gs):
        p, q = port(fam, idx), P + n
        Y[p, p] += gg; Y[q, q] += gg; Y[p, q] -= gg; Y[q, p] -= gg
Ypp, Ypi, Yii = Y[:P, :P], Y[:P, P:], Y[P:, P:]
Yport = Ypp - Ypi @ np.linalg.solve(Yii, Ypi.T)       # 15x15 port conductance matrix
print("port matrix symmetric:", np.allclose(Yport, Yport.T))

# Delta-equivalent: pairwise conductances g_xy = g_x g_y / sum(g)
Yd = np.zeros((P, P))
for (i, j, k), (ga, gb, gc) in zip(nodes, g):
    S = ga + gb + gc
    for (f1, i1, x1), (f2, i2, x2) in [((0, i, ga), (1, j, gb)), ((0, i, ga), (2, k, gc)), ((1, j, gb), (2, k, gc))]:
        p, q, gg = port(f1, i1), port(f2, i2), x1 * x2 / S
        Yd[p, p] += gg; Yd[q, q] += gg; Yd[p, q] -= gg; Yd[q, p] -= gg
print("star == three pairwise (delta) crossbars:", np.allclose(Yport, Yd))

# Sparsity pattern of the a-b block: banded |i-j|<=2
print("support of G_ab (a rows, b cols):\n", (np.abs(Yport[:N, N:2*N]) > 1e-12).astype(int))
# Drive a-lines, hold b and c at virtual ground -> two MVMs at once (rows and diagonals)
x = rng.uniform(-0.2, 0.2, N)
V = np.concatenate([x, np.zeros(2 * N)])
I = Yport @ V
print("I_b (row read)      :", np.round(I[N:2*N], 3))
print("I_c (diagonal read) :", np.round(I[2*N:], 3))

# --- 2. Gated (3-terminal, memtransistor-like) device: a-b channel, gate on c
# I_ab = W_ij * (g0 + beta*V_c) * (V_a - V_b), linear-in-gate regime
W = np.ones((N, N)); g0, beta = 0.0, 1.0
xa = rng.normal(size=N); zc = rng.normal(size=N)
Ib = np.zeros(N)
for i, j, k in nodes:
    Ib[j] += W[i, j] * (g0 + beta * zc[k]) * xa[i]
ref = np.array([sum(xa[i] * zc[i - j + 2] for i in range(N) if 0 <= i - j + 2 < N) for j in range(N)])
print("gated tri-grid output == cross-correlation of x and z:", np.allclose(Ib, ref))
print("  (np.correlate check, centre 5 lags):",
      np.allclose(ref[::-1], np.correlate(zc, xa, mode="full")[2:7]))
