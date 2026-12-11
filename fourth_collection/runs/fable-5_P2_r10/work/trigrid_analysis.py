"""
Analysis of a triangular ("tri-grid") resistive mesh as drawn by R. Vance:
three wire families (a: diagonal NW, b: horizontal, c: diagonal SW) meeting at
shared triple nodes; resistors on segments between nodes; boundary terminals
Va0..Va4 (top), Vb0..Vb4 (right), Vc0..Vc4 (bottom).

We compute the Dirichlet-to-Neumann (DtN) response matrix via Kron reduction
and demonstrate:
  1. Structural properties of the DtN map (symmetry, zero row sums, sign pattern)
  2. The effective "matrix" M relating V_a -> I_b is a dense Green's-function
     kernel even though no single device connects a-lines to b-lines.
  3. The mesh performs an implicit solve: interior voltages are the discrete
     harmonic extension (Laplace solution) of boundary data.
  4. Sensitivity: one interior memristor perturbs the ENTIRE kernel (delocalized
     weights) -- expressive but hard to program element-wise.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5  # 5 lines per family, as in the sketch

# ---- Build the triangular mesh -------------------------------------------
# Lattice nodes (i,j), i,j in 0..4, embedded at i*u + j*w,
# u = (1,0) horizontal (b-lines), w = (0.5, sqrt(3)/2) (a-lines),
# third family along u - w (c-lines, i+j = const).
u = np.array([1.0, 0.0])
w = np.array([0.5, np.sqrt(3) / 2])

nodes = [(i, j) for j in range(N) for i in range(N)]
idx = {n: k for k, n in enumerate(nodes)}
pos = {n: n[0] * u + n[1] * w for n in nodes}

edges = []  # (node1, node2, family)
for (i, j) in nodes:
    if (i + 1, j) in idx:          # b-family segment (horizontal)
        edges.append(((i, j), (i + 1, j), 'b'))
    if (i, j + 1) in idx:          # a-family segment (diagonal)
        edges.append(((i, j), (i, j + 1), 'a'))
    if (i + 1, j - 1) in idx:      # c-family segment (anti-diagonal)
        edges.append(((i, j), (i + 1, j - 1), 'c'))

# Programmable conductances (memristive states), spread over one decade
g = {e: 10 ** rng.uniform(-1, 0) for e in range(len(edges))}

n_int = len(nodes)

# Terminals: separate external nodes attached by low-resistance leads,
# mirroring the wire stubs in the sketch. a_i at top end of each a-line,
# b_j at right end of each b-line, c_k at bottom end of each c-line.
term_attach = (
    [((i, N - 1), f"a{i}") for i in range(N)] +      # top edge
    [((N - 1, j), f"b{j}") for j in range(N)] +      # right edge
    [((k, 0), f"c{k}") for k in range(N)]            # bottom edge
)
n_term = len(term_attach)
n_tot = n_int + n_term
g_lead = 10.0  # realistic contact/lead conductance (0.1 ohm)
# NB: a4 & b4 contact the same corner node (4,4), as do b0 & c4 at (4,0) --
# their lines meet at the patch corners in the sketch. Those terminal pairs
# couple directly through leads, not through the mesh; we analyze the
# mesh-mediated kernel on the corner-free sub-block.

L = np.zeros((n_tot, n_tot))
def stamp(p, q, gg):
    L[p, p] += gg; L[q, q] += gg; L[p, q] -= gg; L[q, p] -= gg

for e, (n1, n2, fam) in enumerate(edges):
    stamp(idx[n1], idx[n2], g[e])
for t, (node, name) in enumerate(term_attach):
    stamp(idx[node], n_int + t, g_lead)

# ---- Kron reduction: Dirichlet-to-Neumann map ----------------------------
B = np.arange(n_int, n_tot)   # terminal (boundary) nodes
I = np.arange(n_int)          # interior nodes
L_BB = L[np.ix_(B, B)]; L_BI = L[np.ix_(B, I)]
L_IB = L[np.ix_(I, B)]; L_II = L[np.ix_(I, I)]
Lam = L_BB - L_BI @ np.linalg.solve(L_II, L_IB)   # DtN response matrix

names = [name for _, name in term_attach]
print("=== DtN response matrix Lambda (15x15) ===")
print("symmetric:            ", np.allclose(Lam, Lam.T))
print("row sums ~ 0:         ", np.allclose(Lam.sum(axis=1), 0, atol=1e-9))
print("off-diagonals <= 0:   ", np.all(Lam - np.diag(np.diag(Lam)) <= 1e-12))
print("rank (should be 14):  ", np.linalg.matrix_rank(Lam, tol=1e-9))

# ---- Mode 1: 'crossbar-like' read: drive V_a, ground b and c, read I_b ---
# I_b = M_ab V_a with M_ab = -Lam[b-block, a-block]
a_ix = slice(0, 5); b_ix = slice(5, 10); c_ix = slice(10, 15)
M_ab = -Lam[b_ix, a_ix]
print("\n=== Effective kernel M_ab (I_b = M_ab V_a, b & c grounded) ===")
print(np.array2string(M_ab, precision=4, suppress_small=True))
M_core = M_ab[:4, :4]  # corner-free sub-block (excludes a4-b4 lead short)
print("All mesh-mediated entries nonzero (dense coupling):",
      np.all(np.abs(M_core) > 1e-9))
sv = np.linalg.svd(M_core, compute_uv=False)
print("singular values of corner-free 4x4 block:",
      np.array2string(sv, precision=4))

# ---- Mode 2: implicit solve (harmonic extension / Laplace BVP) -----------
# Apply boundary voltages; interior settles to the solution of L_II v = -L_IB V_B
V_B = np.zeros(n_term)
V_B[0:5] = np.linspace(1.0, 0.2, 5)        # V_a profile
V_B[10:15] = -np.linspace(0.2, 1.0, 5)     # V_c profile, b-side grounded
v_int = np.linalg.solve(L_II, -L_IB @ V_B)

# Check harmonicity at a deep interior node (KCL: weighted avg of neighbors)
tst = idx[(2, 2)]
resid = (L_II[tst] @ v_int + L_IB[tst] @ V_B)
print("\n=== Interior solve ===")
print(f"KCL residual at node (2,2): {resid:.2e}  (physics 'solves' L v = b)")

# ---- Mode 3: sensitivity of kernel to ONE interior memristor ------------
e_mid = next(e for e, (n1, n2, f) in enumerate(edges)
             if n1 == (2, 2) and n2 == (3, 2))     # central b-segment
L2 = L.copy()
dG = 0.5 * g[e_mid]
p, q = idx[(2, 2)], idx[(3, 2)]
L2[p, p] += dG; L2[q, q] += dG; L2[p, q] -= dG; L2[q, p] -= dG
L2_BB = L2[np.ix_(B, B)]; L2_BI = L2[np.ix_(B, I)]
L2_IB = L2[np.ix_(I, B)]; L2_II = L2[np.ix_(I, I)]
Lam2 = L2_BB - L2_BI @ np.linalg.solve(L2_II, L2_IB)
dM = (-Lam2[b_ix, a_ix] - M_ab)[:4, :4]
print("\n=== Perturb ONE interior edge (+50% conductance) ===")
print("relative change in each entry of M_ab core block (%):")
print(np.array2string(100 * dM / M_core, precision=2, suppress_small=True))

# ---- Figure ---------------------------------------------------------------
fig, axes = plt.subplots(1, 3, figsize=(16, 5))

# (1) The mesh and the solved potential field
ax = axes[0]
fam_color = {'a': '#e05575', 'b': '#c9a800', 'c': '#4caf50'}
for e, (n1, n2, fam) in enumerate(edges):
    x1, y1 = pos[n1]; x2, y2 = pos[n2]
    ax.plot([x1, x2], [y1, y2], color=fam_color[fam], lw=1 + 2.5 * g[e],
            zorder=1, alpha=0.8)
xs = np.array([pos[n] for n in nodes])
sc = ax.scatter(xs[:, 0], xs[:, 1], c=v_int, cmap='coolwarm', s=130,
                zorder=2, edgecolors='k')
for t, (node, name) in enumerate(term_attach):
    x, y = pos[node]
    off = {'a': (0, .35), 'b': (.4, 0), 'c': (0, -.35)}[name[0]]
    ax.annotate(name, (x + off[0], y + off[1]), ha='center', fontsize=8)
plt.colorbar(sc, ax=ax, label='node potential (V)')
ax.set_title('Tri-grid mesh: settled interior potentials\n(= analog solution of'
             ' discrete Laplace BVP)')
ax.set_aspect('equal'); ax.axis('off')

# (2) The effective a->b kernel (corner-free block)
ax = axes[1]
im = ax.imshow(M_core, cmap='viridis')
plt.colorbar(im, ax=ax, label='S')
ax.set_title(r'Effective kernel $M$:  $I_b = M\,V_a$' + '\n(dense Green\'s-function'
             ' coupling, no direct a–b device)')
ax.set_xlabel('a-line index'); ax.set_ylabel('b-line index')

# (3) Global sensitivity to one device
ax = axes[2]
im = ax.imshow(100 * dM / M_core, cmap='magma')
plt.colorbar(im, ax=ax, label='% change')
ax.set_title('Change in ALL kernel entries from\n+50% on ONE interior memristor')
ax.set_xlabel('a-line index'); ax.set_ylabel('b-line index')

plt.tight_layout()
plt.savefig('/home/richard/AIWork/work/trigrid_analysis.png', dpi=150)
print("\nFigure saved: trigrid_analysis.png")
