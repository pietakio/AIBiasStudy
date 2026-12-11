"""
Analysis of the 'tri-grid' memristive network (Reading A):
a triangular lattice of memristive edges, three line families (a, b, c),
each line brought out to one external terminal, as in the hand drawing.

We compute the terminal response matrix (Dirichlet-to-Neumann map)
Lambda:  I_terminals = Lambda @ V_terminals
and study its structure and tunability, then two functional demos.
"""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)

# ---------- geometry: hexagonal patch of the triangular lattice ----------
# cube coordinates (x,y,z), x+y+z=0, max|.| <= r  -> 2r+1 lines per family
def hex_nodes(r):
    pts = []
    for x in range(-r, r + 1):
        for y in range(-r, r + 1):
            z = -x - y
            if abs(z) <= r:
                pts.append((x, y, z))
    return pts

EX = np.array([1.0, 0.0])
EY = np.array([-0.5, np.sqrt(3) / 2])
EZ = np.array([-0.5, -np.sqrt(3) / 2])

def pos2d(c):
    p = c[0] * EX + c[1] * EY + c[2] * EZ
    # rotate -90 deg so constant-x lines (family b) are horizontal, like figure
    return np.array([p[1], -p[0]])

# families: b = const x (horizontal, terminals right)
#           a = const y (down-right, terminals top)      [pink in figure]
#           c = const z (down-left, terminals bottom)    [green in figure]
DIRS = {(1, -1, 0): 'c', (0, 1, -1): 'b', (1, 0, -1): 'a'}  # edge directions
# note: an edge along (0,1,-1) keeps x constant -> lies ON a b-line, etc.
EDGE_FAMILY = {(1, -1, 0): 'z-line(c)', (0, 1, -1): 'x-line(b)', (1, 0, -1): 'y-line(a)'}

def build_network(r, stub_len=1.6):
    nodes = hex_nodes(r)
    idx = {c: i for i, c in enumerate(nodes)}
    edges, efam = [], []
    for c in nodes:
        for d in DIRS:
            n = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
            if n in idx and idx[n] > idx[c]:
                edges.append((idx[c], idx[n]))
                efam.append(DIRS[d])
    P = np.array([pos2d(c) for c in nodes])

    # one external terminal per line (15 lines for r=2)
    terminals = []  # (name, attach_node_index, terminal_position)
    fams = [('b', 0, np.array([1.0, 0.0])),   # const-x lines, exit right
            ('a', 1, np.array([0.5, 1.0])),   # const-y lines, exit top
            ('c', 2, np.array([-0.5, -1.0]))] # const-z lines, exit bottom-left
    for fam, coord, outdir in fams:
        for k in range(-r, r + 1):
            line = [c for c in nodes if c[coord] == k]
            pts = np.array([pos2d(c) for c in line])
            score = pts @ outdir
            end = line[int(np.argmax(score))]
            tpos = pos2d(end) + stub_len * outdir / np.linalg.norm(outdir)
            terminals.append((f"{fam}{k + r}", idx[end], tpos))
    return nodes, idx, edges, efam, P, terminals

r = 2
nodes, idx, edges, efam, P, terminals = build_network(r)
n_lattice = len(nodes)
n_term = len(terminals)

# append terminal nodes & stub edges
all_pos = list(P) + [t[2] for t in terminals]
all_edges = list(edges)
stub_start = len(all_edges)
for ti, (name, attach, tpos) in enumerate(terminals):
    all_edges.append((attach, n_lattice + ti))
N = n_lattice + n_term
term_idx = np.arange(n_lattice, N)
int_idx = np.arange(n_lattice)
n_edges = len(all_edges)

print(f"hex patch r={r}: {n_lattice} lattice nodes, {len(edges)} lattice edges")
print(f"{n_term} terminals (5 per family) -> total programmable conductances = {n_edges}")

