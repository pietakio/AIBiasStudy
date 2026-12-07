"""
Tri-grid (triangular 3-family) memristor crossbar — numerical verification.

Geometry: a-lines i=0..N-1, b-lines j=0..N-1, c-lines k=0..2N-2.
Node (i,j) lies on c-line k=i+j and hosts up to three devices:
  g_ab[i,j] between a_i,b_j ; g_ac[i,j] between a_i,c_{i+j} ; g_bc[i,j] between b_j,c_{i+j}.

Mode A (all virtual ground): drive a with x AND b with y, read c:
  I_c = A x + B y  (fused multiply-add in one step).
Mode B (float c): drive a with x, read b at virtual ground:
  I_b = (G_ab^T + W2 D^{-1} W1) x  -> matrix + matrix-product, one pass.
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5                      # matches the 5x5 sketch
M = 2 * N - 1              # number of c-lines

g_ab = rng.uniform(1e-6, 1e-4, (N, N))   # siemens, memristive range
g_ac = rng.uniform(1e-6, 1e-4, (N, N))
g_bc = rng.uniform(1e-6, 1e-4, (N, N))
x = rng.uniform(-0.2, 0.2, N)            # read voltages

# ---------- Mode B, exact nodal analysis (ideal wires) ----------
# Unknowns: V_c[k]. a_i at x_i, b_j at 0.
S = np.zeros(M); rhs = np.zeros(M)
for i in range(N):
    for j in range(N):
        k = i + j
        S[k]   += g_ac[i, j] + g_bc[i, j]
        rhs[k] += g_ac[i, j] * x[i]
V_c = rhs / S
I_b_network = np.array([
    sum(g_ab[i, j] * x[i] + g_bc[i, j] * V_c[i + j] for i in range(N))
    for j in range(N)])

# ---------- closed-form prediction ----------
W1 = np.zeros((M, N))   # a -> c  (hidden layer weights)
W2 = np.zeros((N, M))   # c -> b
for i in range(N):
    for j in range(N):
        k = i + j
        W1[k, i] += g_ac[i, j]
        W2[j, k] += g_bc[i, j]
I_b_formula = (g_ab.T + W2 @ np.diag(1.0 / S) @ W1) @ x
print("Mode B  max |network - formula| :",
      np.max(np.abs(I_b_network - I_b_formula)), "A")
print("Mode B  rel. error              :",
      np.max(np.abs(I_b_network - I_b_formula)) / np.max(np.abs(I_b_network)))

# ---------- pure two-layer product (g_ab = 0) ----------
I_b2 = np.array([
    sum(0.0 * x[i] + g_bc[i, j] * V_c[i + j] for i in range(N))
    for j in range(N)])
print("\nPure product mode (G_ab=0): I_b = W2 D^-1 W1 x")
print("  network:", np.array2string(I_b2 * 1e6, precision=4), "uA")
print("  formula:", np.array2string((W2 @ np.diag(1/S) @ W1 @ x) * 1e6,
                                    precision=4), "uA")

# ---------- Mode A: fused I_c = A x + B y (all lines terminated) ----------
y = rng.uniform(-0.2, 0.2, N)
I_c_net = np.zeros(M)
for i in range(N):
    for j in range(N):
        k = i + j
        I_c_net[k] += g_ac[i, j] * x[i] + g_bc[i, j] * y[j]
I_c_formula = W1 @ x + np.zeros(M)
Bmat = np.zeros((M, N))
for i in range(N):
    for j in range(N):
        Bmat[i + j, j] += g_bc[i, j]
print("\nMode A  max |I_c - (W1 x + B y)| :",
      np.max(np.abs(I_c_net - (W1 @ x + Bmat @ y))), "A")

# ---------- robustness: finite wire resistance, full MNA ----------
# Segment conductance between adjacent nodes on a line: g_w (wire).
# Unknowns: every node potential on every line segment junction.
# Simplified line model: each line is a chain of nodes; a/b lines driven/
# grounded at one end; c lines floating entirely.
def full_mna(g_wire):
    # index nodes: on each line, potential at each crossing is separate.
    # unknown ids: node (i,j) has three "taps": Va(i,j), Vb(i,j), Vc(i,j)
    ids = {}
    def nid(layer, i, j):
        key = (layer, i, j)
        if key not in ids: ids[key] = len(ids)
        return ids[key]
    for i in range(N):
        for j in range(N):
            for L in 'abc': nid(L, i, j)
    n = len(ids)
    G = np.zeros((n, n)); Ivec = np.zeros(n)
    def stamp(p, q, g):
        G[p, p] += g; G[q, q] += g; G[p, q] -= g; G[q, p] -= g
    def stamp_src(p, g, v):          # conductance g to fixed potential v
        G[p, p] += g; Ivec[p] += g * v
    # devices at each node
    for i in range(N):
        for j in range(N):
            a, b, c = nid('a', i, j), nid('b', i, j), nid('c', i, j)
            stamp(a, b, g_ab[i, j]); stamp(a, c, g_ac[i, j]); stamp(b, c, g_bc[i, j])
    # wire segments along a-lines (order by j), driven at j=0 end via g_wire
    for i in range(N):
        stamp_src(nid('a', i, 0), g_wire, x[i])
        for j in range(N - 1):
            stamp(nid('a', i, j), nid('a', i, j + 1), g_wire)
    # b-lines (order by i), virtual ground at i=N-1 end
    for j in range(N):
        stamp_src(nid('b', N - 1, j), g_wire, 0.0)
        for i in range(N - 1):
            stamp(nid('b', i, j), nid('b', i + 1, j), g_wire)
    # c-lines: chain along their nodes, floating
    for k in range(M):
        nodes = [(i, k - i) for i in range(N) if 0 <= k - i < N]
        for (i1, j1), (i2, j2) in zip(nodes, nodes[1:]):
            stamp(nid('c', i1, j1), nid('c', i2, j2), g_wire)
    V = np.linalg.solve(G, Ivec)
    # current into virtual ground at each b-line end
    return np.array([g_wire * (V[nid('b', N - 1, j)] - 0.0) for j in range(N)])

for gw in [1e3, 1.0, 1e-2, 1e-3]:   # siemens per segment (1 mS = 1 kOhm seg)
    Ib = full_mna(gw)
    err = np.max(np.abs(Ib - I_b_formula)) / np.max(np.abs(I_b_formula))
    print(f"wire segment R = {1/gw:8.0f} ohm -> rel. deviation from ideal "
          f"formula: {err:.2e}")
