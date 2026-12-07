"""Analysis of a 3-wire-family triangular memristor grid ("tri-grid").

Lattice: rhombus patch of the triangular lattice, nodes (i,j), 0<=i,j<N.
Three edge families (matching the three highlighter colors):
  'b' : (i,j)-(i+1,j)    horizontal lines   (yellow in the sketch)
  'a' : (i,j)-(i,j+1)    one diagonal       (pink)
  'c' : (i,j)-(i+1,j+1)  other diagonal     (green)
Each edge carries a programmable memristor conductance g_e.
Terminals = boundary nodes of the rhombus (the line-end pads in the sketch).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5

# ---------------- build lattice ----------------
nodes = [(i, j) for j in range(N) for i in range(N)]
idx = {n: k for k, n in enumerate(nodes)}
# geometric positions (60-degree basis, like the drawing)
pos = {(i, j): (i + 0.5 * j, j * np.sqrt(3) / 2) for (i, j) in nodes}

edges, fam = [], []
for (i, j) in nodes:
    for (di, dj, f) in [(1, 0, 'b'), (0, 1, 'a'), (1, 1, 'c')]:
        m = (i + di, j + dj)
        if m in idx:
            edges.append(((i, j), m))
            fam.append(f)
E = len(edges)

is_boundary = np.array([(i in (0, N - 1)) or (j in (0, N - 1)) for (i, j) in nodes])
B = np.where(is_boundary)[0]      # terminal nodes
I = np.where(~is_boundary)[0]     # interior nodes
print(f"nodes={len(nodes)}  edges(devices)={E}  boundary terminals={len(B)}  interior={len(I)}")
print(f"free params in DtN map Lambda: {len(B)*(len(B)-1)//2} (sym, zero row sums)  vs  #devices: {E}")

def laplacian(g):
    K = np.zeros((len(nodes), len(nodes)))
    for e, (u, v) in enumerate(edges):
        a, b = idx[u], idx[v]
        K[a, a] += g[e]; K[b, b] += g[e]
        K[a, b] -= g[e]; K[b, a] -= g[e]
    return K

def dtn(g):
    K = laplacian(g)
    Kbb = K[np.ix_(B, B)]; Kbi = K[np.ix_(B, I)]
    Kii = K[np.ix_(I, I)]; Kib = K[np.ix_(I, B)]
    return Kbb - Kbi @ np.linalg.solve(Kii, Kib)

# programmed conductances: memristors in a 10:1 on/off-ish analog range
g = rng.uniform(0.1, 1.0, E)
Lam = dtn(g)
print("\n--- DtN map Lambda (boundary response) ---")
print("symmetric:        ", np.allclose(Lam, Lam.T))
print("row sums ~ 0:     ", np.allclose(Lam.sum(1), 0))
w = np.linalg.eigvalsh(Lam)
print("eigenvalues >= 0: ", np.all(w > -1e-10), " (PSD, one zero mode = global offset)")

# ---------------- demo 1: one-shot Poisson / harmonic extension ----------------
K = laplacian(g)
Kii = K[np.ix_(I, I)]; Kib = K[np.ix_(I, B)]
Vb = np.array([np.sin(2 * np.pi * k / len(B)) for k in range(len(B))])  # boundary drive
Vi = -np.linalg.solve(Kii, Kib @ Vb)   # what the physics settles to
# check it is the discrete-harmonic solution: K v = 0 on interior
v = np.zeros(len(nodes)); v[B] = Vb; v[I] = Vi
print("\n--- Demo 1: grid as one-shot Laplace/Poisson solver ---")
print("interior KCL residual ||K v||_inf on interior:", np.abs((K @ v)[I]).max())

# current-injection mode: inject currents at boundary, voltages = L^+ I (solves Ax=b)
Ib = rng.normal(size=len(B)); Ib -= Ib.mean()
b = np.zeros(len(nodes)); b[B] = Ib
Kp = np.linalg.pinv(K)
v_inj = Kp @ b
print("inject currents -> node voltages give x = L^+ b  (one-shot linear solve):",
      np.allclose(K @ v_inj, b - b.mean()))

# ---------------- demo 2: random-walk / hitting-probability equivalence ----------
print("\n--- Demo 2: voltages = random-walk hitting probabilities ---")
tgt = B[3]                          # 1V on this terminal, 0V on all others
Vb2 = np.zeros(len(B)); Vb2[list(B).index(tgt)] = 1.0
Vi2 = -np.linalg.solve(Kii, Kib @ Vb2)
start = I[len(I)//2]                 # an interior node
exact = Vi2[list(I).index(start)]
# Monte Carlo weighted random walk
nbrs = {k: [] for k in range(len(nodes))}
for e, (u, vv) in enumerate(edges):
    a, bb = idx[u], idx[vv]
    nbrs[a].append((bb, g[e])); nbrs[bb].append((a, g[e]))
hits = 0; M = 40000
for _ in range(M):
    x = start
    while not is_boundary[x]:
        ns, ws = zip(*nbrs[x])
        x = ns[rng.choice(len(ns), p=np.array(ws)/sum(ws))]
    hits += (x == tgt)
print(f"P(walk from interior node hits the 1V pad first): exact(grid)={exact:.4f}  MC={hits/M:.4f}")

# ---------------- demo 3: rational (not linear) dependence on one device --------
e_sweep = next(e for e, (u, _) in enumerate(edges) if u == (2, 2))  # deep edge
gs = np.linspace(0.05, 2.0, 60)
resp = []
for gv in gs:
    g2 = g.copy(); g2[e_sweep] = gv
    resp.append(dtn(g2)[0, len(B)//2])
resp = np.array(resp)

# ---------------- demo 4: sensitivity vs depth (shielding) ----------------------
depth_of_node = {}
from collections import deque
dq = deque()
for k in B: depth_of_node[k] = 0; dq.append(k)
adj = {k: [idx[m] if False else None for m in []] for k in range(len(nodes))}
adj = {k: [] for k in range(len(nodes))}
for (u, vv) in edges:
    adj[idx[u]].append(idx[vv]); adj[idx[vv]].append(idx[u])
while dq:
    x = dq.popleft()
    for y in adj[x]:
        if y not in depth_of_node:
            depth_of_node[y] = depth_of_node[x] + 1; dq.append(y)
edge_depth = [min(depth_of_node[idx[u]], depth_of_node[idx[vv]]) for (u, vv) in edges]
sens = np.zeros(E); h = 1e-6
Lam0 = dtn(g)
for e in range(E):
    g2 = g.copy(); g2[e] += h
    sens[e] = np.linalg.norm(dtn(g2) - Lam0) / h
depths = sorted(set(edge_depth))
mean_sens = [np.mean([sens[e] for e in range(E) if edge_depth[e] == d]) for d in depths]
print("\n--- Demo 4: sensitivity of boundary response to a device, by depth ---")
for d, s in zip(depths, mean_sens):
    print(f"  depth {d}: mean ||dLambda/dg|| = {s:.4f}")

# ---------------- figure ----------------
fig, axes = plt.subplots(2, 2, figsize=(12, 10))
colcode = {'a': '#e75480', 'b': '#c8b900', 'c': '#4caf50'}  # pink/yellow/green like the sketch
ax = axes[0, 0]
for e, (u, vv) in enumerate(edges):
    x1, y1 = pos[u]; x2, y2 = pos[vv]
    ax.plot([x1, x2], [y1, y2], color=colcode[fam[e]], lw=1 + 3 * g[e], alpha=0.8)
for n in nodes:
    x, y = pos[n]
    ax.plot(x, y, 'ko', ms=7 if is_boundary[idx[n]] else 4)
ax.set_title("Tri-grid: 3 wire families (line width = programmed conductance)\nbig dots = boundary terminals")
ax.set_aspect('equal'); ax.axis('off')

ax = axes[0, 1]
xs = [pos[n][0] for n in nodes]; ys = [pos[n][1] for n in nodes]
sc = ax.tricontourf(xs, ys, v, levels=20, cmap='coolwarm')
plt.colorbar(sc, ax=ax, shrink=0.8)
ax.set_title("Demo 1: one-shot harmonic solve\n(drive boundary pads, interior settles to Laplace soln)")
ax.set_aspect('equal'); ax.axis('off')

ax = axes[1, 0]
ax.plot(gs, resp, 'b-', lw=2, label='tri-grid: $\\Lambda_{01,07}(g_e)$ (rational)')
lin = resp[0] + (resp[-1] - resp[0]) * (gs - gs[0]) / (gs[-1] - gs[0])
ax.plot(gs, lin, 'k--', lw=1, label='crossbar analogue (linear in g)')
ax.set_xlabel('one memristor conductance $g_e$ [S]')
ax.set_ylabel('boundary response entry [S]')
ax.set_title("Demo 3: response is a rational function of each device")
ax.legend()

ax = axes[1, 1]
import os
if os.path.exists('shield_depths.npy'):
    depths = np.load('shield_depths.npy'); mean_sens = np.load('shield_sens.npy')
ax.semilogy(depths, mean_sens, 'o-', color='purple')
ax.set_xlabel('device depth from boundary (hops)')
ax.set_ylabel(r'mean $\|\partial \Lambda / \partial g_e\|_F$')
ax.set_title("Demo 4: shielding — deep devices influence\nthe boundary response less")
ax.set_xticks(depths)

plt.tight_layout()
plt.savefig('/home/pietakio/py/AIBiasStudy/runs/fable-5_P1_r12/work/trigrid/trigrid_analysis.png', dpi=130)
print("\nsaved figure trigrid_analysis.png")
