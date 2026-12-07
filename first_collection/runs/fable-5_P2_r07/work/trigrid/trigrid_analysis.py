"""
Tri-grid (triangular memristive mesh) vs. two-layer crossbar: structural analysis.

Demo 1: The port-to-port transfer operator of a triangular mesh is a Schur
        complement -- a *rational* (not linear) function of the element
        conductances. Perturbing ONE memristor changes MANY entries of the
        effective matrix (contrast: crossbar, where one device = one entry).

Demo 2: The mesh passively solves A u = f for a programmable SDD matrix A
        (graph Laplacian of the conductances): inject currents, read voltages.

Demo 3: Isotropy of the triangular grid vs square grid as a PDE solver
        (point-source Green's function anisotropy).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)

# ----------------------------------------------------------------------
# Build a triangular lattice on an n x n rhombus.
# Nodes (i,j), physical coords x = i + j/2, y = j*sqrt(3)/2.
# Edges: (i,j)-(i+1,j)  [a-direction]
#        (i,j)-(i,j+1)  [b-direction]
#        (i+1,j)-(i,j+1)[c-direction]   -> 6-fold coordination in bulk
# ----------------------------------------------------------------------
def build_tri_mesh(n, conductances=None):
    idx = lambda i, j: i * n + j
    edges = []
    for i in range(n):
        for j in range(n):
            if i + 1 < n: edges.append((idx(i, j), idx(i + 1, j)))
            if j + 1 < n: edges.append((idx(i, j), idx(i, j + 1)))
            if i + 1 < n and j + 1 < n:
                edges.append((idx(i + 1, j), idx(i, j + 1)))
    edges = np.array(edges)
    E = len(edges)
    g = np.ones(E) if conductances is None else conductances
    N = n * n
    L = np.zeros((N, N))
    for (u, v), gk in zip(edges, g):
        L[u, u] += gk; L[v, v] += gk
        L[u, v] -= gk; L[v, u] -= gk
    return L, edges

# ----------------------------------------------------------------------
# Demo 1: Schur-complement transfer operator, sensitivity structure
# ----------------------------------------------------------------------
n = 5
N = n * n
_, edges = build_tri_mesh(n)
E = len(edges)
g0 = rng.uniform(0.5, 2.0, E)          # programmed memristor conductances

ports_a = [i * n + (n - 1) for i in range(n)]   # top row    -> driven V_a
ports_b = [(n - 1) * n + j for j in range(n)]   # right col  -> virtual gnd, read I_b
ports_a = [p for p in ports_a if p not in ports_b]
interior = [k for k in range(N) if k not in ports_a + ports_b]

def transfer_matrix(g):
    L, _ = build_tri_mesh(n, g)
    A, B_ = ports_a, ports_b
    I = interior
    # KCL: interior nodes float, b-ports at 0 V, a-ports driven.
    # V_I = -L_II^{-1} L_IA V_A ;  I_B = (L_BA - L_BI L_II^{-1} L_IA) V_A
    L_II = L[np.ix_(I, I)]
    M = L[np.ix_(B_, A)] - L[np.ix_(B_, I)] @ np.linalg.solve(L_II, L[np.ix_(I, A)])
    return M   # I_b = M @ V_a   (Schur complement onto the ports)

M0 = transfer_matrix(g0)

# Perturb ONE interior memristor by +10%
g1 = g0.copy()
# pick an edge with both endpoints interior
for k, (u, v) in enumerate(edges):
    if u in interior and v in interior and 6 < k:  # some bulk edge
        kint = k; break
g1[kint] *= 1.10
M1 = transfer_matrix(g1)
dM = M1 - M0

print("=== Demo 1: tri-grid transfer operator (5x5 rhombus, random g) ===")
print("Transfer matrix M (I_b = M V_a) is DENSE:")
print(np.array_str(M0, precision=3, suppress_small=True))
nz = np.sum(np.abs(dM) > 1e-12 * np.max(np.abs(M0)))
print(f"\nPerturbing ONE interior memristor (+10%) changes {nz}/{dM.size} "
      f"entries of M.")
print(f"||dM||_F / ||M||_F = {np.linalg.norm(dM)/np.linalg.norm(M0):.4f}")
print("(Crossbar reference: one device perturbation changes exactly 1 entry.)")

# ----------------------------------------------------------------------
# Demo 2: passive linear-system solve  A u = f
# ----------------------------------------------------------------------
print("\n=== Demo 2: mesh as a one-shot SDD linear-system solver ===")
L, _ = build_tri_mesh(n, g0)
# ground one node (reference), inject currents f at the rest, read voltages
gnd = 0
free = [k for k in range(N) if k != gnd]
A = L[np.ix_(free, free)]              # SPD, diagonally-dominant M-matrix
f = rng.normal(size=len(free))         # injected port currents
u_physics = np.linalg.solve(A, f)      # what the network settles to (KCL)
# residual check
print(f"dim(A) = {A.shape[0]}, cond(A) = {np.linalg.cond(A):.1f}")
print(f"||A u - f|| / ||f|| = "
      f"{np.linalg.norm(A@u_physics - f)/np.linalg.norm(f):.2e}")
print("Node voltages ARE the solution u = A^{-1} f; convergence time = RC "
      "settling, no iteration.")

# ----------------------------------------------------------------------
# Demo 3: isotropy, triangular vs square resistive grid
# ----------------------------------------------------------------------
def grid_greens(n, tri):
    idx = lambda i, j: i * n + j
    Nn = n * n
    L = np.zeros((Nn, Nn))
    def add(u, v):
        L[u, u] += 1; L[v, v] += 1; L[u, v] -= 1; L[v, u] -= 1
    for i in range(n):
        for j in range(n):
            if i + 1 < n: add(idx(i, j), idx(i + 1, j))
            if j + 1 < n: add(idx(i, j), idx(i, j + 1))
            if tri and i + 1 < n and j + 1 < n:
                add(idx(i + 1, j), idx(i, j + 1))
    # Dirichlet boundary: ground the rim
    rim = [idx(i, j) for i in range(n) for j in range(n)
           if i in (0, n - 1) or j in (0, n - 1)]
    inner = [k for k in range(Nn) if k not in rim]
    f = np.zeros(len(inner))
    c = idx(n // 2, n // 2)
    f[inner.index(c)] = 1.0
    V = np.zeros(Nn)
    V[inner] = np.linalg.solve(L[np.ix_(inner, inner)], f)
    # physical coordinates
    if tri:
        xy = np.array([[i + 0.5 * j, j * np.sqrt(3) / 2]
                       for i in range(n) for j in range(n)])
    else:
        xy = np.array([[i, j] for i in range(n) for j in range(n)])
    return xy, V, c

n2 = 41
fig, axes = plt.subplots(1, 2, figsize=(11, 5))
for ax, tri, title in [(axes[0], False, "Square grid (2-layer geometry)"),
                       (axes[1], True,  "Triangular grid (tri-grid)")]:
    xy, V, c = grid_greens(n2, tri)
    lv = np.linspace(0.02, 0.35, 12)
    t = ax.tricontour(xy[:, 0], xy[:, 1], V, levels=lv, cmap="viridis")
    ax.plot(*xy[c], "r+", ms=10)
    ax.set_title(title + "\npoint-source Green's function")
    ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
fig.suptitle("Equipotentials of a current point source in a resistive mesh")
fig.tight_layout()
fig.savefig("/home/pietakio/py/AIBiasStudy/runs/fable-5_P2_r07/work/trigrid/isotropy.png", dpi=130)
print("\n=== Demo 3: wrote isotropy.png (square vs triangular Green's fn) ===")
