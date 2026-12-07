"""
Tri-grid memristor network: full nodal-analysis simulation (no idealized shortcuts).

Case 1: three wire families a, b, c kept electrically separate at crossings,
        with pairwise memristor arrays G_ab, G_bc, G_ca.
Case 2: shared-node triangular resistive mesh -> solves a Poisson problem.
"""
import numpy as np

rng = np.random.default_rng(42)
N = 4  # lines per family

# Random memristor conductance arrays (in mS range, all positive = passive)
Gab = rng.uniform(0.1, 1.0, (N, N))   # between a_i and b_j
Gbc = rng.uniform(0.1, 1.0, (N, N))   # between b_j and c_k
Gca = rng.uniform(0.1, 1.0, (N, N))   # between c_k and a_i

def solve_trigrid(Va=None, Vb=None, Vc=None):
    """
    Full MNA solve. Each family node is either voltage-driven (value given)
    or held at virtual ground 0.0 by a TIA (we model virtual ground as a
    driven 0V node and report the current the TIA must sink).
    Returns currents flowing INTO each line's terminal from the network.
    Here every node is pinned (driven or virtual ground), so currents are direct sums.
    To be strict, we assemble the full 3N x 3N conductance (Laplacian) matrix
    and compute I = L @ V -- no assumption that cross-arrays decouple.
    """
    V = np.concatenate([Va, Vb, Vc])
    L = np.zeros((3*N, 3*N))
    def stamp(G, offs_p, offs_q):
        for p in range(N):
            for q in range(N):
                g = G[p, q]
                P, Q = offs_p + p, offs_q + q
                L[P, P] += g; L[Q, Q] += g
                L[P, Q] -= g; L[Q, P] -= g
    stamp(Gab, 0, N)        # a-b crossings
    stamp(Gbc, N, 2*N)      # b-c crossings
    stamp(Gca, 2*N, 0)      # c-a crossings
    I = L @ V               # current injected at each pinned node
    return I[:N], I[N:2*N], I[2*N:]

print("=" * 70)
print("CASE 1: separate-node tri-crossbar (three interleaved arrays)")
print("=" * 70)

# --- Experiment 1: drive a, virtual-ground b and c => TWO simultaneous MVMs
Va = rng.uniform(-1, 1, N)
Ia, Ib, Ic = solve_trigrid(Va=Va, Vb=np.zeros(N), Vc=np.zeros(N))
# Currents flowing out of b and c terminals (into TIAs): -I at pinned 0V nodes
out_b = -Ib
out_c = -Ic
print("\n[1] Drive a, read b AND c simultaneously (b,c at virtual ground):")
print("    I_b vs Gab^T Va   max err:", np.max(np.abs(out_b - Gab.T @ Va)))
print("    I_c vs Gca  Va    max err:", np.max(np.abs(out_c - Gca @ Va)))
print("    -> G_bc array is inert (0V across it). One input, two matrices, one shot.")

# --- Experiment 2: transpose access: drive b instead, read a
Vb = rng.uniform(-1, 1, N)
Ia, Ib, Ic = solve_trigrid(Va=np.zeros(N), Vb=Vb, Vc=np.zeros(N))
print("\n[2] Drive b, read a => transpose of the same stored matrix:")
print("    I_a vs Gab Vb     max err:", np.max(np.abs(-Ia - Gab @ Vb)))
print("    (forward pass W x and backward pass W^T delta from ONE array)")

# --- Experiment 3: drive a AND c, read b => fused sum of two MVMs
Va = rng.uniform(-1, 1, N); Vc = rng.uniform(-1, 1, N)
Ia, Ib, Ic = solve_trigrid(Va=Va, Vb=np.zeros(N), Vc=Vc)
pred = Gab.T @ Va + Gbc @ Vc
print("\n[3] Drive a and c, read b => I_b = Gab^T Va + Gbc Vc (block MVM):")
print("    max err:", np.max(np.abs(-Ib - pred)))
print("    Set Vc = all-ones => Gbc column acts as a built-in BIAS vector.")

# --- Experiment 4: what you CANNOT get -- bilinear products
# If I_b contained a term ~ (Va * Vc) elementwise, doubling both inputs would
# quadruple that term. Check pure linearity:
Ia2, Ib2, Ic2 = solve_trigrid(Va=2*Va, Vb=np.zeros(N), Vc=2*Vc)
print("\n[4] Scale both inputs x2: output scales x",
      np.round(np.max(np.abs(Ib2/Ib)), 6), "(exactly 2 => no bilinear term,")
