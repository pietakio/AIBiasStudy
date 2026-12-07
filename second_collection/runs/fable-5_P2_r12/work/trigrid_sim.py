"""
Tri-grid (three-wire-family) memristive array: full nodal analysis.

Geometry (from Dr. Vance's sketch):
  - a-lines i = 0..n-1   (pink in sketch)
  - b-lines j = 0..n-1   (yellow in sketch)
  - c-lines k = 0..2n-2  (green in sketch), concurrency condition k = i + j
Device model per triple junction (i, j), k = i+j (stacked wye):
  - P[i,j] : conductance a_i -- c_k
  - Q[i,j] : conductance b_j -- c_k
Solver: build the full graph Laplacian over all wire nodes, clamp driven
wires, solve for floating wires, compute terminal currents. No formula
from the analysis below is assumed -- this is a blind circuit solve.
"""
import numpy as np

rng = np.random.default_rng(42)
n = 6
nc = 2 * n - 1

def build_laplacian(P, Q):
    """Nodes: 0..n-1 = a-lines, n..2n-1 = b-lines, 2n..2n+nc-1 = c-lines."""
    N = 2 * n + nc
    L = np.zeros((N, N))
    for i in range(n):
        for j in range(n):
            k = i + j
            a, b, c = i, n + j, 2 * n + k
            for u, v, g in ((a, c, P[i, j]), (b, c, Q[i, j])):
                L[u, u] += g; L[v, v] += g
                L[u, v] -= g; L[v, u] -= g
    return L

def solve(P, Q, v_known: dict, floating: list):
    """v_known: node -> potential. Returns (potentials, currents into each
    clamped node from the network)."""
    L = build_laplacian(P, Q)
    N = L.shape[0]
    V = np.zeros(N)
    kn = sorted(v_known)
    for nd, val in v_known.items():
        V[nd] = val
    fl = sorted(floating)
    if fl:
        # L_ff V_f + L_fk V_k = 0  (no external current into floating nodes)
        V[fl] = np.linalg.solve(L[np.ix_(fl, fl)], -L[np.ix_(fl, kn)] @ V[kn])
    I = L @ V   # current flowing OUT of each node into sources; I[clamped]
    return V, I

a_nodes = list(range(n))
b_nodes = list(range(n, 2 * n))
c_nodes = list(range(2 * n, 2 * n + nc))

# ---------------------------------------------------------------- Test 1
# MODE D (diagonal readout = convolution):
#   drive a-lines with x, ground b and c, read currents on c-lines.
#   Program P column-constant: P[i,j] = h[j].  Claim: I_c = convolve(x, h).
print("=" * 64)
print("TEST 1: diagonal readout -> 1-D convolution / polynomial product")
x = rng.uniform(-1, 1, n)                     # input voltages (can be +/-)
h = rng.uniform(0.1, 1.0, n)                  # kernel as conductances (mS)
P = np.tile(h, (n, 1))                        # P[i,j] = h[j]
Q = rng.uniform(0.1, 1.0, (n, n))             # arbitrary junk on the b side
vk = {i: x[i] for i in a_nodes}
vk.update({nd: 0.0 for nd in b_nodes + c_nodes})
V, I = solve(P, Q, vk, floating=[])
I_c = np.array([-I[nd] for nd in c_nodes])    # current INTO each c-line
ref = np.convolve(x, h)
print("c-line currents :", np.round(I_c, 5))
print("convolve(x, h)  :", np.round(ref, 5))
print("max |error|     : %.3e" % np.max(np.abs(I_c - ref)))

# Same array, same weights, MODE M (ordinary crossbar matvec):
#   drive a with x, ground c, read b?  With the wye model b-currents are 0
#   when c is grounded (every Q device has 0 V across it) -- so instead the
#   conventional matvec is: drive a with x, ground b, FLOAT nothing... the
#   wye topology routes everything through c. Read matvec on c grounded:
#   I_ck = sum_{i+j=k} P_ij x_i  -> for general P this is the "diagonal-sum
#   projection" of the weighted array, verified here:
P2 = rng.uniform(0.1, 1.0, (n, n))
vk = {i: x[i] for i in a_nodes}
vk.update({nd: 0.0 for nd in b_nodes + c_nodes})
V, I = solve(P2, Q, vk, floating=[])
I_c2 = np.array([-I[nd] for nd in c_nodes])
ref2 = np.array([sum(P2[i, k - i] * x[i] for i in range(max(0, k - n + 1),
                 min(n, k + 1))) for k in range(nc)])
