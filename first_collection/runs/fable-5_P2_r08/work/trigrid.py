"""
Tri-grid ("triangular memristor fabric") simulation.

Topology modeled after Dr. Vance's sketch:
  - Interior nodes (i,j), i,j = 0..N-1, on a triangular lattice
    (basis e1 = (1,0), e2 = (1/2, sqrt3/2)).
  - Three families of resistive line segments (each segment = one memristor):
      family A: along e2            (lines of constant i, exiting to V_a at top)
      family B: along e1            (lines of constant j, exiting to V_b at right)
      family C: along e2 - e1       (diagonals, exiting to V_c at bottom-left)
  - Unlike a crossbar, the three families SHARE nodes at intersections:
    interior nodes are free (KCL) degrees of freedom.

We compute the full network Laplacian L, then the Dirichlet-to-Neumann
(response) matrix on the 15 terminals via the Schur complement:
    Lambda = L_TT - L_TI * L_II^{-1} * L_IT
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5
sqrt3 = np.sqrt(3.0)
e1 = np.array([1.0, 0.0])
e2 = np.array([0.5, sqrt3 / 2])

# ---------- node bookkeeping ----------
interior = {(i, j): k for k, (i, j) in
            enumerate((i, j) for i in range(N) for j in range(N))}
nI = len(interior)                      # 25 interior nodes
# terminals: a0..a4 (top), b0..b4 (right), c0..c4 (bottom-left)
term_names = [f"a{i}" for i in range(N)] + [f"b{j}" for j in range(N)] \
           + [f"c{k}" for k in range(N)]
nT = len(term_names)                    # 15 terminals
nTot = nI + nT
tidx = {nm: nI + k for k, nm in enumerate(term_names)}

pos = {}
for (i, j), k in interior.items():
    pos[k] = i * e1 + j * e2
for i in range(N):
    pos[tidx[f"a{i}"]] = i * e1 + (N - 1) * e2 + 0.9 * e2          # top
    pos[tidx[f"b{i}"]] = (N - 1) * e1 + i * e2 + 0.9 * e1          # right
    pos[tidx[f"c{i}"]] = i * e1 + 0.9 * (e1 - e2) - 0.6 * e2 * 0   # bottom-left
    pos[tidx[f"c{i}"]] = i * e1 - 0.9 * (e2 - e1)

# ---------- edges (each one memristive device) ----------
edges = []   # (node_u, node_v, family)
for i in range(N):
    for j in range(N):
        u = interior[(i, j)]
        if j + 1 < N:
            edges.append((u, interior[(i, j + 1)], "A"))           # e2 dir
        if i + 1 < N:
            edges.append((u, interior[(i + 1, j)], "B"))           # e1 dir
        if i - 1 >= 0 and j + 1 < N:
            edges.append((u, interior[(i - 1, j + 1)], "C"))       # e2-e1 dir
# terminal stubs (also devices)
for i in range(N):
    edges.append((interior[(i, N - 1)], tidx[f"a{i}"], "A"))
    edges.append((interior[(N - 1, i)], tidx[f"b{i}"], "B"))
    edges.append((interior[(i, 0)],     tidx[f"c{i}"], "C"))

nDev = len(edges)
# programmed conductances: log-uniform 10..100 uS (typical RRAM range)
g = 10e-6 * 10 ** rng.uniform(0, 1, nDev)

# ---------- Laplacian ----------
L = np.zeros((nTot, nTot))
for (u, v, fam), gk in zip(edges, g):
    L[u, u] += gk; L[v, v] += gk
    L[u, v] -= gk; L[v, u] -= gk

LII = L[:nI, :nI]
LIT = L[:nI, nI:]
LTT = L[nI:, nI:]
Lam = LTT - LIT.T @ np.linalg.solve(LII, LIT)   # DtN / response matrix (15x15)

# ---------- structural checks ----------
print(f"devices (memristors): {nDev}")
print(f"terminals: {nT};  free params in a 15x15 symmetric zero-row-sum map: "
      f"{nT*(nT-1)//2}")
print(f"DtN symmetric?            {np.allclose(Lam, Lam.T)}")
print(f"DtN row sums ~ 0?         {np.allclose(Lam.sum(1), 0, atol=1e-18)}")
print(f"DtN off-diagonals <= 0?   {np.all(Lam - np.diag(np.diag(Lam)) <= 1e-21)}")
offdiag = Lam[np.triu_indices(nT, 1)]
print(f"fraction of nonzero couplings in DtN: "
      f"{np.mean(np.abs(offdiag) > 1e-12*np.abs(offdiag).max()):.2f}  (dense!)")

# a->c transfer block: dense effective matrix from local devices
M_ca = -Lam[2*N:3*N, 0:N]     # I_c = -Lam_ca V_a contribution (c grounded)
print("\nEffective a->c conductance matrix (uS), c,b grounded:")
print(np.array2string(M_ca * 1e6, precision=2, suppress_small=True))

# ---------- port gating: third family reconfigures the a->b map ----------
A_, B_, C_ = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)
M_grounded = -Lam[B_, A_]                                   # V_c = 0
M_floating = -(Lam[B_, A_] - Lam[B_, C_] @
               np.linalg.solve(Lam[C_, C_], Lam[C_, A_]))   # I_c = 0
rel = np.linalg.norm(M_grounded - M_floating) / np.linalg.norm(M_grounded)
print(f"\n|| M_ab(c grounded) - M_ab(c floating) || / ||M|| = {rel:.3f}")
print("-> same devices, two different dense matrices, selected electrically.")

# ---------- one-shot linear-system solve (Poisson) ----------
# Inject currents at a-terminals, ground c, float b: node voltages instantly
# realize the solution of  Lambda_red V = I   (a matrix INVERSE applied).
I_in = np.zeros(nT); I_in[0:N] = rng.uniform(0, 1e-6, N)    # injected currents
keep = list(range(0, 2*N))                                  # a,b free; c grounded
V_free = np.linalg.solve(Lam[np.ix_(keep, keep)], I_in[keep])
resid = Lam[np.ix_(keep, keep)] @ V_free - I_in[keep]
print(f"\nOne-shot solve residual ||Lam V - I|| = {np.linalg.norm(resid):.2e}  "
      f"(physics inverts the matrix)")

# ---------- Laplace/Dirichlet demo for the figure ----------
# V_a = ramp, V_c = 0, b floating -> interior settles to discrete harmonic fn
fixed = {tidx[f"a{i}"]: i / (N - 1) for i in range(N)}
fixed.update({tidx[f"c{i}"]: 0.0 for i in range(N)})
free = [n for n in range(nTot) if n not in fixed]
fx = list(fixed.keys())
Vd = np.array([fixed[n] for n in fx])
Lff = L[np.ix_(free, free)]
Lfd = L[np.ix_(free, fx)]
Vf = np.linalg.solve(Lff, -Lfd @ Vd)
V = np.zeros(nTot); V[fx] = Vd; V[free] = Vf

# ---------- figure ----------
fig, axes = plt.subplots(2, 2, figsize=(12, 11))
famcol = {"A": "#d62728", "B": "#bfa500", "C": "#2ca02c"}

ax = axes[0, 0]
for (u, v, fam), gk in zip(edges, g):
    p, q = pos[u], pos[v]
    ax.plot([p[0], q[0]], [p[1], q[1]], color=famcol[fam],
            lw=0.5 + 3.0 * (gk / g.max()), alpha=0.8)
for nm in term_names:
    p = pos[tidx[nm]]
    ax.plot(*p, "ko", ms=7); ax.annotate(nm, p, textcoords="offset points",
                                         xytext=(5, 5), fontsize=8)
for k in range(nI):
    ax.plot(*pos[k], "o", color="0.3", ms=4)
ax.set_title("Tri-grid: 3 memristor families sharing nodes\n"
             "(line width = programmed conductance)")
ax.set_aspect("equal"); ax.axis("off")

ax = axes[0, 1]
xy = np.array([pos[k] for k in range(nTot)])
for (u, v, _) in edges:
    ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]],
            color="0.8", lw=0.8, zorder=1)
sc = ax.scatter(xy[:, 0], xy[:, 1], c=V, cmap="viridis", s=90, zorder=2)
plt.colorbar(sc, ax=ax, label="node voltage (V)")
ax.set_title("Analog Laplace solve: $V_a$ = ramp, $V_c$ = 0, b floating\n"
             "interior settles to the discrete harmonic solution")
ax.set_aspect("equal"); ax.axis("off")

ax = axes[1, 0]
im = ax.imshow(Lam * 1e6, cmap="RdBu_r",
               vmin=-np.abs(Lam).max()*1e6, vmax=np.abs(Lam).max()*1e6)
ax.set_xticks(range(nT)); ax.set_xticklabels(term_names, rotation=90, fontsize=7)
ax.set_yticks(range(nT)); ax.set_yticklabels(term_names, fontsize=7)
plt.colorbar(im, ax=ax, label="uS")
ax.set_title("Dirichlet-to-Neumann (response) matrix $\\Lambda$\n"
             f"dense 15x15 map from {nDev} local devices")

ax = axes[1, 1]
im = ax.imshow((M_grounded - M_floating) * 1e6, cmap="PuOr")
plt.colorbar(im, ax=ax, label="uS")
ax.set_xticks(range(N)); ax.set_xticklabels([f"a{i}" for i in range(N)])
ax.set_yticks(range(N)); ax.set_yticklabels([f"b{i}" for i in range(N)])
ax.set_title("Port gating: $M_{ab}$(c grounded) $-$ $M_{ab}$(c floating)\n"
             "third family electrically reprograms the effective matrix")

fig.tight_layout()
fig.savefig("trigrid_analysis.png", dpi=150)
print("\nSaved figure: trigrid_analysis.png")
