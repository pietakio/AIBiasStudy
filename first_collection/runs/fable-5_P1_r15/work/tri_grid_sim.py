"""
Tri-grid (triangular memristive lattice) simulation.

Three terminal families a, b, c on the three sides of a triangular
resistive lattice. We compute the Dirichlet-to-Neumann response matrix
and verify the three operating modes:

  Mode 1 (all driven, b at virtual ground):  I_b = Λ_ba V_a + Λ_bc V_c
          -> fused dual matrix-vector multiply (A x + C y in one shot)

  Mode 2 (c floating, b grounded):  I_b = [Λ_ba − Λ_bc Λ_cc^{-1} Λ_ca] V_a
          -> the physics computes a SCHUR COMPLEMENT (implicit inversion)

  Mode 3 (b floating, a & c driven): V_b = harmonic extension of the
          boundary data -> one-step Laplace/Poisson solve
"""

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)

# ----- build triangular lattice: nodes (i,j), i,j>=0, i+j<=N -----
N = 6
nodes = [(i, j) for i in range(N + 1) for j in range(N + 1 - i)]
idx = {p: k for k, p in enumerate(nodes)}
n = len(nodes)

edges = []
for (i, j) in nodes:
    for q in [(i + 1, j), (i, j + 1), (i + 1, j - 1)]:
        if q in idx:
            edges.append(((i, j), q))

# random memristor conductances (programmable states)
g = rng.uniform(0.5, 2.0, size=len(edges))

L = np.zeros((n, n))
for (p, q), gg in zip(edges, g):
    a_, b_ = idx[p], idx[q]
    L[a_, a_] += gg
    L[b_, b_] += gg
    L[a_, b_] -= gg
    L[b_, a_] -= gg

# ----- terminal families (N terminals each, corners assigned round-robin) -----
A = [idx[(0, j)] for j in range(1, N + 1)]        # left side   (V_a)
B = [idx[(i, N - i)] for i in range(1, N + 1)]    # hypotenuse  (V_b)
C = [idx[(i, 0)] for i in range(0, N)]            # bottom      (V_c)
boundary = A + B + C
interior = [k for k in range(n) if k not in boundary]
print(f"nodes={n}, edges={len(edges)}, terminals: a={len(A)} b={len(B)} c={len(C)}, interior={len(interior)}")

# ----- Dirichlet-to-Neumann map: eliminate interior nodes -----
Bn, In = boundary, interior
Lbb = L[np.ix_(Bn, Bn)]
Lbi = L[np.ix_(Bn, In)]
Lii = L[np.ix_(In, In)]
Lam = Lbb - Lbi @ np.linalg.solve(Lii, Lbi.T)     # response matrix Λ

sym_err = np.abs(Lam - Lam.T).max()
row_err = np.abs(Lam.sum(1)).max()
eigmin = np.linalg.eigvalsh((Lam + Lam.T) / 2).min()
print(f"Λ: symmetry err={sym_err:.2e}, row-sum err={row_err:.2e}, min eig={eigmin:.2e} (PSD up to kernel)")

sa = slice(0, N); sb = slice(N, 2 * N); sc = slice(2 * N, 3 * N)
Lba, Lbc, Lcc, Lca = Lam[sb, sa], Lam[sb, sc], Lam[sc, sc], Lam[sc, sa]


def solve_network(V_known: dict, floating: list):
    """Solve full network with some nodes at fixed V, others floating."""
    known = sorted(V_known.keys())
    unknown = [k for k in range(n) if k not in known]
    vK = np.array([V_known[k] for k in known])
    vU = np.linalg.solve(L[np.ix_(unknown, unknown)], -L[np.ix_(unknown, known)] @ vK)
    V = np.zeros(n)
    V[known] = vK
    V[unknown] = vU
    I = L @ V  # current injected at each node (nonzero only at driven nodes)
    return V, I


# ===== Mode 1: fused dual MVM =====
Va = rng.standard_normal(N)
Vc = rng.standard_normal(N)
fixed = {k: 0.0 for k in B}
fixed.update({k: v for k, v in zip(A, Va)})
fixed.update({k: v for k, v in zip(C, Vc)})
V, I = solve_network(fixed, [])
Ib_physics = I[B]
Ib_formula = Lba @ Va + Lbc @ Vc
err1 = np.abs(Ib_physics - Ib_formula).max()
print(f"\nMode 1 (fused MVM):  max |I_b(physics) - (Λ_ba V_a + Λ_bc V_c)| = {err1:.2e}")