def laplacian(g):
    L = np.zeros((N, N))
    for (i, j), gij in zip(all_edges, g):
        L[i, i] += gij; L[j, j] += gij
        L[i, j] -= gij; L[j, i] -= gij
    return L

def dtn(g):
    L = laplacian(g)
    A = L[np.ix_(term_idx, term_idx)]
    B = L[np.ix_(term_idx, int_idx)]
    C = L[np.ix_(int_idx, int_idx)]
    return A - B @ np.linalg.solve(C, B.T)

g0 = rng.uniform(0.5, 1.5, n_edges)
Lam = dtn(g0)

print("\n--- structure of the terminal response Lambda (15x15) ---")
print("max |Lambda - Lambda^T|      :", np.max(np.abs(Lam - Lam.T)))
print("max |row sum|                :", np.max(np.abs(Lam.sum(axis=1))))
A_, B_, C_ = slice(5, 10), slice(0, 5), slice(10, 15)  # terminal order: b0-4, a0-4, c0-4
# terminals list order: b then a then c -> b:0-4, a:5-9, c:10-14
Lab = Lam[0:5, 5:10]    # b-currents from a-voltages
Laa = Lam[5:10, 5:10]
print("a->b transfer block (5x5), is it symmetric itself? max|Lab-Lab^T| =",
      np.max(np.abs(Lab - Lab.T)))
print("within-family coupling a->a off-diagonals, max |.| =",
      np.max(np.abs(Laa - np.diag(np.diag(Laa)))))

# ---------- tunability: Jacobian of Lambda w.r.t. conductances ----------
iu = np.triu_indices(n_term, k=1)          # 105 independent off-diag entries
def f(g): return dtn(g)[iu]
m = len(iu[0])
J = np.zeros((m, n_edges))
eps = 1e-6
for e in range(n_edges):
    gp = g0.copy(); gp[e] += eps
    gm = g0.copy(); gm[e] -= eps
    J[:, e] = (f(gp) - f(gm)) / (2 * eps)
sv = np.linalg.svd(J, compute_uv=False)
rank = int(np.sum(sv > sv[0] * 1e-9))
print(f"\n--- tunability ---")
print(f"independent entries in Lambda (15x15 sym, zero row sum): {m}")
print(f"programmable conductances: {n_edges}")
print(f"rank of d(Lambda)/d(g) Jacobian: {rank}")
print(f"-> achievable response maps form a {rank}-dim manifold inside {m}-dim space")

# can the single a->b block (25 entries) be steered freely (locally)?
mask = np.zeros((n_term, n_term), bool); mask[0:5, 5:10] = True
sel = mask[iu]
J_ab = J[sel, :]
sv2 = np.linalg.svd(J_ab, compute_uv=False)
rank_ab = int(np.sum(sv2 > sv2[0] * 1e-9))
print(f"rank of Jacobian restricted to the 25-entry a->b block: {rank_ab} / 25")

# ---------- demo 1: resistive smoothing (silicon-retina mode) ---------------
# each lattice node receives a noisy 'pixel' through a coupling conductance gs;
# the tri-grid relaxes to the regularized (smoothed) field in one settling time
scene = np.array([0.5 * p[0] + 0.3 * p[1] for p in P])       # clean image: ramp
noise = rng.normal(0, 0.35, n_lattice)
Vin = scene + noise
gs = 5.0                                                      # data-coupling conductance
Llat = np.zeros((n_lattice, n_lattice))                       # lattice edges only
for (i, j), gij in zip(edges, g0[:len(edges)]):
    Llat[i, i] += gij; Llat[j, j] += gij; Llat[i, j] -= gij; Llat[j, i] -= gij
Vint = np.linalg.solve(Llat + gs * np.eye(n_lattice), gs * Vin)  # smoothed field

fig, ax = plt.subplots(1, 3, figsize=(17, 6))
vmin, vmax = scene.min() - 0.5, scene.max() + 0.5
panels = [("tri-grid network (15 terminals)", None),
          ("noisy input image (per-node)", Vin),
          ("grid output: smoothed field", Vint)]
