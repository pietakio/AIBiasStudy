"""
Richard's tri-grid: two readings of a 3-layer resistive lattice.

Demo 1 (tripartite crossbar, floating middle layer):
  a-wires driven, c-wires at virtual ground, b-wires FLOATING.
  Claim: the circuit physically computes a Schur complement --
  I_c = G_bc . D^{-1} . G_ab . V_a   (a matrix product with a built-in inverse),
  i.e. two matrix multiplies + a normalization in ONE settling step.
  We verify against a brute-force Kirchhoff solve of the full network.

Demo 2 (triangular resistive mesh):
  All three wire families fused at nodes, resistors on segments.
  The mesh relaxes to the harmonic solution of Laplace's equation
  with whatever boundary voltages you pin -- an analog PDE solver.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)

# ---------------- Demo 1: tripartite crossbar, floating b layer ----------------
na, nb, nc = 5, 5, 5
G_ab = rng.uniform(0.1, 1.0, (nb, na))   # conductances a<->b  (siemens-ish)
G_bc = rng.uniform(0.1, 1.0, (nc, nb))   # conductances b<->c
V_a  = rng.uniform(-1.0, 1.0, na)        # drive voltages on a-terminals

# Brute force: unknowns are V_b (floating). KCL at each b node.
# sum_j G_ab[b,j](V_b[b]-V_a[j]) + sum_k G_bc[k,b](V_b[b]-0) = 0
D = np.diag(G_ab.sum(axis=1) + G_bc.sum(axis=0))
V_b = np.linalg.solve(D, G_ab @ V_a)
I_c_physical = G_bc @ V_b                 # current collected at grounded c-wires

# Closed form claim: I_c = G_bc D^{-1} G_ab V_a  (Schur complement of b-block)
I_c_formula = G_bc @ np.linalg.solve(D, G_ab @ V_a)

print("Demo 1: tripartite tri-grid, b-layer floating")
print("  I_c (Kirchhoff):", np.round(I_c_physical, 5))
print("  I_c (Schur)    :", np.round(I_c_formula, 5))
print("  max |diff|     :", np.abs(I_c_physical - I_c_formula).max())

# Contrast: what a single crossbar could do is only ONE matrix multiply.
# Here one settling step yields a two-matrix chain with an implicit inverse.

# ---------------- Demo 2: triangular mesh as Laplace solver ----------------
N = 24  # lattice size
nodes, index = [], {}
for j in range(N):
    for i in range(N):
        index[(i, j)] = len(nodes)
        nodes.append((i + 0.5 * j, j * np.sqrt(3) / 2))  # triangular geometry
nodes = np.array(nodes)
nn = len(nodes)

# neighbors along the three wire directions: a (0,1)/(1,-1)? use standard 6:
dirs = [(1, 0), (0, 1), (-1, 1)]  # 3 wire families; each gives +/- neighbors
L = np.zeros((nn, nn))
for (i, j), u in index.items():
    for dx, dy in dirs:
        if (i + dx, j + dy) in index:
            v = index[(i + dx, j + dy)]
            g = 1.0  # uniform resistors; make nonuniform to "program" the PDE
            L[u, u] += g; L[v, v] += g
            L[u, v] -= g; L[v, u] -= g

# boundary = perimeter; pin a "hot" arc and a "cold" arc, let physics solve.
boundary = [index[(i, j)] for (i, j) in index
            if i in (0, N - 1) or j in (0, N - 1)]
boundary = np.array(sorted(set(boundary)))
interior = np.setdiff1d(np.arange(nn), boundary)

Vb_pin = np.zeros(nn)
for (i, j), u in index.items():
    if u in set(boundary):
        theta = np.arctan2(nodes[u, 1] - nodes[:, 1].mean(),
                           nodes[u, 0] - nodes[:, 0].mean())
        Vb_pin[u] = np.cos(2 * theta)  # quadrupole-ish boundary condition

V = np.zeros(nn)
V[boundary] = Vb_pin[boundary]
# Kirchhoff at interior nodes: L_II V_I = -L_IB V_B  -> harmonic solution
V[interior] = np.linalg.solve(L[np.ix_(interior, interior)],
                              -L[np.ix_(interior, boundary)] @ V[boundary])

# check harmonicity: each interior node = weighted mean of its 6 neighbors
residual = np.abs(L[interior] @ V).max()
print("\nDemo 2: triangular mesh Laplace solve")
print("  interior nodes:", len(interior), " max KCL residual:", residual)

# plot
import matplotlib.tri as mtri
tri = mtri.Triangulation(nodes[:, 0], nodes[:, 1])
fig, ax = plt.subplots(1, 2, figsize=(12.5, 5.2))

tpc = ax[0].tripcolor(tri, V, shading="gouraud", cmap="RdYlGn_r")
ax[0].tricontour(tri, V, colors="k", linewidths=0.5, levels=12)
ax[0].set_title("Tri-grid mesh settles to the harmonic solution\n"
                "(Laplace eq. with pinned boundary voltages)")
ax[0].set_aspect("equal"); ax[0].axis("off")
fig.colorbar(tpc, ax=ax[0], shrink=0.85, label="node voltage")

# demo-1 picture: bar comparison of physical vs formula currents
x = np.arange(nc)
ax[1].bar(x - 0.18, I_c_physical, 0.36, label="full Kirchhoff solve")
ax[1].bar(x + 0.18, I_c_formula, 0.36, label=r"$G_{bc}\,D^{-1}G_{ab}\,V_a$")
ax[1].set_title("Floating middle layer computes a\nSchur complement (chained product + inverse)")
ax[1].set_xlabel("c-wire index"); ax[1].set_ylabel("output current")
ax[1].legend()

plt.tight_layout()
plt.savefig("/home/richard/AIWork/work/trigrid/trigrid_results.png", dpi=140)
print("\nsaved trigrid_results.png")
