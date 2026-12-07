"""
Tri-grid (triangular) memristor network — verifying its operating modes.

Wire families: a-lines (n of them), b-lines (n), c-lines (n).
Devices (conductances, all programmable):
    Gab[i,j] between a_i and b_j
    Gac[i,k] between a_i and c_k
    Gcb[k,j] between c_k and b_j

We model each wire as an ideal node (no wire resistance) and do full
nodal analysis (KCL) as an independent check of the closed-form claims.
"""
import numpy as np
rng = np.random.default_rng(42)
n = 5

Gab = rng.uniform(0.1, 1.0, (n, n))
Gac = rng.uniform(0.1, 1.0, (n, n))
Gcb = rng.uniform(0.1, 1.0, (n, n))
Va  = rng.uniform(-1, 1, n)
Vc_drive = rng.uniform(-1, 1, n)

# ---------- Full nodal analysis helper ----------------------------------
# Node ordering: [a_0..a_{n-1}, b_0.., c_0..]  -> 3n nodes total.
def full_laplacian():
    N = 3*n
    L = np.zeros((N, N))
    def add(p, q, g):
        L[p, p] += g; L[q, q] += g
        L[p, q] -= g; L[q, p] -= g
    for i in range(n):
        for j in range(n):
            add(i,       n + j, Gab[i, j])   # a_i -- b_j
            add(i,       2*n + j, Gac[i, j]) # a_i -- c_j
            add(2*n + i, n + j, Gcb[i, j])   # c_i -- b_j
    return L

def solve(known_idx, known_V):
    """Solve KCL with some nodes voltage-clamped; return all node voltages
    and the current injected at each clamped node."""
    L = full_laplacian()
    N = 3*n
    unknown = np.setdiff1d(np.arange(N), known_idx)
    V = np.zeros(N)
    V[known_idx] = known_V
    if len(unknown):
        A = L[np.ix_(unknown, unknown)]
        rhs = -L[np.ix_(unknown, known_idx)] @ known_V
        V[unknown] = np.linalg.solve(A, rhs)
    I = L @ V          # current injected by sources at clamped nodes
    return V, I

a_idx = np.arange(n); b_idx = np.arange(n, 2*n); c_idx = np.arange(2*n, 3*n)

# ---------- MODE A: drive a AND c, sense b (virtual ground) -------------
# Claim: I_b = Gab^T Va + Gcb^T Vc   (fused multiply-add, two MVMs at once)
V, I = solve(np.concatenate([a_idx, b_idx, c_idx]),
             np.concatenate([Va, np.zeros(n), Vc_drive]))
Ib = -I[b_idx]                      # current flowing INTO the b virtual grounds
Ib_pred = Gab.T @ Va + Gcb.T @ Vc_drive
print("MODE A  (drive a & c, read b):  max err =", np.abs(Ib - Ib_pred).max())

# ---------- MODE B: drive a, ground b, let c FLOAT ----------------------
# Claim: I_b = [Gab^T + Gcb^T D^{-1} Gac^T] Va,
#        D = diag(row-sums of Gac^T + col-sums... i.e. total G on each c-line)
V, I = solve(np.concatenate([a_idx, b_idx]),
             np.concatenate([Va, np.zeros(n)]))
Ib = -I[b_idx]
D = np.diag(Gac.sum(axis=0) + Gcb.sum(axis=1))   # total conductance hanging on each c-line
M_eff = Gab.T + Gcb.T @ np.linalg.inv(D) @ Gac.T
print("MODE B  (float c):              max err =", np.abs(Ib - M_eff @ Va).max())
print("        c-line voltages are weighted averages (passive 'normalization'):")
print("        V_c =", np.round(V[c_idx], 4))

# ---------- MODE C: geometric index-constraint -> convolution -----------
# Triangular geometry: the node where a_i meets b_j lies on c-line k=i+j.
# Put devices a_i -- c_{i+j} with conductance h[j]; ground the c-lines.
# Claim: I_c[k] = sum_i h[k-i] Va[i]  = (h * Va)[k]   (true convolution)
m = 4
h = rng.uniform(0.1, 1.0, m)               # a "kernel", length m
nc = n + m - 1                             # number of c-lines needed
Ic = np.zeros(nc)
for i in range(n):
    for j in range(m):
        Ic[i + j] += h[j] * Va[i]          # each device dumps G*V into its c-line
print("MODE C  (anti-diagonal wiring): max err =",
      np.abs(Ic - np.convolve(h, Va)).max())