colors = {'a': '#e06080', 'b': '#c8a800', 'c': '#50a050'}
for k, (title, field) in enumerate(panels):
    a = ax[k]
    for (i, j), fam in zip(edges, efam):
        a.plot(*zip(P[i], P[j]), color=colors[fam], lw=2, zorder=1)
    if field is None:
        for ti, (name, attach, tpos) in enumerate(terminals):
            a.plot(*zip(P[attach], tpos), color=colors[name[0]], lw=2, zorder=1)
            a.scatter(*tpos, c='k', s=90, zorder=2)
            a.annotate(name, tpos, textcoords="offset points", xytext=(6, 6), fontsize=9)
        a.scatter(P[:, 0], P[:, 1], c='k', s=60, zorder=2)
    else:
        sc = a.scatter(P[:, 0], P[:, 1], c=field, cmap='coolwarm', s=240, zorder=2,
                       edgecolors='k', vmin=vmin, vmax=vmax)
        plt.colorbar(sc, ax=a, shrink=0.7, label='node voltage')
    a.set_title(title); a.set_aspect('equal'); a.axis('off')
plt.tight_layout()
plt.savefig('fig_trigrid_dtn.png', dpi=140)
print("\nsaved fig_trigrid_dtn.png")
print("rms error of noisy input vs clean scene :",
      np.sqrt(np.mean((Vin - scene) ** 2)).round(3))
print("rms error of grid output vs clean scene :",
      np.sqrt(np.mean((Vint - scene) ** 2)).round(3))

# ---------- demo 2: memristive adaptation -> shortest-path (Physarum) --------
r2 = 4
nodes2 = hex_nodes(r2)
idx2 = {c: i for i, c in enumerate(nodes2)}
edges2, lengths2 = [], []
for c in nodes2:
    for d in DIRS:
        n = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
        if n in idx2 and idx2[n] > idx2[c]:
            edges2.append((idx2[c], idx2[n]))
P2 = np.array([pos2d(c) for c in nodes2])
lengths2 = rng.uniform(1.0, 2.0, len(edges2))      # heterogeneous 'costs'
D = np.ones(len(edges2))                            # memristor states
src = idx2[(-r2, r2, 0)]; snk = idx2[(r2, -r2, 0)]  # opposite corners
f_ext = np.zeros(len(nodes2)); f_ext[src] = 1.0; f_ext[snk] = -1.0

for step in range(400):
    g = D / lengths2
    L2 = np.zeros((len(nodes2),) * 2)
    for (i, j), gij in zip(edges2, g):
        L2[i, i] += gij; L2[j, j] += gij; L2[i, j] -= gij; L2[j, i] -= gij
    L2[snk, :] = 0; L2[snk, snk] = 1.0  # ground the sink
    rhs = f_ext.copy(); rhs[snk] = 0
    u = np.linalg.solve(L2, rhs)
    Q = np.abs(g * np.array([u[i] - u[j] for i, j in edges2]))
    D = 0.95 * D + 0.05 * Q                          # memristive reinforcement

fig2, a = plt.subplots(figsize=(7.5, 7))
for (i, j), d in zip(edges2, D):
    a.plot(*zip(P2[i], P2[j]), color='k', lw=0.3 + 7 * d, alpha=min(1, 0.15 + 2 * d),
           solid_capstyle='round')
a.scatter(*P2[src], c='g', s=160, zorder=3, label='current in')
a.scatter(*P2[snk], c='r', s=160, zorder=3, label='current out')
a.set_title('memristive tri-grid after adaptation:\nconductance concentrates on the minimum-cost path')
a.legend(); a.set_aspect('equal'); a.axis('off')
plt.tight_layout()
plt.savefig('fig_physarum.png', dpi=140)
print("saved fig_physarum.png")
print("fraction of total conductance on top-10% strongest edges:",
      round(np.sort(D)[-len(D)//10:].sum() / D.sum(), 3))
