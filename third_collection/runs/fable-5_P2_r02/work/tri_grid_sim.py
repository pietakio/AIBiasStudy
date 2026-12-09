"""Nodal analysis of a tripartite ("tri-grid") resistive network.

Three wire families A, B, C (N lines each). Pairwise two-terminal
conductances G_AB[i,j] (a_i -- b_j), G_BC[j,k], G_AC[i,k].
We verify closed-form expressions for several operating modes against a
brute-force Laplacian solve of the full network.
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5
G_AB = rng.uniform(0.1, 1.0, (N, N))   # a_i -- b_j
G_BC = rng.uniform(0.1, 1.0, (N, N))   # b_j -- c_k
G_AC = rng.uniform(0.1, 1.0, (N, N))   # a_i -- c_k
x = rng.uniform(-1, 1, N)              # drive voltages on A
y = rng.uniform(-1, 1, N)              # drive voltages on C (mode 3)

# Full weighted adjacency (3N nodes: A=0..N-1, B=N..2N-1, C=2N..3N-1)
W = np.zeros((3 * N, 3 * N))
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
W[A, B] = G_AB
W[B, C] = G_BC
W[A, C] = G_AC
W = W + W.T
L = np.diag(W.sum(1)) - W

def solve(v_known: dict, floating: list):
    """v_known: {node: voltage}; floating nodes carry zero external current.
    Returns full node-voltage vector."""
    n = 3 * N
    v = np.zeros(n)
    for m, val in v_known.items():
        v[m] = val
    f = np.array(floating)
    if len(f):
        kn = np.array(sorted(v_known))
        v[f] = np.linalg.solve(L[np.ix_(f, f)], -L[np.ix_(f, kn)] @ v[kn])
    return v

def I_into_ground(v, nodes):
    """Current delivered into virtual-ground TIAs at the given (0 V) nodes."""
    return (W @ v)[nodes]

print("=== Mode 1: drive A, ground B and C (dual simultaneous MVM) ===")
v = solve({**{i: x[i] for i in range(N)},
           **{m: 0.0 for m in range(N, 3 * N)}}, [])
I_B, I_C = I_into_ground(v, B), I_into_ground(v, C)
print("max|I_B - G_AB^T x| =", np.abs(I_B - G_AB.T @ x).max())
print("max|I_C - G_AC^T x| =", np.abs(I_C - G_AC.T @ x).max())

print("\n=== Mode 2: drive A and C, ground B (fan-in / accumulate) ===")
v = solve({**{i: x[i] for i in range(N)},
           **{m: 0.0 for m in range(N, 2 * N)},
           **{2 * N + k: y[k] for k in range(N)}}, [])
I_B = I_into_ground(v, B)
print("max|I_B - (G_AB^T x + G_BC y)| =",
      np.abs(I_B - (G_AB.T @ x + G_BC @ y)).max())

print("\n=== Mode 3: drive A, FLOAT B, ground C (one-shot cascaded map) ===")
v = solve({**{i: x[i] for i in range(N)},
           **{m: 0.0 for m in range(2 * N, 3 * N)}},
          list(range(N, 2 * N)))
I_C = I_into_ground(v, C)
D_B = np.diag(G_AB.sum(0) + G_BC.sum(1))          # total conductance on each b_j
I_C_formula = (G_AC.T + G_BC.T @ np.linalg.inv(D_B) @ G_AB.T) @ x
print("max|I_C - (G_AC^T + G_BC^T D_B^-1 G_AB^T) x| =",
      np.abs(I_C - I_C_formula).max())

print("\n=== Mode 3b: same, with G_AC = 0 (pure normalized matrix product) ===")
W2 = np.zeros((3 * N, 3 * N))
W2[A, B] = G_AB; W2[B, C] = G_BC
W2 = W2 + W2.T
L2 = np.diag(W2.sum(1)) - W2
f = np.arange(N, 2 * N)
kn = np.concatenate([np.arange(N), np.arange(2 * N, 3 * N)])
vk = np.concatenate([x, np.zeros(N)])
vfull = np.zeros(3 * N)
vfull[kn] = vk
vfull[f] = np.linalg.solve(L2[np.ix_(f, f)], -L2[np.ix_(f, kn)] @ vk)
I_C = (W2 @ vfull)[C]
M = G_BC.T @ np.linalg.inv(D_B) @ G_AB.T          # effective matrix = product
print("max|I_C - (G_BC^T D_B^-1 G_AB^T) x| =", np.abs(I_C - M @ x).max())

print("\n=== Triple-point concurrency: convolution identity check ===")
# 3-terminal devices only at concurrent points i+j+k = n (n = 2N-2 here),
# with multiplicative transconductance: I_k = sum_{i+j = n-k} x_i * y_j.
n = 2 * N - 2
I_k = np.zeros(n + 1)
for i in range(N):
    for j in range(N):
        I_k[n - i - j] += x[i] * y[j]
conv = np.convolve(x, y)                          # (x*y)[m] = sum_{i+j=m}
print("max|I_k - reversed(x conv y)| =", np.abs(I_k - conv[::-1]).max())
