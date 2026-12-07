"""Numerical checks of the tri-grid claims.

Three families of lines A, B, C (N lines each). Two-terminal conductances:
  G[i, j] between A_i and B_j,  H[j, k] between B_j and C_k,  K[i, k] between A_i and C_k.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 6


def solve_network(G, H, K, fixed):
    """Nodal analysis of the tripartite resistor network.

    fixed: dict node_index -> voltage for driven nodes (others float).
    Node order: A_0..A_{N-1}, B_0..B_{N-1}, C_0..C_{N-1}.
    Returns (all node voltages, current flowing INTO the network at each node).
    """
    n = G.shape[0]
    W = np.zeros((3 * n, 3 * n))
    W[:n, n:2 * n] = G
    W[n:2 * n, 2 * n:] = H
    W[:n, 2 * n:] = K
    W = W + W.T
    L = np.diag(W.sum(1)) - W
    d = np.array(sorted(fixed))
    f = np.array([x for x in range(3 * n) if x not in fixed])
    v = np.zeros(3 * n)
    v[d] = [fixed[x] for x in d]
    if len(f):
        v[f] = np.linalg.solve(L[np.ix_(f, f)], -L[np.ix_(f, d)] @ v[d])
    return v, L @ v


G, H, K = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))
vA, vB = rng.normal(size=N), rng.normal(size=N)

# 1. Every line driven, C grounded: is it just two ordinary crossbars summed?
fixed = {i: vA[i] for i in range(N)}
fixed |= {N + j: vB[j] for j in range(N)}
fixed |= {2 * N + k: 0.0 for k in range(N)}
_, I = solve_network(G, H, K, fixed)
I_C = -I[2 * N:]  # current delivered into the grounded C lines
print("1. all driven:  max |I_C - (K^T vA + H^T vB)| =",
      np.abs(I_C - (K.T @ vA + H.T @ vB)).max())

# 2. B floating: skip term + normalised product (Schur complement / Kron reduction)
fixed = {i: vA[i] for i in range(N)} | {2 * N + k: 0.0 for k in range(N)}
_, I = solve_network(G, H, K, fixed)
I_C = -I[2 * N:]
D = np.diag(G.sum(0) + H.sum(1))
pred = (K.T + H.T @ np.linalg.inv(D) @ G.T) @ vA
print("2. B floating:  max |I_C - (K^T + H^T D^-1 G^T) vA| =", np.abs(I_C - pred).max())

# 3. Differential (complementary-pair) encoding makes the normalisation constant,
#    so a floating middle layer gives an exact signed matrix product.
g0 = h0 = 1.0
Wm = rng.uniform(-0.5, 0.5, (N, N))   # signed weights A -> B
Xm = rng.uniform(-0.5, 0.5, (N, N))   # signed weights B -> C
G2 = np.vstack([g0 + Wm, g0 - Wm])    # 2N A-lines (pairs +v, -v) x N B-lines
H2 = np.hstack([h0 + Xm, h0 - Xm])    # N B-lines x 2N C-lines (pairs k+, k-)
# generic solve with rectangular blocks
nA, nB, nC = 2 * N, N, 2 * N
Wfull = np.zeros((nA + nB + nC,) * 2)
Wfull[:nA, nA:nA + nB] = G2
Wfull[nA:nA + nB, nA + nB:] = H2
Wfull += Wfull.T
L = np.diag(Wfull.sum(1)) - Wfull
v = np.zeros(nA + nB + nC)
v[:nA] = np.concatenate([vA, -vA])
f = np.arange(nA, nA + nB)
d = np.r_[0:nA, nA + nB:nA + nB + nC]
v[f] = np.linalg.solve(L[np.ix_(f, f)], -L[np.ix_(f, d)] @ v[d])
I = -(L @ v)[nA + nB:]
I_diff = I[:N] - I[N:]
pred = 4 * Xm.T @ Wm.T @ vA / (2 * N * (g0 + h0))
print("3. differential, B floating:  max |I_diff - 2 X^T W^T vA / (N (g0+h0))| =",
      np.abs(I_diff - pred).max())

# 4. Triple points of three line families x=i, y=j, x+y=k: one C line through each
#    (i, j) crossing, namely k = i + j.  Bilinear junctions => convolution.
a, b = rng.normal(size=N), rng.normal(size=N)
I_k = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        I_k[i + j] += a[i] * b[j]          # junction current g * a_i * b_j with g = 1
print("4. triple points: %d junctions for %d+%d+%d lines (a full 3-tensor would need %d)"
      % (N * N, N, N, 2 * N - 1, N * N * (2 * N - 1)))
print("   max |I_k - convolve(a, b)| =", np.abs(I_k - np.convolve(a, b)).max())

# 5. Same grid, read on the A lines instead: cross-correlation.
c = rng.normal(size=2 * N - 1)
I_i = np.array([sum(b[j] * c[i + j] for j in range(N)) for i in range(N)])
print("5. read on A:   max |I_i - correlate(c, b)| =",
      np.abs(I_i - np.correlate(c, b, mode="valid")).max())
