"""Tri-grid sanity checks, following the sketch: a_i (red), b_j (yellow), c_k (green).
Node (i,j) = a_i ∩ b_j; the c-line through it has k = i - j + 2 (only where |i-j| <= 2 -> 19 triple nodes)."""
import numpy as np
rng = np.random.default_rng(0)
N = 5
nodes = [(i, j) for i in range(N) for j in range(N)]
triple = [(i, j) for (i, j) in nodes if abs(i - j) <= 2]
print("nodes:", len(nodes), "triple nodes:", len(triple))
for k in range(N):
    print(f"c{k} passes through", [f"R{i}{j}" for (i, j) in triple if i - j + 2 == k])

# --- 1) Passive version: 'star' of 3 memristors per triple node (2 for the corner nodes)
# Terminals: a0..a4, b0..b4, c0..c4 (15). Internal: one node per crossing (25).
T = 15; idx = {n: T + m for m, n in enumerate(nodes)}; M = T + len(nodes)
L = np.zeros((M, M))
def link(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for (i, j) in nodes:
    n = idx[(i, j)]
    link(n, i, rng.uniform(1, 10))          # to a_i
    link(n, N + j, rng.uniform(1, 10))      # to b_j
    if abs(i - j) <= 2:
        link(n, 2 * N + (i - j + 2), rng.uniform(1, 10))  # to c_k
# Kron reduction: eliminate internal nodes -> 15x15 terminal conductance matrix
A, B, C = L[:T, :T], L[:T, T:], L[T:, T:]
Y = A - B @ np.linalg.solve(C, B.T)
print("\nTerminal matrix symmetric (reciprocal)?", np.allclose(Y, Y.T))
print("Row sums zero (Laplacian)?", np.allclose(Y.sum(1), 0))
print("I(2V) == 2 I(V) (linear)?", np.allclose(Y @ (2 * np.ones(T) * np.arange(T)), 2 * Y @ (np.ones(T) * np.arange(T))))

# --- 2) Multiplicative version: each node = conductance w_ij gated by its c-line
# (1T1R / memtransistor with gate on c_k, linear region: I ~ w_ij * V_c * V_a)
W = np.ones((N, N))            # uniform weights first
x = rng.normal(size=N)         # signal on a-lines
h = rng.normal(size=N)         # 'kernel' on c-lines
def tri_mult(W, x, h):
    y = np.zeros(N)            # currents collected on b-lines (virtual ground)
    for (i, j) in triple:
        y[j] += W[i, j] * h[i - j + 2] * x[i]
    return y
y = tri_mult(W, x, h)
Toe = np.array([[h[i - j + 2] if abs(i - j) <= 2 else 0 for i in range(N)] for j in range(N)])
print("\nUniform W: b-currents == banded Toeplitz(h) @ x (a convolution)?", np.allclose(y, Toe @ x))
print("matches np.convolve(x, h[::-1]) center?", np.allclose(y, np.convolve(x, h[::-1])[2:2 + N]))
W = rng.uniform(0, 1, (N, N))
print("General W: y == (W^T ∘ Toeplitz(h)) @ x ?", np.allclose(tri_mult(W, x, h), (W.T * Toe) @ x))
