"""Verification of operating modes of a tripartite (triangular) memristor grid.

Topology A: three line families a, b, c (N lines each); every pair of families
crosses with a memristive conductance:
    A[i,j] : a_i -- b_j      B[k,j] : c_k -- b_j      C[i,k] : a_i -- c_k

We build the exact network Laplacian and compare the solved port currents
against the closed-form expressions derived for each operating mode.
Sign convention: I_meas at a sensed node = total device current flowing INTO
that node from the network (what a transimpedance amp at virtual ground sinks).
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5
A = rng.uniform(0.05, 1.0, (N, N))   # a-b conductances (S)
B = rng.uniform(0.05, 1.0, (N, N))   # c-b conductances
C = rng.uniform(0.05, 1.0, (N, N))   # a-c conductances
Va = rng.uniform(-1.0, 1.0, N)
Vc = rng.uniform(-1.0, 1.0, N)

# ---- exact graph Laplacian: nodes [a_0..a_4 | b_0..b_4 | c_0..c_4] ----------
n = 3 * N
L = np.zeros((n, n))
def add_edge(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i in range(N):
    for j in range(N):
        add_edge(i, N + j, A[i, j])
for k in range(N):
    for j in range(N):
        add_edge(2 * N + k, N + j, B[k, j])
for i in range(N):
    for k in range(N):
        add_edge(i, 2 * N + k, C[i, k])

a_idx = slice(0, N); b_idx = slice(N, 2 * N); c_idx = slice(2 * N, 3 * N)

def device_current_into(nodes_slice, V):
    """Device current flowing into each node of the slice = -(L V) there
    (external source injects (L V); network delivers the negative)."""
    return -(L @ V)[nodes_slice]

print("=" * 72)
# ---- Mode 1: drive a; b and c at virtual ground -----------------------------
V = np.concatenate([Va, np.zeros(N), np.zeros(N)])
Ib = device_current_into(b_idx, V)
Ic = device_current_into(c_idx, V)
e1b = np.max(np.abs(Ib - A.T @ Va))
e1c = np.max(np.abs(Ic - C.T @ Va))
print(f"Mode 1  (dual MVM)        max|Ib - A^T Va| = {e1b:.3e}")
print(f"                          max|Ic - C^T Va| = {e1c:.3e}")

# ---- Mode 2: drive a and c; b at virtual ground -----------------------------
V = np.concatenate([Va, np.zeros(N), Vc])
Ib = device_current_into(b_idx, V)
e2 = np.max(np.abs(Ib - (A.T @ Va + B.T @ Vc)))
print(f"Mode 2  (fused MVM)       max|Ib - (A^T Va + B^T Vc)| = {e2:.3e}")

# ---- Mode 3: drive a; b at virtual ground; c floating -----------------------
# Solve exactly: KCL on floating c-nodes: L_cc Vc + L_ca Va + L_cb*0 = 0
Lcc = L[c_idx, c_idx.start:c_idx.stop][:, :]  # careful slicing below instead
Lm = L  # full matrix
Lcc = Lm[2*N:3*N, 2*N:3*N]
Lca = Lm[2*N:3*N, 0:N]
Vc_float = np.linalg.solve(Lcc, -Lca @ Va)
V = np.concatenate([Va, np.zeros(N), Vc_float])
Ib_exact = device_current_into(b_idx, V)

# Closed form: Ib = (A^T + B^T D^{-1} C^T) Va,  D_k = sum_i C[i,k] + sum_j B[k,j]
D = np.diag(C.sum(axis=0) + B.sum(axis=1))
M_eff = A.T + B.T @ np.linalg.inv(D) @ C.T
e3 = np.max(np.abs(Ib_exact - M_eff @ Va))
print(f"Mode 3  (two-hop product) max|Ib - (A^T + B^T D^-1 C^T) Va| = {e3:.3e}")

# Show that the two-hop term is a substantial, distinct contribution
direct = A.T @ Va
twohop = B.T @ np.linalg.inv(D) @ C.T @ Va
print(f"\n  ||direct term A^T Va||          = {np.linalg.norm(direct):.4f}")
print(f"  ||two-hop term B^T D^-1 C^T Va|| = {np.linalg.norm(twohop):.4f}")
print(f"  D^-1 C^T row sums (stochastic-like averaging op): "
      f"{(np.linalg.inv(D) @ C.T).sum(axis=1).round(3)}")

print("=" * 72)
# ---- Topology B sketch: triple junctions, i+j+k = S, wye of 3 resistors -----
# Each junction (i,j) on line c_{S-i-j} is a wye: arms ga, gb, gc to lines
# a_i, b_j, c_{S-i-j}. Drive a with x, hold b and c at virtual ground.
# Internal node voltage: v = ga*x_i / (ga+gb+gc); current into c_k is the
# sum over its anti-diagonal i+j = S-k  ->  convolution-structured readout.
S = 2 * (N - 1)  # k = S - i - j stays in range if we use k mod/clip; use full range
ga = rng.uniform(0.05, 1.0, (N, N))
gb = rng.uniform(0.05, 1.0, (N, N))
gc = rng.uniform(0.05, 1.0, (N, N))
x = rng.uniform(-1.0, 1.0, N)
K = 2 * N - 1  # number of c-lines needed: k = 0..2N-2
Ic = np.zeros(K)
for i in range(N):
    for j in range(N):
        k = (N - 1 - i) + (N - 1 - j)  # anti-diagonal index, 0..2N-2
        v_int = ga[i, j] * x[i] / (ga[i, j] + gb[i, j] + gc[i, j])
        Ic[k] += gc[i, j] * v_int
# If weights are separable w_ij = u_i * v_j, this is a correlation of (u*x) with v
w = ga * gc / (ga + gb + gc)
Ic_check = np.zeros(K)
for i in range(N):
    for j in range(N):
        Ic_check[(N-1-i) + (N-1-j)] += w[i, j] * x[i]
print("Topology B: c-line currents are anti-diagonal (convolution-structured)")
print(f"  sums of w_ij x_i : max err vs direct network calc = "
      f"{np.max(np.abs(Ic - Ic_check)):.3e}")
print(f"  I_c = {Ic.round(4)}")
