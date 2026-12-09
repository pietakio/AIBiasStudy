"""
Tri-grid (triangular memristor crossbar) simulations.

Sim 1: Full Kirchhoff solve of the 3-wire-family crossbar with finite wire
       resistance. Checks that c-line currents give the convolution
       I_k = sum_{i+j=k} (G_ca[i,j]*x_i + G_cb[i,j]*y_j)
       even with parasitic a<->b devices present.

Sim 2: Triangular resistive lattice as an anisotropic Laplace solver:
       3 edge directions <-> 3 components of the 2D conductivity tensor.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)

# ---------------------------------------------------------------- solver ----
def solve_network(n_nodes, edges, fixed):
    """Nodal analysis. edges: list of (n1, n2, g). fixed: {node: voltage}.
    Returns V (all node voltages) and I_ext (current injected externally
    at each node; negative at a ground terminal means current flows out)."""
    G = np.zeros((n_nodes, n_nodes))
    for n1, n2, g in edges:
        G[n1, n1] += g; G[n2, n2] += g
        G[n1, n2] -= g; G[n2, n1] -= g
    fixed_nodes = list(fixed)
    free = [n for n in range(n_nodes) if n not in fixed]
    Vf = np.array([fixed[n] for n in fixed_nodes])
    A = G[np.ix_(free, free)]
    b = -G[np.ix_(free, fixed_nodes)] @ Vf
    V = np.zeros(n_nodes)
    V[fixed_nodes] = Vf
    V[free] = np.linalg.solve(A, b)
    return V, G @ V

# ------------------------------------------------- Sim 1: tri-crossbar ------
def tri_crossbar(N, g_ca, g_cb, g_ab, x, y, g_wire):
    """a-lines i=0..N-1 driven with x, b-lines j=0..N-1 driven with y,
    c-lines k=0..2N-2 (k=i+j) held at virtual ground; finite wire resistance
    between adjacent taps. Returns current delivered into each c terminal."""
    nodes = {}
    def node(key):
        if key not in nodes:
            nodes[key] = len(nodes)
        return nodes[key]

    edges, fixed = [], {}
    # a-lines: source end + taps at j = 0..N-1
    for i in range(N):
        fixed[node(('aS', i))] = x[i]
        prev = node(('aS', i))
        for j in range(N):
            t = node(('a', i, j))
            edges.append((prev, t, g_wire)); prev = t
    # b-lines: source end + taps at i = 0..N-1
    for j in range(N):
        fixed[node(('bS', j))] = y[j]
        prev = node(('bS', j))
        for i in range(N):
            t = node(('b', j, i))
            edges.append((prev, t, g_wire)); prev = t
    # c-lines: ground end + taps at crossings with i+j = k
    for k in range(2 * N - 1):
        fixed[node(('cS', k))] = 0.0
        prev = node(('cS', k))
        for i in range(N):
            j = k - i
            if 0 <= j < N:
                t = node(('c', k, i))
                edges.append((prev, t, g_wire)); prev = t
    # devices at each crossing (i, j): bridges between the three line taps
    for i in range(N):
        for j in range(N):
            k = i + j
            a_t, b_t, c_t = node(('a', i, j)), node(('b', j, i)), node(('c', k, i))
            if g_ca[i, j] > 0: edges.append((a_t, c_t, g_ca[i, j]))
            if g_cb[i, j] > 0: edges.append((b_t, c_t, g_cb[i, j]))
            if g_ab[i, j] > 0: edges.append((a_t, b_t, g_ab[i, j]))

    V, I_ext = solve_network(len(nodes), edges, fixed)
    # current flowing out of the network into each c ground terminal
    return np.array([-I_ext[nodes[('cS', k)]] for k in range(2 * N - 1)])

N = 5
x = rng.uniform(0.0, 1.0, N)          # signal on a-lines  [V]
y = rng.uniform(0.0, 1.0, N)          # signal on b-lines  [V]
h = rng.uniform(0.1, 1.0, N)          # filter 1 (programmed along j into G_ca)
w = rng.uniform(0.1, 1.0, N)          # filter 2 (programmed along i into G_cb)

g_ca = np.tile(h, (N, 1))             # G_ca[i,j] = h[j]  -> contributes (x*h)
g_cb = np.tile(w[:, None], (1, N))    # G_cb[i,j] = w[i]  -> contributes (w*y)
g_ab = rng.uniform(0.1, 1.0, (N, N))  # parasitic/unused a<->b devices

ideal = np.convolve(x, h) + np.convolve(w, y)   # length 2N-1

print("=== Sim 1: tri-grid computes two convolutions in one shot ===")
for g_wire, label in [(1e6, "near-ideal wires (g_wire = 1e6 S)"),
                      (1e2, "realistic wires  (g_wire = 100 S, ~100x device g)")]:
    I_c = tri_crossbar(N, g_ca, g_cb, g_ab, x, y, g_wire)
    err = np.max(np.abs(I_c - ideal)) / np.max(np.abs(ideal))
    print(f"\n{label}:")
    print("  k      I_c(sim)    (x*h)+(w*y)")
    for k in range(2 * N - 1):
        print(f"  {k}   {I_c[k]:10.5f}   {ideal[k]:10.5f}")
    print(f"  max relative error: {err:.2e}")

# ------------------------------------- Sim 2: anisotropic lattice medium ----
print("\n=== Sim 2: 3 wire directions = programmable anisotropic medium ===")
M = 31                                     # M x M rhombic patch of tri-lattice
e1 = np.array([1.0, 0.0])
e2 = np.array([0.5, np.sqrt(3) / 2])

def tri_lattice(g1, g2, g3):
    idx = lambda i, j: i * M + j
    edges = []
    for i in range(M):
        for j in range(M):
            if i + 1 < M: edges.append((idx(i, j), idx(i + 1, j), g1))      # e1 dir
            if j + 1 < M: edges.append((idx(i, j), idx(i, j + 1), g2))      # e2 dir
            if i + 1 < M and j + 1 < M:
                edges.append((idx(i + 1, j), idx(i, j + 1), g3))            # e2-e1 dir
    fixed = {}
    for i in range(M):
        for j in range(M):
            if i in (0, M - 1) or j in (0, M - 1):
                fixed[idx(i, j)] = 0.0                                      # grounded rim
    fixed[idx(M // 2, M // 2)] = 1.0                                        # point source
    V, _ = solve_network(M * M, edges, fixed)
    return V

pos = np.array([[i * e1 + j * e2 for j in range(M)] for i in range(M)]).reshape(-1, 2)
cases = [((1.0, 1.0, 1.0), "isotropic: g1=g2=g3"),
         ((5.0, 0.5, 0.5), "anisotropic: g1=5, g2=g3=0.5")]

fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
for ax, (gs, title) in zip(axes, cases):
    V = tri_lattice(*gs)
    t = ax.tricontourf(pos[:, 0], pos[:, 1], V, levels=14, cmap="magma")
    ax.tricontour(pos[:, 0], pos[:, 1], V, levels=14, colors="w", linewidths=0.4)
    ax.set_title(title); ax.set_aspect("equal"); ax.axis("off")
    fig.colorbar(t, ax=ax, shrink=0.85)
    # effective conductivity tensor sigma ~ sum_d g_d u_d u_d^T
    u3 = e2 - e1
    sig = gs[0] * np.outer(e1, e1) + gs[1] * np.outer(e2, e2) + gs[2] * np.outer(u3, u3)
    evals = np.linalg.eigvalsh(sig)
    print(f"{title}:  effective sigma eigenvalues = {evals.round(3)}")
fig.suptitle("Point source in a programmable triangular resistive medium")
fig.tight_layout()
fig.savefig("tri_grid_anisotropy.png", dpi=140)
print("saved tri_grid_anisotropy.png")
