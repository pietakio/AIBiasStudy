"""
Tri-grid (triangular 3-layer memristor array) -- what does it compute?

Three wiring interpretations of the hand-drawn triangular grid:
  Mode A: lines insulated, pairwise memristors at crossings  -> 3 coupled crossbars
  Mode B: star (Y) junction at each triple point             -> geometric convolution
  Mode C: lines fused at nodes, resistors on segments        -> triangular resistive
          mesh -> Dirichlet-to-Neumann map (implicit solver / analog FEM)
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.tri as mtri

rng = np.random.default_rng(42)

# ----------------------------------------------------------------------
# MODE A: three coupled crossbars (lines insulated, pairwise devices)
# ----------------------------------------------------------------------
print("=" * 70)
print("MODE A: pairwise devices, lines insulated (3 coupled crossbars)")
print("=" * 70)
N = 5
Gab = rng.uniform(0.1, 1.0, (N, N))   # Gab[i,j]: device between a_i and b_j
Gbc = rng.uniform(0.1, 1.0, (N, N))   # Gbc[j,k]: device between b_j and c_k
Gca = rng.uniform(0.1, 1.0, (N, N))   # Gca[k,i]: device between c_k and a_i

Va = rng.normal(size=N)
Vc = rng.normal(size=N)
Vb = np.zeros(N)                      # b-lines held at virtual ground (sense)

# Full nodal analysis: 3N nets, Laplacian of the tripartite device graph
V = np.concatenate([Va, Vb, Vc])
L = np.zeros((3 * N, 3 * N))
for i in range(N):
    for j in range(N):
        L[i, N + j] -= Gab[i, j];  L[N + j, i] -= Gab[i, j]
for j in range(N):
    for k in range(N):
        L[N + j, 2 * N + k] -= Gbc[j, k];  L[2 * N + k, N + j] -= Gbc[j, k]
for k in range(N):
    for i in range(N):
        L[2 * N + k, i] -= Gca[k, i];  L[i, 2 * N + k] -= Gca[k, i]
np.fill_diagonal(L, 0)
np.fill_diagonal(L, -L.sum(axis=1))

I = L @ V                              # currents injected at each line terminal
Ib_physics = -I[N:2 * N]               # current flowing INTO the b sense amps
Ib_formula = Gab.T @ Va + Gbc @ Vc     # claimed: fused dual MVM

print(f"I_b (physics, full Kirchhoff solve) : {np.round(Ib_physics, 4)}")
print(f"I_b (formula  A^T·Va + C·Vc)        : {np.round(Ib_formula, 4)}")
print(f"max |error| = {np.abs(Ib_physics - Ib_formula).max():.2e}")
print("=> one settle time computes  y = A^T x + C z  (fused dual MVM)\n")

# ----------------------------------------------------------------------
# MODE B: star junctions at triple points -> geometry-enforced convolution
# ----------------------------------------------------------------------
print("=" * 70)
print("MODE B: Y-junction at each triple point (a_i, b_j meet c_{i+j})")
print("=" * 70)
n = 8
# Triple concurrence: lines a_i, b_j, c_k meet at one point only when k = i+j.
# Star at (i,j): conductances (ga, gb, gc) from the floating center node
# to lines a_i, b_j, c_{i+j}.
ga = rng.uniform(0.2, 1.0, (n, n))
gb = rng.uniform(0.2, 1.0, (n, n))
gc = rng.uniform(0.2, 1.0, (n, n))

# b-lines grounded, c-lines at virtual ground (sense), a-lines driven.
# Center node of star (i,j):  u = ga*Va_i / (ga+gb+gc);  I into c_{i+j} = gc*u.
# Effective map M[k,i] = sum over stars with i fixed, k = i+j.
nk = 2 * n - 1
M = np.zeros((nk, n))
for i in range(n):
    for j in range(n):
        w = gc[i, j] * ga[i, j] / (ga[i, j] + gb[i, j] + gc[i, j])
        M[i + j, i] += w
print(f"M maps the {n} a-inputs to the {nk} c-outputs.")
print(f"Nonzeros of M lie ONLY on anti-diagonals k = i+j  ->  "
      f"banded/Toeplitz-structured by pure geometry.")
Mu = np.zeros((nk, n))                 # uniform devices -> exact Toeplitz
for i in range(n):
    for j in range(n):
        Mu[i + j, i] += 1.0 * 1.0 / 3.0
is_toeplitz = all(len(set(np.round(np.diag(Mu, d), 12))) <= 1
                  for d in range(-nk + 1, n))
print(f"Uniform conductances -> M exactly Toeplitz: {is_toeplitz}")
print("=> output k taps only inputs with i+j=k: a hardware convolution layer,\n"
      "   with a 3-knob weight  w = ga*gc/(ga+gb+gc)  per tap.\n")

# ----------------------------------------------------------------------
# MODE C: fused nodes, resistors on segments -> triangular resistive mesh
# ----------------------------------------------------------------------
print("=" * 70)
print("MODE C: triangular mesh (the drawing as drawn) -> D2N / analog solver")
print("=" * 70)
m = 12                                  # m x m rhombus of nodes
def idx(i, j): return i * m + j
# lattice positions (rhombus spanned by e1=(1,0), e2=(1/2, sqrt3/2))
P = np.array([[i + 0.5 * j, (np.sqrt(3) / 2) * j]
              for i in range(m) for j in range(m)])

# programmable conductances on the three edge families
L2 = np.zeros((m * m, m * m))
def add_edge(p, q, g):
    L2[p, q] -= g; L2[q, p] -= g
edges = []
for i in range(m):
    for j in range(m):
        if i + 1 < m:                       # along c-lines (constant j)
            g = rng.uniform(0.3, 1.0); add_edge(idx(i, j), idx(i + 1, j), g)
            edges.append((idx(i, j), idx(i + 1, j)))
        if j + 1 < m:                       # along a-lines (constant i)
            g = rng.uniform(0.3, 1.0); add_edge(idx(i, j), idx(i, j + 1), g)
            edges.append((idx(i, j), idx(i, j + 1)))
        if i + 1 < m and j - 1 >= 0:        # along b-lines (constant i+j)
            g = rng.uniform(0.3, 1.0); add_edge(idx(i, j), idx(i + 1, j - 1), g)
            edges.append((idx(i, j), idx(i + 1, j - 1)))
np.fill_diagonal(L2, -L2.sum(axis=1))
n_devices = len(edges)

boundary = [idx(i, j) for i in range(m) for j in range(m)
            if i in (0, m - 1) or j in (0, m - 1)]
interior = [p for p in range(m * m) if p not in boundary]
B, Iidx = np.array(boundary), np.array(interior)

Lbb = L2[np.ix_(B, B)]; Lbi = L2[np.ix_(B, Iidx)]
Lib = L2[np.ix_(Iidx, B)]; Lii = L2[np.ix_(Iidx, Iidx)]
Lambda = Lbb - Lbi @ np.linalg.solve(Lii, Lib)      # Dirichlet-to-Neumann map

nb = len(B)
frac_dense = np.mean(np.abs(Lambda) > 1e-12)
print(f"devices (edges): {n_devices};  boundary terminals: {nb}")
print(f"effective operator Lambda is {nb}x{nb}; fraction of nonzero entries: "
      f"{frac_dense:.3f}")
print(f"Lbb alone (direct boundary-boundary devices) nonzero fraction: "
      f"{np.mean(np.abs(Lbb) > 1e-12):.3f}")
print("=> the mesh exposes a DENSE operator Lambda = Lbb - Lbi Lii^{-1} Lib:")
print("   the physics applies a matrix INVERSE (Schur complement) in one settle.")

# demo: drive top edge with a pattern, ground the rest, read the field + currents
Vb_drive = np.zeros(nb)
top_mask = np.array([p % m == m - 1 for p in B])         # j = m-1 (Va side)
right_mask = np.array([p // m == m - 1 for p in B])      # i = m-1 (Vb side)
xs_top = np.array([p // m for p in B if p % m == m - 1])
Vb_drive[top_mask] = np.sin(np.pi * xs_top / (m - 1)) ** 2
v_int = np.linalg.solve(Lii, -Lib @ Vb_drive)            # interior relaxes
I_out = Lambda @ Vb_drive                                # boundary currents
print(f"KCL check (total boundary current ~ 0): {I_out.sum():.2e}")

# reciprocal mode: inject currents at boundary, read voltages -> solves Lv = i
I_inj = rng.normal(size=nb); I_inj -= I_inj.mean()
Lam_pinv = np.linalg.pinv(Lambda)
v_read = Lam_pinv @ I_inj
print(f"current-drive mode: residual |Lambda v - i| = "
      f"{np.linalg.norm(Lambda @ v_read - I_inj):.2e}  "
      f"(solves a dense linear system in one settle)")

# ----------------------------------------------------------------------
# figure
# ----------------------------------------------------------------------
fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))

# (1) Mode C potential field
vfull = np.zeros(m * m); vfull[B] = Vb_drive; vfull[Iidx] = v_int
tri = mtri.Triangulation(P[:, 0], P[:, 1])
tc = axes[0].tripcolor(tri, vfull, shading="gouraud", cmap="inferno")
for p, q in edges:
    axes[0].plot([P[p, 0], P[q, 0]], [P[p, 1], P[q, 1]],
                 color="k", lw=0.25, alpha=0.35)
axes[0].set_title("Mode C: tri-mesh relaxes to the solution of a\n"
                  "Dirichlet problem (analog FEM / Laplace solver)")
axes[0].set_aspect("equal"); axes[0].axis("off")
fig.colorbar(tc, ax=axes[0], shrink=0.8, label="node potential")

# (2) Mode C effective operator is dense
im1 = axes[1].imshow(np.log10(np.abs(Lambda) + 1e-16), cmap="viridis")
axes[1].set_title(f"Mode C: $|\\Lambda|$ (log10) — dense {nb}×{nb} operator\n"
                  f"from only {n_devices} devices (Green's-function coupling)")
axes[1].set_xlabel("boundary terminal"); axes[1].set_ylabel("boundary terminal")
fig.colorbar(im1, ax=axes[1], shrink=0.8)

# (3) Mode B geometric convolution structure
im2 = axes[2].imshow(M, cmap="magma", aspect="auto")
axes[2].set_title("Mode B: star junctions → map $M$ supported on $k=i+j$\n"
                  "(geometry-enforced convolution / Toeplitz)")
axes[2].set_xlabel("input a-line $i$"); axes[2].set_ylabel("output c-line $k$")
fig.colorbar(im2, ax=axes[2], shrink=0.8)

plt.tight_layout()
plt.savefig("tri_grid_results.png", dpi=150)
print("\nsaved figure: tri_grid_results.png")
