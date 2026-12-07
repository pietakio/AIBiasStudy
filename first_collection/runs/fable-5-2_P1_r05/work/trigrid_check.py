"""Sanity checks for the tri-grid (three wire families a, b, c on a triangular lattice).
Labelling follows the sketch: node R_ij sits on a_i and b_j; c_k passes through nodes with i - j = k - 2.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("a-b crossings:", N * N, "| triple points (hexagon):", len(nodes))
print("nodes per c wire:", [sum(1 for n in nodes if n[2] == k) for k in range(N)])
print("c2 passes through:", [(i, j) for i, j, k in nodes if k == 2])

# ---- 1. Linear two-terminal devices: a delta (a-b, b-c, c-a) at every triple point
A, B, C = 0, N, 2 * N                       # wire index offsets
L = np.zeros((3 * N, 3 * N))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gca = np.zeros((N, N))
for i, j, k in nodes:
    Gab[i, j], Gbc[j, k], Gca[k, i] = rng.uniform(0.1, 1, 3)
    add(A + i, B + j, Gab[i, j]); add(B + j, C + k, Gbc[j, k]); add(C + k, A + i, Gca[k, i])

x = rng.normal(size=N)
# mode 1: drive a, hold b and c at virtual ground -> two independent MVMs
V = np.concatenate([x, np.zeros(2 * N)]); I = L @ V
print("\nmode 1 (b,c grounded): I_b == -Gab^T x:", np.allclose(I[B:C], -Gab.T @ x),
      "| I_c == -Gca x:", np.allclose(I[C:], -Gca @ x))

# mode 2: drive a, ground b, FLOAT c (zero net current on each c wire)
Lcc, Lca, Lcb = L[C:, C:], L[C:, A:B], L[C:, B:C]
Vc = np.linalg.solve(Lcc, -Lca @ x)
Ib = L[B:C, A:B] @ x + L[B:C, C:] @ Vc
Dc = np.diag(Gca.sum(1) + Gbc.sum(0))        # total conductance hanging on each c wire
Geff = Gab.T + Gbc @ np.linalg.inv(Dc) @ Gca
print("mode 2 (c floating): I_b == -(Gab^T + Gbc Dc^-1 Gca) x:", np.allclose(Ib, -Geff @ x))
Wavg = np.linalg.inv(Dc) @ Gca
print("   V_c = Dc^-1 Gca x; row sums of that weight matrix (<1 => leaky weighted average):",
      np.round(Wavg.sum(1), 2))

# ---- 2. Star (one blob touching all three wires) is equivalent to a delta, node by node
Ls = np.zeros((3 * N + len(nodes),) * 2); Ld = np.zeros((3 * N, 3 * N))
def addm(M, p, q, g):
    M[p, p] += g; M[q, q] += g; M[p, q] -= g; M[q, p] -= g
for n, (i, j, k) in enumerate(nodes):
    ga, gb, gc = rng.uniform(0.1, 1, 3); s = ga + gb + gc; h = 3 * N + n
    addm(Ls, A + i, h, ga); addm(Ls, B + j, h, gb); addm(Ls, C + k, h, gc)
    addm(Ld, A + i, B + j, ga * gb / s); addm(Ld, B + j, C + k, gb * gc / s); addm(Ld, C + k, A + i, gc * ga / s)
m = 3 * N
kron = Ls[:m, :m] - Ls[:m, m:] @ np.linalg.inv(Ls[m:, m:]) @ Ls[m:, :m]
print("\nstar nodes reduce exactly to delta nodes (Y-Delta):", np.allclose(kron, Ld))

# ---- 3. Multiplying (three-terminal) nodes: c wires sum x_i*y_j along diagonals i-j = const
y = rng.normal(size=N)
Ic = np.zeros(N)
for i, j, k in nodes:
    Ic[k] += x[i] * y[j]
full = np.correlate(x, y, "full")            # lags -(N-1)..(N-1)
print("\nmultiplying nodes: I_c == cross-correlation of x,y at lags -2..2:",
      np.allclose(Ic, full[N - 1 - 2:N - 1 + 3]), "| I_c2 == x.y:", np.isclose(Ic[2], x @ y))

# gated nodes: c voltage m_k scales the a-b conductance (all weights 1) -> live-kernel convolution
mk = rng.normal(size=N); Ib = np.zeros(N)
for i, j, k in nodes:
    Ib[j] += mk[k] * x[i]
T = np.array([[mk[i - j + 2] if 0 <= i - j + 2 < N else 0 for i in range(N)] for j in range(N)])
print("gated nodes: I_b == Toeplitz(m) x (banded convolution with a live kernel):", np.allclose(Ib, T @ x))

# ---- 4. Connectivity count
print("\npairwise couplings in hexagon:", 3 * len(nodes), "| all 3 families fully crossed:", 3 * N * N,
      "| best bipartite with 15 wires:", 7 * 8, "| all-to-all:", 15 * 14 // 2)
