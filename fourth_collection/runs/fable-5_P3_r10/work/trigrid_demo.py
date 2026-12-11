"""Tri-grid (3-wire-family) resistive network demos.

Part A: tripartite 'tri-crossbar' (insulated line families, pairwise devices)
  A1: fused two-input matvec  I_a = G_ab V_b + G_ac V_c
  A2: floating middle family -> fused TWO-LAYER computation in one step
Part B: shared-node triangular mesh -> solves Laplace's equation (L v = i)
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.tri as mtri

rng = np.random.default_rng(7)

# ---------------- Part A: tripartite tri-crossbar ----------------
Na, Nb, Nc = 5, 6, 4
G_ab = rng.uniform(0.1, 1.0, (Na, Nb))   # conductances (memristor states)
G_ac = rng.uniform(0.1, 1.0, (Na, Nc))
G_bc = rng.uniform(0.1, 1.0, (Nb, Nc))

N = Na + Nb + Nc
a = np.arange(Na); b = Na + np.arange(Nb); c = Na + Nb + np.arange(Nc)

L = np.zeros((N, N))
def stamp(L, idx1, idx2, G):
    for p, i in enumerate(idx1):
        for q, j in enumerate(idx2):
            g = G[p, q]
            L[i, i] += g; L[j, j] += g
            L[i, j] -= g; L[j, i] -= g
stamp(L, a, b, G_ab); stamp(L, a, c, G_ac); stamp(L, b, c, G_bc)

# --- A1: ground a-lines, drive b and c. Expect I_a = G_ab V_b + G_ac V_c
V = np.zeros(N)
Vb = rng.uniform(-1, 1, Nb); Vc = rng.uniform(-1, 1, Nc)
V[b] = Vb; V[c] = Vc
I_inject = L @ V                       # current injected at each node
I_a_measured = -I_inject[a]            # current sunk by virtual grounds
I_a_predict  = G_ab @ Vb + G_ac @ Vc
print("A1 fused matvec  max|err| =", np.max(np.abs(I_a_measured - I_a_predict)))

# --- A2: drive a with x, ground c, let b FLOAT -> fused 2-layer network
x = rng.uniform(-1, 1, Na)
fixed = np.concatenate([a, c]); free = b
Vfix = np.concatenate([x, np.zeros(Nc)])
V = np.zeros(N); V[fixed] = Vfix
# solve for floating b voltages: L_ff V_f = -L_fc V_fixed
V[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fixed)] @ Vfix)
I_c_measured = -(L @ V)[c]
# analytic prediction: I_c = G_bc^T D^-1 G_ab^T x + G_ac^T x
D = np.diag(G_ab.sum(axis=0) + G_bc.sum(axis=1))
I_c_predict = G_bc.T @ np.linalg.solve(D, G_ab.T @ x) + G_ac.T @ x
print("A2 two-layer-in-one-shot  max|err| =",
      np.max(np.abs(I_c_measured - I_c_predict)))
print("   hidden-layer (floating b) voltages:", np.round(V[free], 4))

# ---------------- Part B: shared-node triangular mesh ----------------
n = 16  # lattice: nodes (i,j), position = i*e1 + j*e2
e1 = np.array([1.0, 0.0]); e2 = np.array([0.5, np.sqrt(3)/2])
nodes, index = [], {}
for j in range(n + 1):
    for i in range(n + 1):
        index[(i, j)] = len(nodes); nodes.append(i * e1 + j * e2)
nodes = np.array(nodes); M = len(nodes)
nbrs = [(1, 0), (0, 1), (1, -1)]  # the three wire directions of the tri-grid
Lm = np.zeros((M, M))
for (i, j), u in index.items():
    for di, dj in nbrs:
        v = index.get((i + di, j + dj))
        if v is not None:
            g = 1.0
            Lm[u, u] += g; Lm[v, v] += g; Lm[u, v] -= g; Lm[v, u] -= g

boundary = [index[(i, j)] for (i, j) in index if i in (0, n) or j in (0, n)]
interior = np.setdiff1d(np.arange(M), boundary)
f = nodes[:, 0] ** 2 - nodes[:, 1] ** 2          # harmonic: Re(z^2)
Vm = np.zeros(M); Vm[boundary] = f[boundary]
Vm[interior] = np.linalg.solve(Lm[np.ix_(interior, interior)],
                               -Lm[np.ix_(interior, boundary)] @ f[boundary])
print("B  Laplace-solver  max|v - harmonic| =",
      np.max(np.abs(Vm[interior] - f[interior])))

# ---------------- figure ----------------
fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.5))

# left: the tri-grid geometry, in Richard's highlighter colors
ax = axes[0]
cols = {(1, 0): "#f5d547", (0, 1): "#f26d7d", (1, -1): "#7ec850"}  # yellow/pink/green
for (i, j), u in index.items():
    if max(i, j) > 6 or min(i, j) < 0 or i > 6 or j > 6: continue
for (i, j) in [(i, j) for i in range(7) for j in range(7)]:
    p = i * e1 + j * e2
    for d, col in cols.items():
        q = (i + d[0]) * e1 + (j + d[1]) * e2
        if 0 <= i + d[0] <= 6 and 0 <= j + d[1] <= 6:
            ax.plot([p[0], q[0]], [p[1], q[1]], color=col, lw=4, alpha=0.8,
                    solid_capstyle="round", zorder=1)
    ax.plot(*p, "ko", ms=5, zorder=2)
ax.set_title("Tri-grid: three wire families (your sketch)")
ax.set_aspect("equal"); ax.axis("off")

# right: mesh solving Laplace's equation
ax = axes[1]
tri = mtri.Triangulation(nodes[:, 0], nodes[:, 1])
tc = ax.tripcolor(tri, Vm, shading="gouraud", cmap="RdYlGn")
ax.triplot(tri, color="k", lw=0.2, alpha=0.4)
fig.colorbar(tc, ax=ax, label="node potential v")
ax.set_title("Regime B: mesh relaxes to the solution of $\\nabla^2 v = 0$")
ax.set_aspect("equal"); ax.axis("off")

fig.tight_layout()
fig.savefig("trigrid_demo.png", dpi=140)
print("saved trigrid_demo.png")