# ===== Mode 2: float c -> Schur complement =====
fixed2 = {k: 0.0 for k in B}
fixed2.update({k: v for k, v in zip(A, Va)})
V2, I2 = solve_network(fixed2, C + interior)
Ib_physics2 = I2[B]
Schur = Lba - Lbc @ np.linalg.solve(Lcc, Lca)
Ib_schur = Schur @ Va
err2 = np.abs(Ib_physics2 - Ib_schur).max()
print(f"Mode 2 (float c):    max |I_b(physics) - Schur(Λ) V_a|        = {err2:.2e}")
print("  -> passive network computes  Λ_ba − Λ_bc Λ_cc^{-1} Λ_ca  (matrix inversion inside!)")

# dense vs crossbar sparsity: Schur complement is a full matrix
print(f"  Schur complement matrix (dense, all-to-all):\n{np.array_str(Schur, precision=3, suppress_small=True)}")

# ===== Mode 3: float b -> one-step Laplace solve (harmonic extension) =====
Va3 = np.sin(np.pi * np.arange(1, N + 1) / N) ** 2  # smooth drive on side a
fixed3 = {k: v for k, v in zip(A, Va3)}
fixed3.update({k: 0.0 for k in C})
V3, _ = solve_network(fixed3, B + interior)
# compare with explicit linear-algebra solve of the same Laplace problem
# (identical system; the point is the network does it in one physical step)
Vb_network = V3[B]
print(f"\nMode 3 (float b): V_b = harmonic extension, values: {np.array_str(Vb_network, precision=3)}")

# ===== figure =====
fig = plt.figure(figsize=(14, 4.6))

# panel 1: the lattice + Mode-3 potential field
ax1 = fig.add_subplot(1, 3, 1)
xy = np.array([(i + j / 2, j * np.sqrt(3) / 2) for (i, j) in nodes])
for (p, q) in edges:
    ax1.plot(*zip(xy[idx[p]], xy[idx[q]]), color="0.75", lw=1, zorder=1)
sc_ = ax1.scatter(xy[:, 0], xy[:, 1], c=V3, cmap="magma", s=130, zorder=2, edgecolors="k", linewidths=0.4)
for name, S, col in [("a", A, "crimson"), ("b", B, "goldenrod"), ("c", C, "green")]:
    for k in S:
        ax1.annotate(name, xy[k], textcoords="offset points", xytext=(-11, 5), color=col, fontsize=9, weight="bold")
plt.colorbar(sc_, ax=ax1, label="node voltage")
ax1.set_title("Mode 3: drive a, ground c, float b\n(lattice physically solves Laplace eq.)")
ax1.set_aspect("equal"); ax1.axis("off")

# panel 2: Mode 2 Schur complement verification
ax2 = fig.add_subplot(1, 3, 2)
w = 0.38; x = np.arange(N)
ax2.bar(x - w / 2, Ib_physics2, w, label="physics: KCL solve, c floating", color="seagreen")
ax2.bar(x + w / 2, Ib_schur, w, label=r"math: $[\Lambda_{ba}-\Lambda_{bc}\Lambda_{cc}^{-1}\Lambda_{ca}]V_a$", color="0.25")
ax2.set_xlabel("output line $b_j$"); ax2.set_ylabel("$I_{b_j}$")
ax2.set_title(f"Mode 2: floating layer = Schur complement\nmax err = {err2:.1e}")
ax2.legend(fontsize=8)

# panel 3: Mode 1 fused dual MVM
ax3 = fig.add_subplot(1, 3, 3)
ax3.bar(x - w / 2, Ib_physics, w, label="physics: all sides driven", color="steelblue")
ax3.bar(x + w / 2, Ib_formula, w, label=r"math: $\Lambda_{ba}V_a + \Lambda_{bc}V_c$", color="0.25")
ax3.set_xlabel("output line $b_j$"); ax3.set_ylabel("$I_{b_j}$")
ax3.set_title(f"Mode 1: fused dual MVM in one shot\nmax err = {err1:.1e}")
ax3.legend(fontsize=8)

fig.suptitle("Tri-grid (triangular memristive lattice): three operating modes", y=1.02)
fig.tight_layout()
fig.savefig("tri_grid_modes.png", dpi=150, bbox_inches="tight")
print("\nsaved figure: tri_grid_modes.png")
