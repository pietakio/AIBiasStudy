"""
Tri-grid (tripartite) resistive network: what does it compute?

Three wire families a, b, c with N wires each.
Conductance matrices (all nonnegative, as physical resistors):
  G_ab[i,j] : between wire a_i and b_j
  G_bc[j,k] : between wire b_j and c_k
  G_ac[i,k] : between wire a_i and c_k

We solve the exact Kirchhoff equations (full Laplacian) and compare
against closed-form predictions for different operating modes.
"""
import numpy as np

rng = np.random.default_rng(42)
N = 5

G_ab = rng.uniform(0.1, 1.0, (N, N))
G_bc = rng.uniform(0.1, 1.0, (N, N))
G_ac = rng.uniform(0.1, 1.0, (N, N))

def full_laplacian(G_ab, G_bc, G_ac):
    """Block Laplacian of the tripartite network, node order [a; b; c]."""
    Na, Nb = G_ab.shape
    Nc = G_bc.shape[1]
    D_a = np.diag(G_ab.sum(axis=1) + G_ac.sum(axis=1))
    D_b = np.diag(G_ab.sum(axis=0) + G_bc.sum(axis=1))
    D_c = np.diag(G_bc.sum(axis=0) + G_ac.sum(axis=0))
    L = np.block([
        [D_a,      -G_ab,     -G_ac],
        [-G_ab.T,   D_b,      -G_bc],
        [-G_ac.T,  -G_bc.T,    D_c ],
    ])
    return L

L = full_laplacian(G_ab, G_bc, G_ac)

def solve_mixed(L, fixed_idx, fixed_V, float_idx):
    """Fix voltages on some nodes, zero injected current on floating nodes.
    Returns (V_all, I_into_fixed_nodes)."""
    n = L.shape[0]
    V = np.zeros(n)
    V[fixed_idx] = fixed_V
    if len(float_idx) > 0:
        Lff = L[np.ix_(float_idx, float_idx)]
        Lfs = L[np.ix_(float_idx, fixed_idx)]
        V[float_idx] = np.linalg.solve(Lff, -Lfs @ fixed_V)
    I = L @ V          # current injected at each node by external sources
    return V, I

ia = np.arange(0, N)        # a nodes
ib = np.arange(N, 2*N)      # b nodes
ic = np.arange(2*N, 3*N)    # c nodes

x = rng.uniform(-1, 1, N)   # input on a-wires
z = rng.uniform(-1, 1, N)   # input on c-wires

print("="*70)
print("MODE A: drive a and c, hold b at virtual ground  -> read I_b")
print("Prediction: current *out of* b into ground = G_ab^T x + G_bc z")
fixed = np.concatenate([ia, ib, ic])
Vfix  = np.concatenate([x, np.zeros(N), z])
V, I = solve_mixed(L, fixed, Vfix, np.array([], dtype=int))
I_b_measured = -I[ib]                    # current flowing out of the grounded b wires
I_b_predicted = G_ab.T @ x + G_bc @ z
print("measured :", np.round(I_b_measured, 6))
print("predicted:", np.round(I_b_predicted, 6))
print("max |err| =", np.max(np.abs(I_b_measured - I_b_predicted)))

print()
print("="*70)
print("MODE B: drive a, LET b FLOAT, hold c at virtual ground -> read I_c")
print("Prediction: I_c = ( G_ac^T + G_bc^T D_b^{-1} G_ab^T ) x")
print("i.e. direct term + a *normalized matrix product* via the floating layer")
fixed = np.concatenate([ia, ic])
Vfix  = np.concatenate([x, np.zeros(N)])
V, I = solve_mixed(L, fixed, Vfix, ib)
I_c_measured = -I[ic]
D_b = np.diag(G_ab.sum(axis=0) + G_bc.sum(axis=1))
M_eff = G_ac.T + G_bc.T @ np.linalg.inv(D_b) @ G_ab.T
I_c_predicted = M_eff @ x
print("measured :", np.round(I_c_measured, 6))
print("predicted:", np.round(I_c_predicted, 6))
print("max |err| =", np.max(np.abs(I_c_measured - I_c_predicted)))
print()
print("Floating-layer voltages V_b (the 'hidden layer' computing itself):")
print(np.round(V[ib], 4))
print("check V_b = D_b^{-1} G_ab^T x :", np.round(np.linalg.inv(D_b) @ G_ab.T @ x, 4))

print()
print("="*70)
print("MODE C: triangular-lattice geometry => third index is the anti-diagonal")
print("Set junction conductance to depend ONLY on which c-line passes through")
print("the (a_i, b_j) crossing: G_ab[i,j] = g[i+j]  ->  Hankel matrix")
print("Hankel matvec = correlation/convolution, weight-sharing BY GEOMETRY")
g = rng.uniform(0.1, 1.0, 2*N - 1)      # one weight per c-line
G_hankel = np.array([[g[i + j] for j in range(N)] for i in range(N)])
y = G_hankel.T @ x
# compare to explicit correlation sum: y[j] = sum_i g[i+j] x[i]
y_corr = np.array([sum(g[i + j] * x[i] for i in range(N)) for j in range(N)])
print("Hankel matvec  :", np.round(y, 6))
print("correlation sum:", np.round(y_corr, 6))
print("max |err| =", np.max(np.abs(y - y_corr)))