print("    a passive tri-grid cannot compute tensor products T_ijk x_i z_j)")

print()
print("=" * 70)
print("CASE 2: shared-node triangular MESH -> one-shot Poisson/Laplace solver")
print("=" * 70)

# Build a triangular lattice: nodes on a triangular grid, edges in 3 directions
M = 14  # lattice size
nodes = {}
coords = []
for r in range(M):
    for q in range(M):
        nodes[(q, r)] = len(coords)
        coords.append((q + 0.5*r, r*np.sqrt(3)/2))  # triangular geometry
coords = np.array(coords)
nn = len(coords)

edges = []
for r in range(M):
    for q in range(M):
        for dq, dr in [(1,0),(0,1),(-1,1)]:  # the 3 line directions of the tri-grid
            if (q+dq, r+dr) in nodes:
                edges.append((nodes[(q,r)], nodes[(q+dq, r+dr)]))

g_edge = rng.uniform(0.8, 1.2, len(edges))   # programmable memristive edge weights
L = np.zeros((nn, nn))
for (u, v), g in zip(edges, g_edge):
    L[u,u]+=g; L[v,v]+=g; L[u,v]-=g; L[v,u]-=g

# Inject current: +1 at one interior node, -1 at another (source/sink),
# ground node 0. Physics then SOLVES L V = I_inj  (i.e., V = L^{-1} I).
I_inj = np.zeros(nn)
src = nodes[(3, 3)]; snk = nodes[(10, 10)]
I_inj[src] = +1.0; I_inj[snk] = -1.0
# Ground reference: delete node 0 row/col
keep = np.arange(1, nn)
V = np.zeros(nn)
V[keep] = np.linalg.solve(L[np.ix_(keep, keep)], I_inj[keep])

print(f"\nMesh: {nn} nodes, {len(edges)} memristive edges (3 directions = your 3 line families)")
print("Injected +1/-1 current; node voltages = L^{-1} I  -- the network INVERTS")
print("its own conductance matrix instantaneously (RC settling time, not O(n^3) flops).")
res = L @ V - I_inj
res[0] = 0  # ground node absorbs reference current
print("KCL residual (should be ~0 except at ground):", np.max(np.abs(res[keep])))

# Save a figure: potential field on the mesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.tri as mtri

fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))

# Left: schematic of case-1 result as a bar check
ax = axes[0]
labels = ["I_b err\n(Gab^T Va)", "I_c err\n(Gca Va)", "I_b err\n(fused MVM)"]
Va1 = rng.uniform(-1,1,N)
_, Ib1, Ic1 = solve_trigrid(Va=Va1, Vb=np.zeros(N), Vc=np.zeros(N))
errs = [np.max(np.abs(-Ib1 - Gab.T@Va1)), np.max(np.abs(-Ic1 - Gca@Va1)),
        np.max(np.abs(-Ib - pred))]
ax.bar(labels, [max(e, 1e-18) for e in errs], color=["#e07a5f","#81b29a","#f2cc8f"])
ax.set_yscale("log"); ax.set_ylim(1e-18, 1)
ax.set_ylabel("max |error| (log scale)")
ax.set_title("Case 1: tri-crossbar one-shot ops\n(errors at machine precision)")

# Right: mesh potential
ax = axes[1]
triang = mtri.Triangulation(coords[:,0], coords[:,1])
tpc = ax.tripcolor(triang, V, shading="gouraud", cmap="RdBu_r")
ax.plot(*coords[src], "k^", ms=9, label="+I source")
ax.plot(*coords[snk], "kv", ms=9, label="-I sink")
cs = ax.tricontour(triang, V, levels=14, colors="k", linewidths=0.5, alpha=0.5)
fig.colorbar(tpc, ax=ax, label="node voltage")
ax.set_aspect("equal"); ax.legend(loc="upper left")
ax.set_title("Case 2: shared-node tri-mesh\n= analog Poisson solver (V = L$^{-1}$I)")
plt.tight_layout()
plt.savefig("trigrid_results.png", dpi=130)
print("\nSaved figure: trigrid_results.png")
