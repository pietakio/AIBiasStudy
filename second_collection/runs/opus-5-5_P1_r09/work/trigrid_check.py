"""Quick numerical checks for a three-family ("tri-grid") crossbar.

Geometry: three wire families A (index i), B (index j), C (index k).
In a triangular grid where all three wires meet at every node, the node
at A_i x B_j sits on C_{i+j}. So each node is labelled (i, j, i+j).
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
K = 2 * N - 1  # number of C wires needed to cover all i+j


def solve_network(G_edges, n_nodes, fixed):
    """Nodal analysis. G_edges: list of (a, b, g). fixed: {node: voltage}.
    Returns all node voltages and the current injected into each fixed node."""
    L = np.zeros((n_nodes, n_nodes))
    for a, b, g in G_edges:
        L[a, a] += g; L[b, b] += g
        L[a, b] -= g; L[b, a] -= g
    free = [n for n in range(n_nodes) if n not in fixed]
    fix = list(fixed)
    v = np.zeros(n_nodes)
    v[fix] = [fixed[n] for n in fix]
    if free:
        v[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fix)] @ v[fix])
    I = L @ v
    return v, I


# --- Check 1: passive resistive tri-grid, each node = Y-junction of 3 memristors
# Nodes: A wires 0..N-1, B wires N..2N-1, C wires 2N..2N+K-1, then one centre node per site.
A = lambda i: i
B = lambda j: N + j
C = lambda k: 2 * N + k
n_wires = 2 * N + K
edges = []
centre = n_wires
for i in range(N):
    for j in range(N):
        ga, gb, gc = rng.uniform(0.1, 1.0, 3)
        edges += [(A(i), centre, ga), (B(j), centre, gb), (C(i + j), centre, gc)]
        centre += 1
n_nodes = centre


def read_C(x, y):
    fixed = {A(i): x[i] for i in range(N)}
    fixed |= {B(j): y[j] for j in range(N)}
    fixed |= {C(k): 0.0 for k in range(K)}  # C held at virtual ground (TIA readout)
    _, I = solve_network(edges, n_nodes, fixed)
    return -np.array([I[C(k)] for k in range(K)])  # current flowing out into readout


x, y = rng.normal(size=N), rng.normal(size=N)
lhs = read_C(x, y)
rhs = read_C(x, 0 * y) + read_C(0 * x, y)
print("Check 1: passive resistive tri-grid")
print("  max |I(x,y) - [I(x,0) + I(0,y)]| =", np.abs(lhs - rhs).max())
print("  -> superposition holds exactly: output is M_A x + M_B y, no x*y terms\n")

# --- Check 2: same geometry, but each node is a 3-terminal device (memtransistor/FeFET)
# Gate on C, source on A, drain on B. Linear (triode) regime: I_ds ~ w_ij * V_g * V_ds.
# Drive A with x (source), hold B at virtual ground (drain readout), drive C gates with z.
w = rng.uniform(0.5, 1.5, (N, N))  # programmable per-device weight (e.g. threshold/mobility state)
z = rng.normal(size=K)
I_B = np.array([sum(w[i, j] * z[i + j] * x[i] for i in range(N)) for j in range(N)])
print("Check 2: 3-terminal devices at triple points")
print("  I_j = sum_i w_ij * x_i * z_{i+j}   (bilinear in x and z)")
# With uniform weights this is exactly a cross-correlation of x and z:
I_uniform = np.array([sum(x[i] * z[i + j] for i in range(N)) for j in range(N)])
corr = np.correlate(z, x, mode="valid")[:N]
print("  uniform-weight output vs np.correlate:", np.allclose(I_uniform, corr))
print("  -> the triple-point geometry hard-wires an (i, j, i+j) index pattern,")
print("     i.e. one-step correlation/convolution of two analog input vectors.\n")

# --- Check 3: device counting
print("Check 3: storage capacity")
print(f"  planar grid with N={N}: {N*N} sites; a general 3-tensor needs N^3 = {N**3}")