print("\n  general P: diagonal sums  max|err| = %.3e"
      % np.max(np.abs(I_c2 - ref2)))

# ---------------------------------------------------------------- Test 2
# MODE T (two-hop / matrix-product readout):
#   drive a with x, ground b, let c FLOAT.  Each floating c-line computes a
#   normalized weighted average of its a-inputs and redistributes it to b.
#   Claim: I_b = Q_eff^T  D^{-1}  P_eff^T  x   (a matrix *product*, passive,
#   in one read step), with D_k = total conductance hanging on c_k.
print("\n" + "=" * 64)
print("TEST 2: floating middle layer -> one-step normalized matrix product")
P = rng.uniform(0.05, 1.0, (n, n))
Q = rng.uniform(0.05, 1.0, (n, n))
vk = {i: x[i] for i in a_nodes}
vk.update({nd: 0.0 for nd in b_nodes})
V, I = solve(P, Q, vk, floating=c_nodes)
I_b = np.array([-I[nd] for nd in b_nodes])

# analytic prediction
Pe = np.zeros((n, nc)); Qe = np.zeros((n, nc))
for i in range(n):
    for j in range(n):
        Pe[i, i + j] += P[i, j]; Qe[j, i + j] += Q[i, j]
D = Pe.sum(axis=0) + Qe.sum(axis=0)
pred = Qe @ np.diag(1.0 / D) @ Pe.T @ x
print("b-line currents :", np.round(I_b, 5))
print("Q D^-1 P^T x    :", np.round(pred, 5))
print("max |error|     : %.3e" % np.max(np.abs(I_b - pred)))

# Sanity: the effective operator is genuinely a 2-hop product, i.e. NOT
# realizable as the single-crossbar sum P+Q would suggest; show the
# effective matrix explicitly.
E = np.zeros((n, n))
for col in range(n):
    e = np.zeros(n); e[col] = 1.0
    vk = {i: e[i] for i in a_nodes}; vk.update({nd: 0.0 for nd in b_nodes})
    _, Ii = solve(P, Q, vk, floating=c_nodes)
    E[:, col] = [-Ii[nd] for nd in b_nodes]
print("\nEffective operator rank:", np.linalg.matrix_rank(E),
      " (full), factorized through", nc, "c-lines")

# ---------------------------------------------------------------- Test 3
# Sneak paths: compare worst-case read disturb, tri-grid vs classic crossbar,
# reading one device with all other lines floating (worst case, no selectors).
print("\n" + "=" * 64)
print("TEST 3: sneak-path severity (read G[0,0], all unselected floating)")
G = np.full((n, n), 0.5); G[0, 0] = 0.05     # LRS sea, one HRS target
# classic crossbar: bipartite a-b, device G[i,j]
Nc = 2 * n
Lx = np.zeros((Nc, Nc))
for i in range(n):
    for j in range(n):
        g = G[i, j]
        Lx[i, i] += g; Lx[n + j, n + j] += g
        Lx[i, n + j] -= g; Lx[n + j, i] -= g
kn = [0, n]; fl = [m for m in range(Nc) if m not in kn]
Vv = np.zeros(Nc); Vv[0] = 1.0
Vv[fl] = np.linalg.solve(Lx[np.ix_(fl, fl)], -Lx[np.ix_(fl, kn)] @ Vv[kn])
I_read_xbar = (Lx @ Vv)[0]
# tri-grid: read the series pair P[0,0]-Q[0,0] between a_0 and b_0
P = np.full((n, n), 1.0); Q = np.full((n, n), 1.0)
P[0, 0] = Q[0, 0] = 0.1   # series 0.05 target
vk = {0: 1.0, n: 0.0}
fl = [m for m in range(2 * n + nc) if m not in vk]
V, I = solve(P, Q, vk, floating=fl)
I_read_tri = I[0]
print("ideal target current      : 0.05")
print("classic crossbar reads    : %.4f  (%.1fx too high)"
      % (I_read_xbar, I_read_xbar / 0.05))
print("tri-grid reads            : %.4f  (%.1fx too high)"
      % (I_read_tri, I_read_tri / 0.05))
