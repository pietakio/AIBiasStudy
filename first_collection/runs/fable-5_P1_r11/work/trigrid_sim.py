"""Simulation of the 3-wire-family triangular memristor grid ("tri-grid").

Topology matches the sketch: three wire families (a, b, c) at 60 degrees,
meeting at shared triple junctions; programmable conductances on the segments
between junctions. 5 lines per family -> 5x5 rhombus of nodes.
"""
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.tri as mtri

rng = np.random.default_rng(42)
N = 5  # lines per family, as in the sketch (indices 0..4)

# ---- lattice geometry -------------------------------------------------------
nodes = [(i, j) for i in range(N) for j in range(N)]
idx = {n: k for k, n in enumerate(nodes)}
e1 = np.array([1.0, 0.0])                      # b-family direction (horizontal)
e2 = np.array([0.5, np.sqrt(3) / 2])           # a-family direction (60 deg)
pos = np.array([i * e1 + j * e2 for (i, j) in nodes])

edges = []  # (node1, node2, family)
for i in range(N):
    for j in range(N):
        if i + 1 < N:
            edges.append(((i, j), (i + 1, j), 'b'))            # horizontal
        if j + 1 < N:
            edges.append(((i, j), (i, j + 1), 'a'))            # +60 deg
        if i + 1 < N and j - 1 >= 0:
            edges.append(((i, j), (i + 1, j - 1), 'c'))        # -60 deg
E = len(edges)
print(f"nodes: {len(nodes)}, programmable edges (memristors): {E}")

def laplacian(g):
    """Graph Laplacian from per-edge conductance vector g."""
    L = np.zeros((N * N, N * N))
    for (n1, n2, fam), gk in zip(edges, g):
        a, b = idx[n1], idx[n2]
        L[a, a] += gk; L[b, b] += gk
        L[a, b] -= gk; L[b, a] -= gk
    return L

def solve_dirichlet(g, fixed):  # fixed: {node: voltage}
    L = laplacian(g)
    fixed_idx = [idx[n] for n in fixed]
    free_idx = [k for k in range(N * N) if k not in fixed_idx]
    Vf = np.array([fixed[n] for n in fixed])
    A = L[np.ix_(free_idx, free_idx)]
    Bm = L[np.ix_(free_idx, fixed_idx)]
    v = np.zeros(N * N)
    v[fixed_idx] = Vf
    v[free_idx] = np.linalg.solve(A, -Bm @ Vf)
    I_terminals = (L @ v)[fixed_idx]   # current drawn at each fixed terminal
    return v, I_terminals, fixed_idx

# boundary of the rhombus = where wires exit to the Va/Vb/Vc pads
boundary = [n for n in nodes if n[0] in (0, N - 1) or n[1] in (0, N - 1)]
interior = [n for n in nodes if n not in boundary]

# ============ DEMO 1: the grid is a programmable Laplace/diffusion solver ====
left = [(0, j) for j in range(N)]
right = [(N - 1, j) for j in range(N)]
fixed = {**{n: 1.0 for n in left}, **{n: 0.0 for n in right}}

g_uniform = np.ones(E)
v_iso, I_iso, fi = solve_dirichlet(g_uniform, fixed)

# program ANISOTROPY: crank up the c-family (-60 deg) memristors only
g_aniso = np.array([6.0 if fam == 'c' else 0.6 for (_, _, fam) in edges])
v_aniso, _, _ = solve_dirichlet(g_aniso, fixed)

# program an INCLUSION: a low-conductivity blob in the middle
g_blob = np.ones(E)
centre = pos.mean(axis=0)
for k, (n1, n2, fam) in enumerate(edges):
    mid = 0.5 * (pos[idx[n1]] + pos[idx[n2]])
    if np.linalg.norm(mid - centre) < 1.1:
        g_blob[k] = 0.02
v_blob, _, _ = solve_dirichlet(g_blob, fixed)

# ============ DEMO 2: Dirichlet-to-Neumann map (the "matrix" it implements) ==
def d2n(g, terminals):
    L = laplacian(g)
    t = [idx[n] for n in terminals]
    f = [k for k in range(N * N) if k not in t]
    A = L[np.ix_(t, t)]; B = L[np.ix_(t, f)]; D = L[np.ix_(f, f)]
    return A - B @ np.linalg.inv(D) @ B.T

g_rand = rng.uniform(0.2, 2.0, E)   # a "programmed" random state
Lam = d2n(g_rand, boundary)
print("\nD2N map Lambda (terminal behaviour):")
print(f"  shape {Lam.shape},  symmetric: {np.allclose(Lam, Lam.T)}")
print(f"  row sums ~ 0 (Kirchhoff): max |row sum| = {np.abs(Lam.sum(1)).max():.2e}")
offdiag = Lam[~np.eye(len(boundary), dtype=bool)]
print(f"  off-diagonal entries all <= 0: {np.all(offdiag <= 1e-12)}")

# ============ DEMO 3: output current is RATIONAL in each conductance =========
# sweep one central memristor; measure current at a right-hand terminal,
# with left side driven at 1 V and right side at virtual ground (0 V).
sweep_edge = None
for k, (n1, n2, fam) in enumerate(edges):
    if n1 == (2, 2) and n2 == (3, 2):
        sweep_edge = k
assert sweep_edge is not None
gs = np.linspace(0.0, 10.0, 60)
I_out = []
meas_node = (N - 1, 2)
fixedLR = {**{n: 1.0 for n in left}, **{n: 0.0 for n in right}}
meas_pos = list(fixedLR).index(meas_node)
for gval in gs:
    g = np.ones(E); g[sweep_edge] = gval
    _, I_term, _ = solve_dirichlet(g, fixedLR)
    I_out.append(-I_term[meas_pos])  # current flowing OUT into the 0V pad
