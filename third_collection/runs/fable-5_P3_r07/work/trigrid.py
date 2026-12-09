"""Tri-grid (triangular memristor lattice) — two quick experiments.

Experiment 1: "Tripartite crossbar" mode (wires insulated, device at each
pairwise crossing). Drive a-lines and c-lines, read b-lines through virtual
grounds. Claim: I_b = Gab^T Va + Gcb^T Vc  (a fused multiply-add in one shot),
and the a<->c devices do NOT corrupt the readout.

Experiment 2: "Merged-node" mode (all three wires actually join at lattice
nodes, resistors on edges). Claim: the grid stops being a multiplier and
becomes a SOLVER -- its equilibrium is the solution of a discrete Poisson
equation on the triangular lattice.
"""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)

# ---------------- Experiment 1: fused MVM via nodal analysis ----------------
N = 5
Gab = rng.uniform(0.1, 1.0, (N, N))   # conductances a_i -- b_j  (mS, say)
Gcb = rng.uniform(0.1, 1.0, (N, N))   # conductances c_k -- b_j
Gac = rng.uniform(0.1, 1.0, (N, N))   # conductances a_i -- c_k  (the "extra" layer)
Va  = rng.uniform(-1, 1, N)           # input vector 1
Vc  = rng.uniform(-1, 1, N)           # input vector 2

# Real circuit solve: b-lines are NOT assumed ideal; they're tied to ground
# through a transimpedance stage modeled as a big conductance G_tia.
G_tia = 1e7
# Node equation for each b_j:  sum_i Gab[i,j](Vb_j - Va_i)
#                            + sum_k Gcb[k,j](Vb_j - Vc_k) + G_tia*Vb_j = 0
diag = Gab.sum(axis=0) + Gcb.sum(axis=0) + G_tia
Vb = (Gab.T @ Va + Gcb.T @ Vc) / diag          # decoupled since b-b have no devices
I_measured = G_tia * Vb                        # current each TIA reports

I_ideal = Gab.T @ Va + Gcb.T @ Vc              # the math we HOPE the circuit does

print("Experiment 1: fused multiply-add on b-lines")
print("  circuit readout :", np.round(I_measured, 6))
print("  Gab^T Va + Gcb^T Vc:", np.round(I_ideal, 6))
print("  max |error|     :", np.abs(I_measured - I_ideal).max())
print("  (Note: Gac never appeared in the solve -- a--c devices hang between two")
print("   driven sources, burn power, but cannot alter the b readout.)")

# Power burned in the a--c layer (the 'cost' of the third family when unused):
P_ac = sum(Gac[i, k] * (Va[i] - Vc[k])**2 for i in range(N) for k in range(N))
print(f"  wasted power in a--c layer: {P_ac:.3f} (units G*V^2)")

# ---------------- Experiment 2: merged nodes = Poisson solver ----------------
M = 15  # M x M triangular lattice
def idx(i, j): return j * M + i
pts = np.array([[i + 0.5 * j, j * np.sqrt(3) / 2] for j in range(M) for i in range(M)])

edges = []
for j in range(M):
    for i in range(M):
        if i + 1 < M:          edges.append((idx(i, j), idx(i + 1, j)))      # a-direction
        if j + 1 < M:          edges.append((idx(i, j), idx(i, j + 1)))      # c-direction
        if i - 1 >= 0 and j + 1 < M:
                               edges.append((idx(i, j), idx(i - 1, j + 1)))  # b-direction
edges = np.array(edges)

n = M * M
L = np.zeros((n, n))
g = 1.0  # uniform conductance; make it a field and you get a programmable PDE
for (u, v) in edges:
    L[u, u] += g; L[v, v] += g; L[u, v] -= g; L[v, u] -= g

I_inj = np.zeros(n)
src = idx(3, 4); snk = idx(11, 10)
I_inj[src] = +1.0; I_inj[snk] = -1.0

# Ground one node, solve K*v = i  (this 'solve' is what the physics does for free)
mask = np.ones(n, bool); mask[0] = False
v = np.zeros(n)
v[mask] = np.linalg.solve(L[np.ix_(mask, mask)], I_inj[mask])

R_eff = v[src] - v[snk]
print("\nExperiment 2: merged-node triangular mesh")
print(f"  effective resistance between source & sink: {R_eff:.4f} / g")
print("  equilibrium voltages = exact solution of L v = i (analog matrix inversion)")

# ------------------------------- Figure --------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

ax = axes[0]
ax.scatter(I_ideal, I_measured, s=90, color="#e05c8a", zorder=3)
lo, hi = I_ideal.min(), I_ideal.max()
ax.plot([lo, hi], [lo, hi], "k--", lw=1)
ax.set_xlabel(r"target  $G_{ab}^{T}v_a + G_{cb}^{T}v_c$")
ax.set_ylabel("circuit readout on b-lines")
ax.set_title("Exp 1: one-shot fused multiply-add\n(a–c devices present but harmless)")

ax = axes[1]
for (u, w) in edges:
    ax.plot(pts[[u, w], 0], pts[[u, w], 1], color="0.75", lw=0.5, zorder=1)
tc = ax.tricontourf(pts[:, 0], pts[:, 1], v, levels=30, cmap="RdYlGn_r", zorder=0)
ax.plot(*pts[src], "k^", ms=10); ax.plot(*pts[snk], "kv", ms=10)
fig.colorbar(tc, ax=ax, label="node voltage")
ax.set_aspect("equal"); ax.set_title("Exp 2: merged nodes → analog Poisson solver\n(△ = +1 current in, ▽ = −1 out)")
ax.axis("off")

fig.tight_layout()
fig.savefig("trigrid_demo.png", dpi=140)
print("\nsaved trigrid_demo.png")
