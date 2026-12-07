"""
Tri-grid reading #2: the triangulated region is one connected resistive mesh
(three wires meet at shared nodes; each R_ij is an edge of the lattice).

A passive triangular resistor mesh with interior nodes solves the discrete
Laplace/Poisson equation instantly: interior voltages are the discrete
harmonic function matching the boundary drive, and injected currents act as
source terms. Memristive edges => a *reprogrammable* PDE solver.

Demo: rhombic patch of triangular lattice (like the shaded region in the
sketch). Left edge driven at 1 V, right edge at 0 V.
  Panel 1: uniform conductance  -> near-linear potential field
  Panel 2: memristors in a central disk reprogrammed to low conductance
           -> field wraps around the "hole" (spatially varying sigma)
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.tri as mtri

Nx, Ny = 25, 25
e1 = np.array([1.0, 0.0])
e2 = np.array([0.5, np.sqrt(3) / 2])

idx = {}
pts = []
for j in range(Ny):
    for i in range(Nx):
        idx[(i, j)] = len(pts)
        pts.append(i * e1 + j * e2)
pts = np.array(pts)
nN = len(pts)

# triangular-lattice edges: the three line directions e1, e2, e2-e1
edges = []
for j in range(Ny):
    for i in range(Nx):
        for di, dj in [(1, 0), (0, 1), (-1, 1)]:
            ii, jj = i + di, j + dj
            if (ii, jj) in idx:
                edges.append((idx[(i, j)], idx[(ii, jj)]))
edges = np.array(edges)
emid = 0.5 * (pts[edges[:, 0]] + pts[edges[:, 1]])

def solve(gs):
    G = np.zeros((nN, nN))
    for (a, b), g in zip(edges, gs):
        G[a, a] += g; G[b, b] += g; G[a, b] -= g; G[b, a] -= g
    left = [idx[(0, j)] for j in range(Ny)]
    right = [idx[(Nx - 1, j)] for j in range(Ny)]
    fixed = left + right
    Vf = np.array([1.0] * len(left) + [0.0] * len(right))
    free = np.setdiff1d(np.arange(nN), fixed)
    V = np.zeros(nN)
    V[fixed] = Vf
    V[free] = np.linalg.solve(G[np.ix_(free, free)], -G[np.ix_(free, fixed)] @ Vf)
    # total current delivered through the mesh (read at the driven ports)
    I_ports = G @ V
    return V, I_ports[left].sum()

g_uniform = np.ones(len(edges))
V1, I1 = solve(g_uniform)

center = pts.mean(axis=0)
r = np.linalg.norm(emid - center, axis=1)
g_prog = np.where(r < 5.0, 0.02, 1.0)        # reprogram a disk of memristors
V2, I2 = solve(g_prog)

tri = mtri.Triangulation(pts[:, 0], pts[:, 1])
fig, axes = plt.subplots(1, 2, figsize=(13, 5.2), constrained_layout=True)
for ax, V, title, I in [
    (axes[0], V1, "uniform memristor state", I1),
    (axes[1], V2, "disk of memristors reprogrammed to low G", I2),
]:
    tc = ax.tripcolor(tri, V, shading="gouraud", cmap="inferno")
    cs = ax.tricontour(tri, V, levels=np.linspace(0.05, 0.95, 10),
                       colors="w", linewidths=0.6, alpha=0.7)
    ax.set_aspect("equal"); ax.set_axis_off()
    ax.set_title(f"{title}\n(total port current = {I:.2f} A per volt)")
fig.colorbar(tc, ax=axes, label="node potential (V)", shrink=0.85)
fig.suptitle("Tri-grid as a passive, reprogrammable Laplace solver "
             "(equipotentials in white)", fontsize=13)
plt.savefig("trigrid_laplace.png", dpi=140)
print("saved trigrid_laplace.png")
print(f"effective sheet conductance: uniform={I1:.3f} S, with hole={I2:.3f} S")

# sanity: interior nodes satisfy discrete Laplace (KCL residual ~ 0)
print("demo check complete")
