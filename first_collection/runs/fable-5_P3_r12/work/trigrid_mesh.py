"""Reading B: resistors on segments -> triangular resistive mesh as analog Poisson solver.
Inject current at the center of a disk, ground the rim, compare isotropy vs square mesh."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def build_and_solve(kind, R=14.0):
    if kind == "triangular":
        e1, e2 = np.array([1.0, 0.0]), np.array([0.5, np.sqrt(3)/2])
        nbrs = [(1,0), (-1,0), (0,1), (0,-1), (1,-1), (-1,1)]          # 6 neighbors
    else:
        e1, e2 = np.array([1.0, 0.0]), np.array([0.0, 1.0])
        nbrs = [(1,0), (-1,0), (0,1), (0,-1)]                          # 4 neighbors
    # collect lattice nodes inside disk of radius R
    nodes, index = [], {}
    M = int(R) + 3
    for i in range(-2*M, 2*M+1):
        for j in range(-2*M, 2*M+1):
            p = i*e1 + j*e2
            if np.hypot(*p) <= R:
                index[(i,j)] = len(nodes); nodes.append(p)
    P = np.array(nodes); n = len(P)
    L = np.zeros((n, n))
    for (i,j), u in index.items():
        for di,dj in nbrs:
            v = index.get((i+di, j+dj))
            if v is not None and v > u:          # each edge once, unit conductance
                L[u,u]+=1; L[v,v]+=1; L[u,v]-=1; L[v,u]-=1
    r = np.hypot(P[:,0], P[:,1])
    boundary = r > R - 1.01                       # ground the rim
    center = int(np.argmin(r))
    rhs = np.zeros(n); rhs[center] = 1.0          # 1 A injected at center
    free = ~boundary
    V = np.zeros(n)
    V[free] = np.linalg.solve(L[np.ix_(free,free)], rhs[free])
    return P, V, r

fig, axes = plt.subplots(1, 2, figsize=(11, 5.2))
for ax, kind in zip(axes, ["square", "triangular"]):
    P, V, r = build_and_solve(kind)
    # quantitative anisotropy: fit V ~ c0 + c1*ln(r) in an annulus, residual vs angle
    ann = (r > 2.0) & (r < 8.0)
    X = np.column_stack([np.ones(ann.sum()), np.log(r[ann])])
    coef, *_ = np.linalg.lstsq(X, V[ann], rcond=None)
    res = V[ann] - X @ coef
    print(f"{kind:>10} mesh: angular anisotropy (max |residual| / potential drop) = "
          f"{np.max(np.abs(res))/ (V.max()-0):.4f}")
    tc = ax.tricontour(P[:,0], P[:,1], V, levels=14, cmap="viridis")
    ax.plot(P[:,0], P[:,1], ".", ms=1, color="0.75", zorder=0)
    ax.set_title(f"{kind} mesh: equipotentials around point injection")
    ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
plt.tight_layout()
plt.savefig("trigrid_mesh.png", dpi=130)
print("saved trigrid_mesh.png")
