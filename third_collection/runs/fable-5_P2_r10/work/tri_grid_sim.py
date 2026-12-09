"""
Tri-grid (tripartite) resistive network: three line families a, b, c.
Devices: g(a_i, b_j) = Gab[i,j], g(b_j, c_k) = Gbc[j,k], g(c_k, a_i) = Gca[k,i].
No couplings within a family (parallel lines never cross).

We verify three operating modes against a full Kirchhoff (graph-Laplacian) solve:
  Mode A: drive a with x; b, c held at virtual ground  -> I_b = Gab^T x, I_c = Gca x
  Mode B: drive a with x; b virtual ground; c FLOATING -> I_b = (Gab^T + Gbc D^-1 Gca) x
          with D = diag(total conductance hanging on each c line)   [Kron reduction /
          Schur complement: a passive 'linear residual block' W_skip + W2 D^-1 W1]
  Mode C: drive a with x and c with z; b virtual ground -> I_b = Gab^T x + Gbc z
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5  # lines per family (matches the sketch)

# Conductances in mS, random positive values
Gab = rng.uniform(0.05, 1.0, (N, N))
Gbc = rng.uniform(0.05, 1.0, (N, N))
Gca = rng.uniform(0.05, 1.0, (N, N))

# ---- Full 3N-node graph Laplacian (lines are ideal equipotential nodes) ----
# Node order: [a_0..a_4, b_0..b_4, c_0..c_4]
L = np.zeros((3 * N, 3 * N))
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
L[A, B] = -Gab;      L[B, A] = -Gab.T
L[B, C] = -Gbc;      L[C, B] = -Gbc.T
L[C, A] = -Gca;      L[A, C] = -Gca.T
np.fill_diagonal(L, 0)
np.fill_diagonal(L, -L.sum(axis=1))

x = rng.standard_normal(N)  # input vector on a-lines (volts)
z = rng.standard_normal(N)  # second input on c-lines (volts), Mode C


def solve_network(V_fixed: dict):
    """V_fixed: {node_index: voltage}. Floating nodes satisfy KCL (zero injection).
    Returns full node-voltage vector and current drawn into each fixed terminal."""
    fixed = sorted(V_fixed)
    free = [i for i in range(3 * N) if i not in V_fixed]
    Vf = np.array([V_fixed[i] for i in fixed])
    V = np.zeros(3 * N)
    V[fixed] = Vf
    if free:
        # KCL at free nodes: L_ff V_free = -L_fc V_fixed
        V[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fixed)] @ Vf)
    I_inj = L @ V  # current injected by sources at each node
    return V, I_inj


# ---------------- Mode A: b and c virtual-grounded ----------------
fixedA = {i: x[i] for i in range(N)}
fixedA.update({N + j: 0.0 for j in range(N)})
fixedA.update({2 * N + k: 0.0 for k in range(N)})
_, I = solve_network(fixedA)
Ib_sim, Ic_sim = -I[B], -I[C]           # current flowing into the virtual grounds
Ib_pred, Ic_pred = Gab.T @ x, Gca @ x
errA = max(np.abs(Ib_sim - Ib_pred).max(), np.abs(Ic_sim - Ic_pred).max())
print(f"Mode A  (two simultaneous MVMs)        max |error| = {errA:.3e}")

# ---------------- Mode B: c floating -> Schur complement ----------------
fixedB = {i: x[i] for i in range(N)}
fixedB.update({N + j: 0.0 for j in range(N)})
Vfull, I = solve_network(fixedB)
Ib_sim_B = -I[B]
D = np.diag(Gca.sum(axis=1) + Gbc.sum(axis=0))      # total conductance on each c line
M_eff = Gab.T + Gbc @ np.linalg.inv(D) @ Gca        # 'residual block' matrix
Ib_pred_B = M_eff @ x
errB = np.abs(Ib_sim_B - Ib_pred_B).max()
print(f"Mode B  (floating c, Kron reduction)   max |error| = {errB:.3e}")
print(f"        Vc settles to D^-1 Gca x?      max |error| = "
      f"{np.abs(Vfull[C] - np.linalg.solve(D, Gca @ x)).max():.3e}")

# ---------------- Mode C: drive a and c together ----------------
fixedC = {i: x[i] for i in range(N)}
fixedC.update({N + j: 0.0 for j in range(N)})
fixedC.update({2 * N + k: z[k] for k in range(N)})
_, I = solve_network(fixedC)
errC = np.abs(-I[B] - (Gab.T @ x + Gbc @ z)).max()
print(f"Mode C  (sum of two MVMs, I_b = Gba x + Gbc z) max |error| = {errC:.3e}")

# Is the Mode-B effective matrix reachable by a single crossbar? It is a
# nonneg matrix, yes -- but it is computed from TWO programmable factors in one
# passive step. Show the rank structure of the correction term:
corr = Gbc @ np.linalg.inv(D) @ Gca
print(f"\nMode B correction term Gbc D^-1 Gca: shape {corr.shape}, "
      f"rank {np.linalg.matrix_rank(corr)} (product structure, not free)")

# ---------------- Plot: predicted vs simulated, Mode B ----------------
fig, ax = plt.subplots(figsize=(5, 5))
ax.scatter(Ib_pred_B, Ib_sim_B, s=60, zorder=3)
lims = [min(Ib_pred_B.min(), Ib_sim_B.min()), max(Ib_pred_B.max(), Ib_sim_B.max())]
ax.plot(lims, lims, "k--", lw=1)
ax.set_xlabel(r"predicted  $I_b = (G_{ba} + G_{bc} D^{-1} G_{ca})\,x$  [mA]")
ax.set_ylabel(r"simulated  $I_b$ (full Kirchhoff solve)  [mA]")
ax.set_title("Tri-grid, Mode B (c-layer floating)")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig("tri_grid_verification.png", dpi=150)
print("\nSaved plot: tri_grid_verification.png")
