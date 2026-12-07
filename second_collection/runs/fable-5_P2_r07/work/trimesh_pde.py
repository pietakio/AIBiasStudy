"""
Interpretation (a) of the triple points: each vertex ohmically joins the
three lines -> the array degenerates into a resistive MESH on a triangular
lattice (6 neighbors/node) = analog elliptic PDE solver.

Demo: inject current at the center, ground the far boundary, solve KCL.
Compare equipotential isotropy: triangular (6-neighbor) vs square
(4-neighbor) grid Laplacian. Continuum ideal: perfectly circular.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.sparse import lil_matrix, csr_matrix
from scipy.sparse.linalg import spsolve

def solve_grid(kind, R=40):
    """Nodes within radius R (in lattice units); boundary grounded."""
    if kind == "tri":
        e1, e2 = np.array([1.0, 0.0]), np.array([0.5, np.sqrt(3)/2])
        nbrs = [(1,0),(-1,0),(0,1),(0,-1),(1,-1),(-1,1)]
    else:
        e1, e2 = np.array([1.0, 0.0]), np.array([0.0, 1.0])
        nbrs = [(1,0),(-1,0),(0,1),(0,-1)]
    nodes, pos = {}, []
    span = int(R * 2.2)
    for i in range(-span, span+1):
        for j in range(-span, span+1):
            p = i*e1 + j*e2
            if np.linalg.norm(p) <= R:
                nodes[(i,j)] = len(pos); pos.append(p)
    pos = np.array(pos); n = len(pos)
    interior = np.linalg.norm(pos, axis=1) <= R - 1.5
    L = lil_matrix((n, n))
    for (i,j), u in nodes.items():
        for di,dj in nbrs:
            v = nodes.get((i+di, j+dj))
            if v is not None:
                L[u,u] += 1.0; L[u,v] -= 1.0
    L = csr_matrix(L)
    b = np.zeros(n); b[nodes[(0,0)]] = 1.0            # 1 A injected at center
    fixed = ~interior                                  # grounded rim
    free = np.where(~fixed)[0]
    V = np.zeros(n)
    V[free] = spsolve(L[np.ix_(free, free)], b[free])
    return pos, V

def anisotropy(pos, V, level):
    """Radius of the equipotential V=level vs angle; return spread/mean."""
    ang = np.arctan2(pos[:,1], pos[:,0]); r = np.linalg.norm(pos, axis=1)
    bins = np.linspace(-np.pi, np.pi, 73); radii = []
    for k in range(len(bins)-1):
        m = (ang >= bins[k]) & (ang < bins[k+1]) & (r > 2)
        if m.sum() < 3: continue
        rs, vs = r[m], V[m]
        order = np.argsort(rs)
        rs, vs = rs[order], vs[order]
        # V decreases with r; find crossing
        idx = np.where(np.diff(np.sign(vs - level)))[0]
        if len(idx):
            i0 = idx[0]
            t = (level - vs[i0]) / (vs[i0+1] - vs[i0])
            radii.append(rs[i0] + t*(rs[i0+1]-rs[i0]))
    radii = np.array(radii)
    return (radii.max()-radii.min())/radii.mean(), radii.mean()

fig, axes = plt.subplots(1, 2, figsize=(11, 5), constrained_layout=True)
for ax, kind, title in zip(axes, ["tri","sq"], ["Triangular mesh (tri-grid vertices)",
                                                "Square mesh (standard grid)"]):
    pos, V = solve_grid(kind)
    lvl = np.percentile(V[V>0], 55)
    a, rm = anisotropy(pos, V, lvl)
    t = ax.tricontour(pos[:,0], pos[:,1], V, levels=10, cmap="viridis")
    ax.set_aspect("equal"); ax.set_title(f"{title}\nequipotential anisotropy "
                                         f"@ r≈{rm:.0f}: {100*a:.2f}%")
    ax.set_xlabel("x [lattice units]")
    print(f"{kind}: anisotropy at mid-radius = {100*a:.3f}%")
fig.suptitle("Point current injection → analog Poisson solve (Green's function)")
fig.savefig("trimesh_isotropy.png", dpi=150)
print("saved trimesh_isotropy.png")
