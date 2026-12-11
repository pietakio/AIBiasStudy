import numpy as np
rng = np.random.default_rng(1)
N = 5
# Nodes of Richard's hexagon: R_ij = a_i ∩ b_j, kept only where a c-line passes.
# c-lines run along the diagonals of the a×b matrix:  k = i - j + 2
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if abs(i - j) <= 2]
print("triple-intersection nodes:", len(nodes))

# ---------- 1) Gated (multiplying) node: I = w * Vgate * Vdrive ----------
a, b, c = rng.normal(size=(3, N))
w = np.ones(len(nodes))
# b gates, a drives, read currents on c-lines
Ic = np.zeros(N)
for (i, j, k), wn in zip(nodes, w): Ic[k] += wn * a[i] * b[j]
print("read c  :", np.round(Ic, 4))
print("corr    :", np.round(np.convolve(a, b[::-1])[2:7], 4), "(cross-correlation, 'same' mode)")
# b gates, c drives, read currents on a-lines
Ia = np.zeros(N)
for (i, j, k), wn in zip(nodes, w): Ia[i] += wn * b[j] * c[k]
print("read a  :", np.round(Ia, 4))
print("conv    :", np.round(np.convolve(b, c)[2:7], 4), "(convolution, 'same' mode)")

# ---------- 2) Passive node: three memristors in a Y to a floating centre ----------
G = rng.uniform(0.5, 2, size=(len(nodes), 3))   # (g_a, g_b, g_c) per node
def solve(Va, Vb, Vc):
    """Full nodal analysis: lines are driven sources, node centres float. Returns line currents."""
    V = [Va, Vb, Vc]; I = [np.zeros(N) for _ in range(3)]
    for (idx, g) in zip(nodes, G):
        vn = sum(g[f] * V[f][idx[f]] for f in range(3)) / g.sum()  # floating centre
        for f in range(3): I[f][idx[f]] += g[f] * (V[f][idx[f]] - vn)
    return np.concatenate(I)
# Build the 15x15 response matrix and test linearity/superposition
M = np.column_stack([solve(*np.split(e, 3)) for e in np.eye(3 * N)])
x = rng.normal(size=3 * N)
print("\npassive Y network linear?  ", np.allclose(M @ x, solve(*np.split(x, 3))))
print("matrix symmetric (Laplacian)?", np.allclose(M, M.T), "| row sums zero?", np.allclose(M.sum(1), 0))
# Y-Delta: each node == three pairwise conductances, i.e. three ordinary crossbars
Gab = np.zeros((N, N))
for (i, j, k), g in zip(nodes, G): Gab[i, j] += g[0] * g[1] / g.sum()
print("a-b block equals Y-Delta crossbar?", np.allclose(-M[:N, N:2*N], Gab))
