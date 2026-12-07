"""Tri-grid (triangular memristor lattice) — verification of operating modes.

Geometry: node (i,k) with i,k in 0..N-1 lies on a-line i, c-line k, b-line j=i+k.
Each node carries a delta of three conductances: g_ab, g_bc, g_ca.
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5                    # a-lines and c-lines
NB = 2 * N - 1           # b-lines needed to cover all nodes (full convolution length!)

# programmable conductances, one triple per node (i,k)
g_ab = rng.uniform(0.1, 1.0, (N, N))
g_bc = rng.uniform(0.1, 1.0, (N, N))
g_ca = rng.uniform(0.1, 1.0, (N, N))

# --- effective coupling matrices (each pair of lines crosses exactly once) ---
M_ba = np.zeros((NB, N))   # a -> b
M_bc = np.zeros((NB, N))   # c -> b
M_ca = np.zeros((N, N))    # a -> c   (rows k, cols i)
for i in range(N):
    for k in range(N):
        j = i + k
        M_ba[j, i] += g_ab[i, k]
        M_bc[j, k] += g_bc[i, k]
        M_ca[k, i] += g_ca[i, k]

# --- brute-force circuit solver: full graph Laplacian over line-nodes ---
# circuit nodes: a: 0..N-1, b: N..N+NB-1, c: N+NB..N+NB+N-1
na, nb, nc = N, NB, N
ntot = na + nb + nc
A_idx = lambda i: i
B_idx = lambda j: na + j
C_idx = lambda k: na + nb + k

L = np.zeros((ntot, ntot))
def add_cond(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g

for i in range(N):
    for k in range(N):
        j = i + k
        add_cond(A_idx(i), B_idx(j), g_ab[i, k])
        add_cond(B_idx(j), C_idx(k), g_bc[i, k])
        add_cond(C_idx(k), A_idx(i), g_ca[i, k])

def solve(known_V: dict):
    """known_V: {node_index: voltage}. Floating nodes satisfy KCL=0.
    Returns full voltage vector and net current delivered INTO each node by network."""
    V = np.zeros(ntot)
    known = sorted(known_V)
    free = [n for n in range(ntot) if n not in known_V]
    for n, v in known_V.items():
        V[n] = v
    if free:
        Lff = L[np.ix_(free, free)]
        rhs = -L[np.ix_(free, known)] @ np.array([known_V[n] for n in known])
        V[free] = np.linalg.solve(Lff, rhs)
    I_into = -(L @ V)   # current the external source/TIA must absorb at each node
    return V, I_into

Va = rng.uniform(-1, 1, N)
Vc = rng.uniform(-1, 1, N)

# ================= DEMO 1: fused multiply-add  I_b = A@Va + C@Vc ============
known = {A_idx(i): Va[i] for i in range(N)}
known |= {B_idx(j): 0.0 for j in range(NB)}
known |= {C_idx(k): Vc[k] for k in range(N)}
V, I = solve(known)
Ib_circuit = I[na:na+nb]
Ib_formula = M_ba @ Va + M_bc @ Vc
print("DEMO 1  fused multiply-add, I_b = M_ba@Va + M_bc@Vc")
print("  max |circuit - formula| =", np.max(np.abs(Ib_circuit - Ib_formula)))

# ========== DEMO 2: floating c-layer -> one-shot matrix product =============
known = {A_idx(i): Va[i] for i in range(N)}
known |= {B_idx(j): 0.0 for j in range(NB)}        # c floats!
V, I = solve(known)
Ib_circuit = I[na:na+nb]

D = np.diag(M_ca.sum(axis=1) + M_bc.sum(axis=0))   # total conductance per c-line
M_eff = M_ba + M_bc @ np.linalg.inv(D) @ M_ca
Ib_formula = M_eff @ Va
print("\nDEMO 2  floating hidden layer, I_b = (M_ba + M_bc D^-1 M_ca) @ Va")
print("  max |circuit - formula| =", np.max(np.abs(Ib_circuit - Ib_formula)))
print("  settled c-line voltages:", np.round(V[na+nb:], 4))

# ===== DEMO 3: gated nodes (3-terminal) -> true analog convolution ==========
# node current a_i -> b_j modulated by the c-line through that node:
#   I(i->j) = f(Vc[k]) * Va[i]   with  k = j - i   (the lattice constraint!)
f = lambda v: np.tanh(v) + 1.2          # any transconductance curve
x = rng.uniform(-1, 1, N)               # live operand 1 on a-lines
h = rng.uniform(-1, 1, N)               # live operand 2 on c-lines
Ib = np.zeros(NB)
for i in range(N):
    for k in range(N):
        Ib[i + k] += f(h[k]) * x[i]
ref = np.convolve(x, f(h))              # numpy full convolution, length 2N-1
print("\nDEMO 3  gated tri-grid vs np.convolve(x, f(h))")
print("  max |lattice - convolve| =", np.max(np.abs(Ib - ref)))
print("  output length:", NB, "(= 2N-1, full convolution — the b-line count!)")
