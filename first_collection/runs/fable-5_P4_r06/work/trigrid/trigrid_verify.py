"""
Tri-grid (triangular 3-family) memristor network: full-circuit verification.

Families: a (n_a lines), b (n_b lines), c (n_c lines).
Pairwise conductance matrices:
  A: n_a x n_b  (a-b crossings)
  B: n_b x n_c  (b-c crossings)
  C: n_c x n_a  (c-a crossings)

We solve the exact nodal equations (each line = one ideal-wire node) and
compare against the closed-form predictions for each operating mode.
"""
import numpy as np

rng = np.random.default_rng(7)
n_a, n_b, n_c = 5, 5, 5

# random positive conductances (memristor states), in units of G0
A = rng.uniform(0.1, 1.0, (n_a, n_b))
B = rng.uniform(0.1, 1.0, (n_b, n_c))
C = rng.uniform(0.1, 1.0, (n_c, n_a))

def full_conductance_matrix(A, B, C):
    """Build the (n_a+n_b+n_c) nodal conductance (Laplacian) matrix."""
    n_a, n_b = A.shape
    n_c = C.shape[0]
    n = n_a + n_b + n_c
    M = np.zeros((n, n))
    ia = slice(0, n_a); ib = slice(n_a, n_a+n_b); ic = slice(n_a+n_b, n)
    M[ia, ib] = -A;        M[ib, ia] = -A.T
    M[ib, ic] = -B;        M[ic, ib] = -B.T
    M[ic, ia] = -C;        M[ia, ic] = -C.T
    np.fill_diagonal(M, 0)
    np.fill_diagonal(M, -M.sum(axis=1))   # row sums -> Laplacian diagonal
    return M

M = full_conductance_matrix(A, B, C)
ia = slice(0, n_a); ib = slice(n_a, n_a+n_b); ic = slice(n_a+n_b, n_a+n_b+n_c)

def solve_network(M, fixed_idx, fixed_V, float_idx):
    """Fix voltages on fixed_idx, let float_idx float (zero injected current).
    Returns full voltage vector and current injected at each fixed node."""
    n = M.shape[0]
    V = np.zeros(n)
    V[fixed_idx] = fixed_V
    if len(float_idx) > 0:
        Mff = M[np.ix_(float_idx, float_idx)]
        Mfd = M[np.ix_(float_idx, fixed_idx)]
        V[float_idx] = np.linalg.solve(Mff, -Mfd @ V[fixed_idx])
    I = M @ V   # current injected by sources at each node
    return V, I

Va = rng.uniform(-1, 1, n_a)
Vc = rng.uniform(-1, 1, n_c)

print("=" * 64)
print("MODE 1: drive a and c, virtual-ground b  ->  I_b = A^T Va + B Vc")
fixed = np.r_[np.arange(n_a), np.arange(n_a, n_a+n_b), np.arange(n_a+n_b, n_a+n_b+n_c)]
V, I = solve_network(M, fixed, np.r_[Va, np.zeros(n_b), Vc], np.array([], dtype=int))
I_b_measured = -I[ib]                  # current flowing INTO the b virtual grounds... sign:
I_b_measured = (A.T @ V[ia] + B @ V[ic])  # direct KCL bookkeeping
I_b_circuit  = -(M @ V)[ib] + M[ib, ib].diagonal()*0  # injected current at b has sign -I_source
# cleanest: current pulled out of node b by TIA = -(injected) = -(M V)_b
I_b_tia = -(M @ V)[ib]
pred = A.T @ Va + B @ Vc
print("max |I_b(circuit) - (A^T Va + B Vc)| =", np.max(np.abs(I_b_tia - pred)))

print("=" * 64)
print("MODE 2: drive a, virtual-ground b, FLOAT c (hidden layer)")
print("  prediction:  I_b = (A^T + B Dc^{-1} C) Va")
fixed_idx = np.r_[np.arange(n_a), np.arange(n_a, n_a+n_b)]
float_idx = np.arange(n_a+n_b, n_a+n_b+n_c)
V2, I2 = solve_network(M, fixed_idx, np.r_[Va, np.zeros(n_b)], float_idx)
I_b_tia2 = -(M @ V2)[ib]
Dc = np.diag(B.T.sum(axis=1) + C.sum(axis=1))   # row sums at c nodes
pred2 = (A.T + B @ np.linalg.inv(Dc) @ C) @ Va
print("max |I_b(circuit) - pred| =", np.max(np.abs(I_b_tia2 - pred2)))

print()
print("  Now set A -> 0 (direct a-b crossings to HRS): pure chain product")
A0 = np.full_like(A, 1e-6)              # high-resistance state, not perfect zero
M0 = full_conductance_matrix(A0, B, C)
V3, _ = solve_network(M0, fixed_idx, np.r_[Va, np.zeros(n_b)], float_idx)
I_b_tia3 = -(M0 @ V3)[ib]
pred3 = B @ np.linalg.inv(np.diag(B.T.sum(axis=1) + C.sum(axis=1))) @ C @ Va
print("max |I_b(circuit) - B Dc^-1 C Va| =", np.max(np.abs(I_b_tia3 - pred3)))
print("  (residual = HRS leakage, scales with G_HRS/G_LRS ratio)")

print("=" * 64)
print("MODE 3: drive a and c, read b OPEN-CIRCUIT (voltage mode)")
print("  prediction: V_b = Db^{-1} (A^T Va + B Vc)   <- normalized weighted mean")
fixed_idx = np.r_[np.arange(n_a), np.arange(n_a+n_b, n_a+n_b+n_c)]
float_idx = np.arange(n_a, n_a+n_b)
V4, _ = solve_network(M, fixed_idx, np.r_[Va, Vc], float_idx)
Db = np.diag(A.sum(axis=0) + B.sum(axis=1))
pred4 = np.linalg.inv(Db) @ (A.T @ Va + B @ Vc)
print("max |V_b(circuit) - pred| =", np.max(np.abs(V4[ib] - pred4)))

print("=" * 64)
print("MODE 2b: cyclic role rotation — same hardware, rotate (drive, read, hidden)")
# drive c, ground a, float b  ->  I_a = (C^T + A Db'^{-1} B^T) Vc
fixed_idx = np.r_[np.arange(n_a), np.arange(n_a+n_b, n_a+n_b+n_c)]
float_idx = np.arange(n_a, n_a+n_b)
V5, _ = solve_network(M, fixed_idx, np.r_[np.zeros(n_a), Vc], float_idx)
I_a_tia = -(M @ V5)[ia]
Dbp = np.diag(A.sum(axis=0) + B.sum(axis=1))
pred5 = (C.T + A @ np.linalg.inv(Dbp) @ B) @ Vc   # KCL at floating b: Db Vb = B Vc
print("max |I_a(circuit) - pred| =", np.max(np.abs(I_a_tia - pred5)))
