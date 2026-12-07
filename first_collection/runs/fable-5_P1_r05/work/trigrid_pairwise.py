"""
Tri-grid reading #1: three wire families a, b, c; memristors at pairwise crossings.
  A[i,j] : conductance between a_i and b_j
  B[j,k] : conductance between b_j and c_k
  C[i,k] : conductance between a_i and c_k  (direct a-c "skip" crossings)

Operating regime: drive the a-lines with voltages u, hold the c-lines at
virtual ground (read currents I_c), let the b-lines FLOAT.

Claim (derived by KCL at each floating b_j):
  v_b = D^{-1} A^T u,   D = diag(A^T 1_m + B 1_p)
  I_c = (B^T D^{-1} A^T + C^T) u
i.e. the passive network computes a NORMALIZED TWO-LAYER MATRIX PRODUCT
plus a skip connection, in a single step, with no amplifiers.

We verify by brute-force nodal analysis of the full resistor network.
"""
import numpy as np

rng = np.random.default_rng(7)
m, n, p = 5, 4, 6          # a-lines, b-lines, c-lines

A = rng.uniform(0.1, 1.0, (m, n))     # a-b conductances (siemens)
B = rng.uniform(0.1, 1.0, (n, p))     # b-c conductances
C = rng.uniform(0.0, 0.3, (m, p))     # a-c skip conductances

u = rng.uniform(-1, 1, m)             # input voltages on a-lines

# ---------- brute force: full nodal analysis ----------
# nodes: a_0..a_{m-1}, b_0..b_{n-1}, c_0..c_{p-1}
N = m + n + p
G = np.zeros((N, N))
def add(i, j, g):
    G[i, i] += g; G[j, j] += g
    G[i, j] -= g; G[j, i] -= g
for i in range(m):
    for j in range(n):
        add(i, m + j, A[i, j])
for j in range(n):
    for k in range(p):
        add(m + j, m + n + k, B[j, k])
for i in range(m):
    for k in range(p):
        add(i, m + n + k, C[i, k])

# known voltages: a-nodes = u, c-nodes = 0; unknown: b-nodes
known = list(range(m)) + list(range(m + n, N))
unknown = list(range(m, m + n))
Vk = np.concatenate([u, np.zeros(p)])
# KCL at unknown nodes: G_uu v_b + G_uk Vk = 0
v_b = np.linalg.solve(G[np.ix_(unknown, unknown)], -G[np.ix_(unknown, known)] @ Vk)

# currents flowing INTO the virtual-ground c-nodes
V = np.zeros(N); V[known] = Vk; V[unknown] = v_b
I_c = np.array([sum(B[j, k] * V[m + j] for j in range(n)) +
                sum(C[i, k] * V[i] for i in range(m)) for k in range(p)])

# ---------- closed-form prediction ----------
D = np.diag(A.sum(axis=0) + B.sum(axis=1))
v_b_pred = np.linalg.solve(D, A.T @ u)
M = B.T @ np.linalg.inv(D) @ A.T + C.T
I_c_pred = M @ u

print("floating b-line voltages (nodal analysis):", np.round(v_b, 5))
print("floating b-line voltages (formula):       ", np.round(v_b_pred, 5))
print("output currents I_c (nodal analysis):", np.round(I_c, 5))
print("output currents I_c (formula):       ", np.round(I_c_pred, 5))
print("max |error|:", np.max(np.abs(I_c - I_c_pred)))

# ---------- rank property ----------
M_noskip = B.T @ np.linalg.inv(D) @ A.T
print("\nWithout skip layer C: effective matrix is %dx%d but rank = %d (= #b-lines = %d)"
      % (p, m, np.linalg.matrix_rank(M_noskip), n))

# ---------- built-in divisive normalization ----------
# with all inputs u_i = 1, each floating b_j reports a *ratio* of stored weights:
v_norm = np.linalg.solve(D, A.T @ np.ones(m))
print("\nWith u = 1: v_b[j] = sum_i A_ij / (sum_i A_ij + sum_k B_jk)  (stored-weight ratio)")
print("  measured:", np.round(v_norm, 5))
print("  ratio:   ", np.round(A.sum(axis=0) / (A.sum(axis=0) + B.sum(axis=1)), 5))
