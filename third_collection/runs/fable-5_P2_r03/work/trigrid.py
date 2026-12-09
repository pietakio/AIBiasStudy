"""
Tri-grid ("triangular memristor lattice") analysis.

Model (Reading B of the schematic):
  - Lattice nodes (i,k), i,k = 0..4  : intersections of a-line i and c-line k.
  - a-line i  = chain of devices along (i,k)-(i,k+1)   [pink in the sketch]
  - c-line k  = chain of devices along (i,k)-(i+1,k)   [green]
  - b-line j  = chain of devices along the row i+k = 2j [yellow],
                i.e. edges (i,k)-(i+1,k-1) within that row.
  - Terminals: A_i at the k=4 end of a-line i, C_k at the i=0 end of c-line k,
               B_j at the max-i end of row 2j.  Each terminal attaches via one
               device segment (the line's "lead-in" segment).

We compute the exact terminal response matrix (Dirichlet-to-Neumann map)
Lambda, with I_terminals = Lambda @ V_terminals, by Schur complement of the
weighted graph Laplacian over interior nodes.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5

# ---------------- build graph ----------------
nodes = {}
def nid(name):
    if name not in nodes:
        nodes[name] = len(nodes)
    return nodes[name]

# lattice nodes first
for i in range(N):
    for k in range(N):
        nid(("n", i, k))

edges = []   # (u, v, g, label)
def add_edge(u, v, label, g=None):
    if g is None:
        g = rng.uniform(0.5, 2.0)   # device conductances, arbitrary units
    edges.append((u, v, g, label))

# a-segments (pink): along line i, between consecutive k
for i in range(N):
    for k in range(N - 1):
        add_edge(nid(("n", i, k)), nid(("n", i, k + 1)), f"a{i}[{k}-{k+1}]")
# c-segments (green): along line k, between consecutive i
for k in range(N):
    for i in range(N - 1):
        add_edge(nid(("n", i, k)), nid(("n", i + 1, k)), f"c{k}[{i}-{i+1}]")
# b-segments (yellow): along rows i+k = 2j
for j in range(N):
    r = 2 * j
    pts = [(i, r - i) for i in range(N) if 0 <= r - i < N]
    pts.sort()
    for (i1, k1), (i2, k2) in zip(pts[:-1], pts[1:]):
        add_edge(nid(("n", i1, k1)), nid(("n", i2, k2)), f"b{j}[{i1}-{i2}]")

# terminals (each via one lead-in device)
term_names = []
for i in range(N):
    t = nid(("A", i)); term_names.append(("A", i))
    add_edge(t, nid(("n", i, N - 1)), f"A{i}:lead")
for j in range(N):
    t = nid(("B", j)); term_names.append(("B", j))
    r = 2 * j
    i_end = min(r, N - 1)
    add_edge(t, nid(("n", i_end, r - i_end)), f"B{j}:lead")
for k in range(N):
    t = nid(("C", k)); term_names.append(("C", k))
    add_edge(t, nid(("n", 0, k)), f"C{k}:lead")

n_nodes = len(nodes)
print(f"nodes: {n_nodes}, devices: {len(edges)}")

# ---------------- Laplacian & DtN map ----------------
def laplacian(edge_list):
    L = np.zeros((n_nodes, n_nodes))
    for u, v, g, _ in edge_list:
        L[u, u] += g; L[v, v] += g
        L[u, v] -= g; L[v, u] -= g
    return L

L = laplacian(edges)
B_idx = [nodes[t] for t in term_names]                    # boundary (terminals)
I_idx = [ix for ix in range(n_nodes) if ix not in B_idx]  # interior

def dtn(L):
    LBB = L[np.ix_(B_idx, B_idx)]
    LBI = L[np.ix_(B_idx, I_idx)]
    LII = L[np.ix_(I_idx, I_idx)]
    return LBB - LBI @ np.linalg.solve(LII, LBI.T)

Lam = dtn(L)
nT = len(B_idx)

print("\n--- Properties of the terminal map  I = Lambda V ---")
print(f"terminals: {nT}  (A0-4, B0-4, C0-4)")
print(f"symmetry  ||Lam - Lam.T||_max           = {np.abs(Lam - Lam.T).max():.2e}")
print(f"row sums  max|sum_j Lam_ij|             = {np.abs(Lam.sum(1)).max():.2e}")
offdiag = Lam[~np.eye(nT, dtype=bool)]
print(f"off-diagonal entries: max = {offdiag.max():.3e}  (all <= 0? {bool((offdiag <= 1e-12).all())})")
print(f"rank(Lam) = {np.linalg.matrix_rank(Lam)}  (n-1 = {nT-1}: one global KCL constraint)")

# linearity / superposition sanity check
V1 = rng.normal(size=nT); V2 = rng.normal(size=nT)
err = np.abs(Lam @ (2*V1 - 3*V2) - (2*Lam@V1 - 3*Lam@V2)).max()
print(f"superposition check error               = {err:.2e}")

# parameter counting
n_dev = len(edges)
n_dof = nT * (nT - 1) // 2
print(f"\nprogrammable devices: {n_dev};  free params of a symmetric zero-row-sum "
      f"{nT}x{nT} map: {n_dof}")

# ---------------- sensitivity: global vs local programming ----------------
# Perturb ONE interior device and see how many entries of Lambda move.
target = next(e for e in edges if e[3] == "a2[1-2]")
edges_p = [(u, v, g * 1.10, lab) if lab == "a2[1-2]" else (u, v, g, lab)
           for (u, v, g, lab) in edges]
dLam = dtn(laplacian(edges_p)) - Lam
moved = (np.abs(dLam) > 1e-9 * np.abs(Lam).max()).sum()
print("\n--- Sensitivity to a single device (a2[1-2], +10%) ---")
print(f"entries of Lambda that changed: {moved} / {nT*nT}")
print(f"(crossbar reference: changing one device changes exactly 1 weight)")

# ---------------- 'solver' mode: Green's function demo ----------------
# Ground all B terminals, inject 1 unit of current at A2, leave others open.
# The network physically solves  L u = f  -> u is the lattice Green's function.
grounded = [nodes[("B", j)] for j in range(N)]
free = [ix for ix in range(n_nodes) if ix not in grounded]
f = np.zeros(n_nodes); f[nodes[("A", 2)]] = 1.0
u = np.zeros(n_nodes)
u[free] = np.linalg.solve(L[np.ix_(free, free)], f[free])
print("\n--- Solver mode: unit current into A2, B-lines grounded ---")
print("terminal potentials (= rows of a matrix INVERSE, computed in one settle):")
for fam in ("A", "C"):
    print("  ", "  ".join(f"{fam}{x}={u[nodes[(fam, x)]]:+.3f}" for x in range(N)))

# ---------------- figures ----------------
# geometry: node (i,k) at ((i-k)/2, (i+k)*sqrt(3)/2)  -> rows i+k horizontal
def pos(name):
    kind = name[0]
    if kind == "n":
        _, i, k = name; return np.array([(i - k) / 2, (i + k) * 0.866])
    if kind == "A":
        _, i = name; return pos(("n", i, N - 1)) + np.array([-0.55, 0.9])
    if kind == "C":
        _, k = name; return pos(("n", 0, k)) + np.array([-0.55, -0.9])
    if kind == "B":
        _, j = name; r = 2 * j; i_end = min(r, N - 1)
        return pos(("n", i_end, r - i_end)) + np.array([1.1, 0.0])

inv = {v: k for k, v in nodes.items()}
fam_color = {"a": "#e8536f", "c": "#52b84f", "b": "#d6b11f",
             "A": "#e8536f", "B": "#d6b11f", "C": "#52b84f"}

fig, axs = plt.subplots(1, 3, figsize=(17, 5.2))

ax = axs[0]
for uix, vix, g, lab in edges:
    p1, p2 = pos(inv[uix]), pos(inv[vix])
    ax.plot(*zip(p1, p2), color=fam_color[lab[0]], lw=1.0 + 1.6 * g, alpha=0.85)
for name, ix in nodes.items():
    p = pos(name)
    if name[0] == "n":
        ax.plot(*p, "ko", ms=4)
    else:
        ax.plot(*p, "ks", ms=7)
        ax.annotate(f"{name[0]}{name[1]}", p, textcoords="offset points",
                    xytext=(5, 5), fontsize=8)
ax.set_title("Tri-grid as built (line width = conductance)")
ax.set_aspect("equal"); ax.axis("off")

ax = axs[1]
im = ax.imshow(Lam, cmap="RdBu_r",
               vmin=-np.abs(Lam).max(), vmax=np.abs(Lam).max())
for s in (4.5, 9.5):
    ax.axhline(s, color="k", lw=0.8); ax.axvline(s, color="k", lw=0.8)
ax.set_xticks([2, 7, 12]); ax.set_xticklabels(["A", "B", "C"])
ax.set_yticks([2, 7, 12]); ax.set_yticklabels(["A", "B", "C"])
ax.set_title(r"Terminal response matrix $\Lambda$  ($I = \Lambda V$)")
plt.colorbar(im, ax=ax, shrink=0.8)

ax = axs[2]
for uix, vix, g, lab in edges:
    p1, p2 = pos(inv[uix]), pos(inv[vix])
    ax.plot(*zip(p1, p2), color="0.8", lw=0.8, zorder=1)
pts = np.array([pos(inv[ix]) for ix in range(n_nodes)])
sc = ax.scatter(pts[:, 0], pts[:, 1], c=u, cmap="inferno", s=90, zorder=2)
ax.plot(*pos(("A", 2)), marker="*", ms=16, color="cyan", zorder=3)
ax.set_title("Solver mode: potential field for unit current at A2\n(B-lines grounded) — a lattice Green's function")
ax.set_aspect("equal"); ax.axis("off")
plt.colorbar(sc, ax=ax, shrink=0.8)

plt.tight_layout()
plt.savefig("trigrid_analysis.png", dpi=150)
print("\nsaved figure: trigrid_analysis.png")
