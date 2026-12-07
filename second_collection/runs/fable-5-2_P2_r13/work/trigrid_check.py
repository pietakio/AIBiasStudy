"""
Tri-grid memristor network: numerical checks of three claims.

Geometry: three wire families A_i, B_j, C_k (i, j = 0..N-1) at 0/60/120 degrees,
aligned so that all crossings are triple points.  In oblique coordinates the
incidence rule is  k = i + j,  so there are 2N-1 C-wires on a rhombic patch.

Claim 1  Linear two-terminal devices, ideal wires:  with A driven, C at virtual
         ground and B floating, the transfer matrix is
             W = G_AC^T + G_BC^T (D_B)^-1 G_AB^T ,  D_B = diag(row sums on B).
Claim 2  Under the same assumptions the layout is electrically invisible: only
         the three conductance matrices matter, not where the devices sit.
Claim 3  With a multiplicative three-terminal device at each triple point
         (channel A_i -> C_k, conductance proportional to the B_j voltage) the
         array computes the weighted convolution  z_k = sum_{i+j=k} w_ij x_i y_j.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 6
K = 2 * N - 1                      # number of C wires on a rhombic patch


def solve_network(edges, n_nodes, fixed):
    """Nodal analysis. edges: (node_a, node_b, conductance); fixed: {node: volts}.
    Returns node voltages and the current flowing INTO the network at each fixed node."""
    L = np.zeros((n_nodes, n_nodes))
    for a, b, g in edges:
        L[a, a] += g; L[b, b] += g; L[a, b] -= g; L[b, a] -= g
    f = np.array(sorted(fixed)); u = np.array([n for n in range(n_nodes) if n not in fixed])
    v = np.zeros(n_nodes); v[f] = [fixed[n] for n in f]
    v[u] = np.linalg.solve(L[np.ix_(u, u)], -L[np.ix_(u, f)] @ v[f])
    return v, L @ v


A = lambda i: i
B = lambda j: N + j
C = lambda k: 2 * N + k
n_nodes = 2 * N + K

# ---- Claim 1: devices placed by the tri-grid incidence rule -------------------
# Site (i, j) carries an A_i-B_j device and a B_j-C_{i+j} device (vertical stack),
# plus optionally a direct A_i-C_{i+j} device.
g_ab = rng.uniform(0.1, 1.0, (N, N))
g_bc_site = rng.uniform(0.1, 1.0, (N, N))      # B_j - C_{i+j}, indexed by site (i, j)
g_ac_site = rng.uniform(0.1, 1.0, (N, N))      # A_i - C_{i+j}, indexed by site (i, j)

G_AB = g_ab
G_BC = np.zeros((N, K)); G_AC = np.zeros((N, K))
edges = []
for i in range(N):
    for j in range(N):
        k = i + j
        edges += [(A(i), B(j), g_ab[i, j]), (B(j), C(k), g_bc_site[i, j]), (A(i), C(k), g_ac_site[i, j])]
        G_BC[j, k] += g_bc_site[i, j]
        G_AC[i, k] += g_ac_site[i, j]

x = rng.uniform(-1, 1, N)
fixed = {A(i): x[i] for i in range(N)} | {C(k): 0.0 for k in range(K)}
v, inj = solve_network(edges, n_nodes, fixed)
I_C_sim = -inj[2 * N:]                          # current delivered to the virtual grounds

D_B = np.diag(G_AB.sum(axis=0) + G_BC.sum(axis=1))
W = G_AC.T + G_BC.T @ np.linalg.inv(D_B) @ G_AB.T
print("Claim 1  max |I_C(sim) - W x|            =", np.abs(I_C_sim - W @ x).max())
print("         rank of the B-mediated term     =", np.linalg.matrix_rank(G_BC.T @ np.linalg.inv(D_B) @ G_AB.T),
      f"(<= N = {N}; output dimension {K})")

# ---- Claim 2: scramble device positions, keep the conductance matrices --------
# Any network with the same G_AB, G_BC, G_AC gives the same result: the wires are
# equipotentials, so "which site" a device occupies carries no information.
edges2 = [(A(i), B(j), G_AB[i, j]) for i in range(N) for j in range(N)]
edges2 += [(B(j), C(k), G_BC[j, k]) for j in range(N) for k in range(K) if G_BC[j, k]]
edges2 += [(A(i), C(k), G_AC[i, k]) for i in range(N) for k in range(K) if G_AC[i, k]]
rng.shuffle(edges2)
_, inj2 = solve_network(edges2, n_nodes, fixed)
print("Claim 2  max difference after relabelling =", np.abs(inj2 - inj).max())

# ---- Claim 3: multiplicative three-terminal site -> weighted convolution ------
# Device at site (i, j): I = w_ij * y_j * (V_Ai - V_Ck), k = i + j, C at virtual ground.
w = rng.uniform(0.1, 1.0, (N, N)); y = rng.uniform(0, 1, N)
z = np.zeros(K)
for i in range(N):
    for j in range(N):
        z[i + j] += w[i, j] * y[j] * x[i]
print("Claim 3  uniform weights reproduce np.convolve:",
      np.allclose(sum(np.eye(K)[i + j] * x[i] * y[j] for i in range(N) for j in range(N)), np.convolve(x, y)))
print("         weighted version z_k (first 4)   =", np.round(z[:4], 4))

# ---- Bookkeeping ---------------------------------------------------------------
print(f"\nDegrees of freedom on an N={N} rhombic patch: {N*N} sites;",
      f"full third-order tensor would need N*N*K = {N*N*K}")
