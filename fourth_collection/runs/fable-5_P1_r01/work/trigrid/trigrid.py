"""
Tri-grid (triangular resistive mesh) analysis.

Nodes on a rhombic patch of the triangular lattice, indexed (i,j), i,j = 0..n-1.
Position: p = i*u1 + j*u2 with u1=(1,0), u2=(1/2, sqrt(3)/2).
Three edge families (the three wire directions in Richard's drawing):
  b-family: along u1        (i,j)-(i+1,j)   "horizontal / yellow"
  a-family: along u2        (i,j)-(i,j+1)   "red diagonals"
  c-family: along u2-u1     (i,j)-(i-1,j+1) "green diagonals"
Boundary nodes act as terminals (ports A/B/C grouped by side).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.tri as mtri

rng = np.random.default_rng(7)
n = 5
u1 = np.array([1.0, 0.0])
u2 = np.array([0.5, np.sqrt(3)/2])

nodes = [(i, j) for j in range(n) for i in range(n)]
idx = {v: k for k, v in enumerate(nodes)}
pos = np.array([i*u1 + j*u2 for (i, j) in nodes])
N = len(nodes)

def build_edges():
    edges = []  # (node_u, node_v, family)
    for (i, j) in nodes:
        if i+1 < n:            edges.append(((i,j),(i+1,j),'b'))
        if j+1 < n:            edges.append(((i,j),(i,j+1),'a'))
        if i-1 >= 0 and j+1<n: edges.append(((i,j),(i-1,j+1),'c'))
    return edges

edges = build_edges()
E = len(edges)
print(f"nodes={N}, edges={E}")

def laplacian(g):
    L = np.zeros((N, N))
    for (uv, g_e) in zip(edges, g):
        u, v, _ = uv
        a, b = idx[u], idx[v]
        L[a,a] += g_e; L[b,b] += g_e
        L[a,b] -= g_e; L[b,a] -= g_e
    return L

# Terminals = rhombus boundary, interior = the rest
boundary = [v for v in nodes if v[0] in (0, n-1) or v[1] in (0, n-1)]
interior = [v for v in nodes if v not in boundary]
T = [idx[v] for v in boundary]
I_ = [idx[v] for v in interior]
print(f"terminals={len(T)}, interior={len(I_)}")

def response(g):
    L = laplacian(g)
    LTT = L[np.ix_(T, T)]; LTI = L[np.ix_(T, I_)]
    LII = L[np.ix_(I_, I_)]; LIT = L[np.ix_(I_, T)]
    return LTT - LTI @ np.linalg.solve(LII, LIT)

# ---- 1. Properties of the response matrix ----
g0 = rng.uniform(0.5, 2.0, E)       # random programmed conductances
Lam = response(g0)
print("\n--- Response matrix Lambda (I = Lam @ V) ---")
print("symmetric?              ", np.allclose(Lam, Lam.T))
print("row sums ~ 0?           ", np.allclose(Lam.sum(axis=1), 0, atol=1e-10))
print("off-diagonals <= 0?     ", np.all(Lam[~np.eye(len(T), dtype=bool)] <= 1e-12))
print("=> Lambda is itself a graph Laplacian of an effective terminal network.")

# superposition check: response to (Va, Vc) is sum of individual responses
Va = rng.normal(size=len(T)); Vc = rng.normal(size=len(T))
print("linear/superposition?   ", np.allclose(Lam@(Va+Vc), Lam@Va + Lam@Vc))

# ---- 2. Non-locality of programming ----
# bump ONE central edge conductance by 50%, see how many Lambda entries move
center_edge = None
for k, (u, v, fam) in enumerate(edges):
    if u == (2,2) and fam == 'b':
        center_edge = k
g1 = g0.copy(); g1[center_edge] *= 1.5
dLam = response(g1) - Lam
moved = np.sum(np.abs(dLam) > 1e-9)
print(f"\n--- Programming non-locality ---")
print(f"changed 1 edge of {E}; entries of Lambda that changed: {moved}/{dLam.size}")

# crossbar comparison: changing one G_ij changes exactly 1 matrix entry
print("(crossbar: changing one device changes exactly 1 matrix entry)")

# ---- 3. One-shot PDE solve: Laplace equation with a conductivity inclusion ----
# uniform mesh + a low-conductivity 'defect' region; drive a potential gradient
g_pde = np.ones(E)
for k, (u, v, fam) in enumerate(edges):
    mid = 0.5*(pos[idx[u]] + pos[idx[v]])
    if np.linalg.norm(mid - (2*u1 + 2*u2)) < 1.1:   # central inclusion
        g_pde[k] = 0.05
L = laplacian(g_pde)
Vb_bc = pos[T, 0]            # boundary condition: V = x  (uniform field)
LII = L[np.ix_(I_, I_)]; LIT = L[np.ix_(I_, T)]
V_int = -np.linalg.solve(LII, LIT @ Vb_bc)   # mesh physically relaxes to this
V_all = np.zeros(N); V_all[T] = Vb_bc; V_all[I_] = V_int
print("\n--- PDE demo: interior settles to discrete-harmonic solution (one RC relax) ---")
res = (L @ V_all)[I_]
print("KCL residual at interior nodes (should be ~0):", np.max(np.abs(res)))

# ---- Figure ----
fig, axes = plt.subplots(1, 3, figsize=(16, 5.2))

# (a) the lattice, colored like the highlighters
ax = axes[0]
col = {'a': 'crimson', 'b': 'gold', 'c': 'yellowgreen'}
for (u, v, fam) in edges:
    P, Q = pos[idx[u]], pos[idx[v]]
    ax.plot([P[0], Q[0]], [P[1], Q[1]], color=col[fam], lw=2.5, zorder=1)
ax.scatter(pos[T,0], pos[T,1], c='k', s=55, zorder=2, label='terminals')
ax.scatter(pos[I_,0], pos[I_,1], c='white', edgecolors='k', s=55, zorder=2, label='interior junctions')
ax.set_title("Tri-grid: 3 wire families sharing nodes\n(each segment = programmable R)")
ax.legend(loc='upper left', fontsize=8); ax.set_aspect('equal'); ax.axis('off')

# (b) non-locality heatmap
ax = axes[1]
im = ax.imshow(np.abs(dLam), cmap='magma')
ax.set_title("|ΔΛ| after changing ONE resistor\n(every entry of the computed matrix moves)")
ax.set_xlabel("terminal"); ax.set_ylabel("terminal")
plt.colorbar(im, ax=ax, fraction=0.046)

# (c) PDE solve with inclusion
ax = axes[2]
tri = mtri.Triangulation(pos[:,0], pos[:,1])
tc = ax.tricontourf(tri, V_all, levels=24, cmap='viridis')
ax.tricontour(tri, V_all, levels=12, colors='w', linewidths=0.6)
circ = plt.Circle((2*u1 + 2*u2), 1.1, fill=False, ec='r', lw=2, ls='--')
ax.add_patch(circ)
ax.set_title("One-shot analog PDE solve:\npotential bends around programmed inclusion")
ax.set_aspect('equal'); ax.axis('off')
plt.colorbar(tc, ax=ax, fraction=0.046)

plt.tight_layout()
plt.savefig("trigrid_analysis.png", dpi=140, bbox_inches="tight")
print("\nsaved trigrid_analysis.png")
