"""
Tri-grid (triangular / 3-rail) memristor crossbar -- nodal analysis simulation.
Three wire families: a_i (inputs), b_j (horizontal), c_k with k = i+j (diagonals).
Every junction (i,j) is a triple point; devices connect pairs of rails there:
  G_ab[i,j] : a_i -- b_j      (the "classic" crossbar layer)
  G_ac[i,j] : a_i -- c_{i+j}  (the new diagonal layer)
  G_bc[i,j] : b_j -- c_{i+j}
"""
import numpy as np
rng = np.random.default_rng(42)
N = 5                 # a-lines and b-lines
M = 2*N - 1           # c-lines needed to cover all diagonals k = 0..8

def solve_network(edges, fixed):
    """edges: list of (node1, node2, g). fixed: {node: voltage}.
       Returns (free-node voltages, current INTO each fixed node)."""
    nodes = sorted({n for e in edges for n in e[:2]})
    idx = {n: t for t, n in enumerate(nodes)}
    G = np.zeros((len(nodes), len(nodes)))
    for n1, n2, g in edges:
        a, b = idx[n1], idx[n2]
        G[a, a] += g; G[b, b] += g; G[a, b] -= g; G[b, a] -= g
    free = [n for n in nodes if n not in fixed]
    fi = [idx[n] for n in free]; xi = [idx[n] for n in fixed]
    vfix = np.array([fixed[n] for n in fixed])
    if fi:
        vfree = np.linalg.solve(G[np.ix_(fi, fi)], -G[np.ix_(fi, xi)] @ vfix)
    else:
        vfree = np.array([])
    v = np.zeros(len(nodes)); v[xi] = vfix
    if fi: v[fi] = vfree
    I_into_fixed = {n: -(G @ v)[idx[n]] for n in fixed}   # current delivered INTO node
    return dict(zip(free, vfree)), I_into_fixed

# ---------- programmed conductances ----------
h    = np.array([1.0, 2.0, 3.0, 2.0, 1.0])   # kernel, stored along c-devices: G_ac[i,j] = h[j]
G_ab = rng.uniform(0.2, 1.0, (N, N))          # arbitrary matrix A  (a -> b)
G_bc = rng.uniform(0.2, 1.0, (N, N))          # arbitrary (banded) matrix  (b -> c)
u    = rng.uniform(-1, 1, N)                  # live input on a-rails
w    = rng.uniform(-1, 1, M)                  # second live input on c-rails

def all_edges(include_ac=True, include_ab=True, include_bc=True):
    E = []
    for i in range(N):
        for j in range(N):
            k = i + j
            if include_ac: E.append((('a', i), ('c', k), h[j]))
            if include_ab: E.append((('a', i), ('b', j), G_ab[i, j]))
            if include_bc: E.append((('b', j), ('c', k), G_bc[i, j]))
    return E

# ===== DEMO 1: one-shot convolution on the diagonal rails ====================
# Drive a-rails with u, hold b and c at virtual ground, read currents on c.
fixed = {('a', i): u[i] for i in range(N)}
fixed |= {('b', j): 0.0 for j in range(N)} | {('c', k): 0.0 for k in range(M)}
_, I = solve_network(all_edges(), fixed)
I_c = np.array([I[('c', k)] for k in range(M)])
print("DEMO 1 - convolution read out on c-rails (b grounded, G_ab/G_bc present!)")
print("  measured I_c :", np.round(I_c, 4))
print("  np.convolve  :", np.round(np.convolve(u, h), 4))
print("  max error    :", np.max(np.abs(I_c - np.convolve(u, h))))

# ===== DEMO 2: fused two-operand MAC  I_b = A^T u + C w ======================
# Drive a-rails with u AND c-rails with w simultaneously; sense b at virtual gnd.
fixed = {('a', i): u[i] for i in range(N)}
fixed |= {('c', k): w[k] for k in range(M)} | {('b', j): 0.0 for j in range(N)}
_, I = solve_network(all_edges(), fixed)
I_b = np.array([I[('b', j)] for j in range(N)])
C = np.zeros((N, M))                       # C[j,k] = G_bc at the unique node (i=k-j, j)
for i in range(N):
    for j in range(N): C[j, i + j] = G_bc[i, j]
expected = G_ab.T @ u + C @ w
print("\nDEMO 2 - fused MAC on b-rails:  I_b = A^T u + C w  (one shot, one array)")
print("  measured :", np.round(I_b, 4))
print("  expected :", np.round(expected, 4))
print("  max error:", np.max(np.abs(I_b - expected)))

# ===== DEMO 3: float the b-rails -> physical 2-layer network =================
# Drive a, ground c, let b FLOAT. b-rails become analog hidden units with
# built-in divisive normalization: v_b = (A^T u)/(rowsum), I_c = B^T v_b.
fixed = {('a', i): u[i] for i in range(N)} | {('c', k): 0.0 for k in range(M)}
vfree, I = solve_network(all_edges(include_ac=False), fixed)
v_b = np.array([vfree[('b', j)] for j in range(N)])
D = G_ab.sum(axis=0) + G_bc.sum(axis=0)    # total conductance hanging on each b_j
v_b_pred = (G_ab.T @ u) / D
I_c3 = np.array([I[('c', k)] for k in range(M)])
I_c3_pred = C.T @ v_b_pred
print("\nDEMO 3 - floating b-rails = one-shot 2-layer net with divisive normalization")
print("  v_b measured  :", np.round(v_b, 4))
print("  v_b predicted :", np.round(v_b_pred, 4), "   (A^T u / total-conductance)")
print("  I_c max error vs  C^T @ diag(1/D) @ A^T u :", np.max(np.abs(I_c3 - I_c3_pred)))