I_out = np.array(I_out)

# exact rational (Mobius) fit I(g) = (a g + b) / (c g + 1): 3 points determine it
from numpy.polynomial import polynomial as P
g0, g1, g2 = gs[1], gs[25], gs[-1]
y0, y1, y2 = np.interp([g0, g1, g2], gs, I_out)
M = np.array([[g0, 1, -g0 * y0], [g1, 1, -g1 * y1], [g2, 1, -g2 * y2]])
a_, b_, c_ = np.linalg.solve(M, [y0, y1, y2])
I_fit = (a_ * gs + b_) / (c_ * gs + 1)
print(f"\nRational-function check for I_out(g_memristor):")
print(f"  max |Mobius fit error| = {np.abs(I_fit - I_out).max():.2e}  (machine precision => exactly rational)")
lin = np.polyfit(gs, I_out, 1)
print(f"  max |best LINEAR fit error| = {np.abs(np.polyval(lin, gs) - I_out).max():.3e}  (crossbars would give 0)")

# ============ DEMO 4: interior voltages = random-walk absorption values ======
# independent physics check: harmonic function == expected boundary value
# seen by a conductance-weighted random walk (Monte Carlo, no linear algebra)
nbrs = {n: [] for n in nodes}
g_check = g_rand
for (n1, n2, fam), gk in zip(edges, g_check):
    nbrs[n1].append((n2, gk)); nbrs[n2].append((n1, gk))
v_check, _, _ = solve_dirichlet(g_check, fixed)
start = (2, 2)
vals = []
for _ in range(40000):
    n = start
    while n not in fixed:
        ns, ws = zip(*nbrs[n])
        w = np.array(ws); n = ns[rng.choice(len(ns), p=w / w.sum())]
    vals.append(fixed[n])
mc = np.mean(vals)
print(f"\nRandom-walk check at node {start}: network voltage = {v_check[idx[start]]:.4f}, "
      f"Monte-Carlo walk = {mc:.4f} (+/- {np.std(vals)/np.sqrt(len(vals)):.4f})")

# ============ DEMO 5: effective-tensor span of the three families ============
u = {fam: vec for fam, vec in
     [('b', e1), ('a', e2), ('c', e1 - e2)]}
mats = [np.outer(u[f], u[f]) / np.linalg.norm(u[f])**2 for f in 'bac']
S = np.array([[m[0, 0], m[0, 1], m[1, 1]] for m in mats])
print(f"\nSpan of {{u_k u_k^T}} for the 3 wire directions: rank {np.linalg.matrix_rank(S)} of 3"
      "  -> full symmetric 2x2 tensor space (sq. grid gives rank 2, diagonal only)")

# ================================ FIGURE =====================================
tris = []
for i in range(N - 1):
    for j in range(N - 1):
        tris.append([idx[(i, j)], idx[(i + 1, j)], idx[(i, j + 1)]])
        tris.append([idx[(i + 1, j)], idx[(i + 1, j + 1)], idx[(i, j + 1)]])
T = mtri.Triangulation(pos[:, 0], pos[:, 1], tris)

fig, axes = plt.subplots(1, 4, figsize=(19, 4.6))

def panel(ax, v, g, title):
    tp = ax.tripcolor(T, v, shading='gouraud', cmap='magma', vmin=0, vmax=1)
    for (n1, n2, fam), gk in zip(edges, g):
        p1, p2 = pos[idx[n1]], pos[idx[n2]]
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color='w',
                lw=0.4 + 1.6 * gk / g.max(), alpha=0.55)
    cs = ax.tricontour(T, v, levels=np.linspace(0.1, 0.9, 9), colors='cyan', linewidths=1.1)
    ax.scatter(pos[:, 0], pos[:, 1], s=14, c='k', zorder=5)
    ax.set_title(title, fontsize=11)
    ax.set_aspect('equal'); ax.axis('off')
    return tp

tp = panel(axes[0], v_iso, g_uniform, "uniform G: solves Laplace eq.\n(equipotentials in cyan)")
panel(axes[1], v_aniso, g_aniso, "c-family (−60°) programmed high:\nanisotropic σ — tilted equipotentials")
panel(axes[2], v_blob, g_blob, "low-G blob programmed in centre:\nfield routes around inclusion")
fig.colorbar(tp, ax=axes[2], fraction=0.04, label='node potential (V)')

axes[3].plot(gs, I_out, 'o', ms=4, color='crimson', label='tri-grid output current')
axes[3].plot(gs, I_fit, '-', color='crimson', alpha=0.5, label=r'rational $\frac{ag+b}{cg+1}$ (exact)')
axes[3].plot(gs, np.polyval(lin, gs), '--', color='gray', label='best linear (crossbar-like)')
axes[3].set_xlabel('one memristor conductance $g_{22\\to32}$ (S)')
axes[3].set_ylabel(f'output current at $V_{{b2}}$ pad (A)')
axes[3].set_title('output is a rational function of G\n(2-layer crossbar: strictly linear)', fontsize=11)
axes[3].legend(fontsize=9); axes[3].grid(alpha=0.3)

fig.suptitle('Tri-grid (3 wire families, shared triple junctions): an implicit solver, not a multiplier',
             fontsize=13, y=1.02)
fig.tight_layout()
fig.savefig('trigrid_analysis.png', dpi=150, bbox_inches='tight')
print("\nsaved trigrid_analysis.png")
