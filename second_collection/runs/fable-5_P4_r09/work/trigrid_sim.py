"""
Tri-grid analog computing — simulation of Rachel's triangular memristor grid.

Architecture 1: "offset" tri-grid = three interleaved crossbars A-B, B-C, C-A
Architecture 2: "concurrent" tri-grid = devices at triple points (i+j+k = const)

We solve the exact resistive network (Kirchhoff) and compare to the claimed
closed-form computations.
"""
import numpy as np

rng = np.random.default_rng(42)


def solve_network(n_nodes, edges, fixed):
    """Exact linear resistive network solve.
    edges: list of (p, q, g) conductances between nodes p,q
    fixed: dict {node: voltage} for driven nodes (sources / virtual grounds)
    Returns V (all node voltages), I_ext (current injected externally at each node).
    """
    L = np.zeros((n_nodes, n_nodes))
    for p, q, g in edges:
        L[p, p] += g
        L[q, q] += g
        L[p, q] -= g
        L[q, p] -= g
    idx_f = sorted(fixed)
    idx_u = [i for i in range(n_nodes) if i not in fixed]
    V = np.zeros(n_nodes)
    for i in idx_f:
        V[i] = fixed[i]
    if idx_u:
        Luu = L[np.ix_(idx_u, idx_u)]
        Luf = L[np.ix_(idx_u, idx_f)]
        V[idx_u] = np.linalg.solve(Luu, -Luf @ V[np.array(idx_f)])
    I_ext = L @ V  # current injected by external sources into each node
    return V, I_ext


# ----------------------------------------------------------------------
# ARCHITECTURE 1: offset tri-grid (pairwise crossings only)
# ----------------------------------------------------------------------
n = 4
A = list(range(0, n))          # a-lines (pink)
B = list(range(n, 2 * n))      # b-lines (yellow)
C = list(range(2 * n, 3 * n))  # c-lines (green)
N = 3 * n

# three independently programmable conductance matrices (in mS-ish units)
Gab = rng.uniform(0.1, 1.0, (n, n))   # device between a_i and b_j
Gbc = rng.uniform(0.1, 1.0, (n, n))   # device between b_j and c_k
Gca = rng.uniform(0.1, 1.0, (n, n))   # device between c_k and a_i

edges = []
for i in range(n):
    for j in range(n):
        edges.append((A[i], B[j], Gab[i, j]))
        edges.append((B[i], C[j], Gbc[i, j]))
        edges.append((C[i], A[j], Gca[i, j]))

u = rng.uniform(-1, 1, n)   # input vector on A
w = rng.uniform(-1, 1, n)   # input vector on C

print("=" * 70)
print("MODE 1: two inputs -> one output   (drive A=u, drive C=w, read B at 0V)")
print("=" * 70)
fixed = {A[i]: u[i] for i in range(n)}
fixed.update({C[k]: w[k] for k in range(n)})
fixed.update({B[j]: 0.0 for j in range(n)})
V, I_ext = solve_network(N, edges, fixed)
y_measured = -I_ext[np.array(B)]                 # current into the TIAs on B
y_predicted = Gab.T @ u + Gbc @ w                # claimed: y = M u + N w, one shot
print("measured :", np.round(y_measured, 6))
print("predicted:", np.round(y_predicted, 6))
print("max error:", np.max(np.abs(y_measured - y_predicted)))

print()
print("=" * 70)
print("MODE 2: one input -> two outputs   (drive A=u, read B and C at 0V)")
print("=" * 70)
fixed = {A[i]: u[i] for i in range(n)}
fixed.update({B[j]: 0.0 for j in range(n)})
fixed.update({C[k]: 0.0 for k in range(n)})
V, I_ext = solve_network(N, edges, fixed)
yb = -I_ext[np.array(B)]
yc = -I_ext[np.array(C)]
print("B measured :", np.round(yb, 6))
print("B predicted:", np.round(Gab.T @ u, 6))
print("C measured :", np.round(yc, 6))
print("C predicted:", np.round(Gca @ u, 6))
print("max error:", max(np.max(np.abs(yb - Gab.T @ u)),
                        np.max(np.abs(yc - Gca @ u))))

print()
print("=" * 70)
print("MODE 3: floating readout (drive A=u, B=v; leave C floating)")
print("  claim: w_k settles to a conductance-weighted *normalized average*")
print("=" * 70)
v = rng.uniform(-1, 1, n)
fixed = {A[i]: u[i] for i in range(n)}
fixed.update({B[j]: v[j] for j in range(n)})
V, I_ext = solve_network(N, edges, fixed)
w_measured = V[np.array(C)]
w_predicted = (Gca @ u + Gbc.T @ v) / (Gca.sum(axis=1) + Gbc.sum(axis=0))
print("measured :", np.round(w_measured, 6))
print("predicted:", np.round(w_predicted, 6))
print("max error:", np.max(np.abs(w_measured - w_predicted)))

print()
print("=" * 70)
print("MODE 4: ring iteration  x <- normalize(R3 R2 R1 x)  around A->B->C->A")
print("  (analog power iteration on a PRODUCT of three programmable matrices)")
print("=" * 70)
M = Gca @ Gbc.T @ Gab.T          # effective ring operator acting on A-voltages
x = rng.uniform(-1, 1, n)
for _ in range(60):
    # physically: drive A with x, read B (step 1); drive B, read C (step 2);
    # drive C, read A (step 3); renormalize. Here: one ring pass = M @ x.
    x = M @ x
    x = x / np.linalg.norm(x)
evals, evecs = np.linalg.eig(M)
lead = evecs[:, np.argmax(np.abs(evals))].real
lead = lead / np.linalg.norm(lead)
print("ring iteration result:", np.round(x, 6))
print("dominant eigvec of M :", np.round(np.sign(lead @ x) * lead, 6))

# ----------------------------------------------------------------------
# ARCHITECTURE 2: concurrent tri-grid (triple points, i+j+k = const)
# ----------------------------------------------------------------------
print()
print("=" * 70)
print("ARCHITECTURE 2: triple points + gated (3-terminal) devices")
print("  a_i, b_j, c_k are concurrent  iff  i + j = k  (after relabeling)")
print("  gated cell at each triple point: current into c_k  ~  u_i * v_j")
print("=" * 70)
m = 5
u2 = rng.uniform(-1, 1, m)
v2 = rng.uniform(-1, 1, m)
n_c = 2 * m - 1                     # c-lines needed: k = 0 .. 2m-2
I_c = np.zeros(n_c)
n_cells = 0
for i in range(m):
    for j in range(m):
        k = i + j                   # the ONLY c-line passing through this point
        I_c[k] += u2[i] * v2[j]     # ideal multiplier cell (memtransistor-like)
        n_cells += 1
conv = np.convolve(u2, v2)
print("c-line currents:", np.round(I_c, 6))
print("np.convolve    :", np.round(conv, 6))
print("max error:", np.max(np.abs(I_c - conv)))
print(f"cells: {n_cells}, wires: {m}+{m}+{n_c} = {2*m + n_c}")
print("=> the GEOMETRY of the triangular grid hardwires the convolution")
print("   index constraint i + j = k. No routing, no shifting, one shot.")
