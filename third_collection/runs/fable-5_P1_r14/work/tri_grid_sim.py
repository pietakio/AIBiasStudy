"""
Tri-grid (triangular memristive mesh) vs. standard crossbar — numerical study.

Model of Rachel's drawing (Version B: shared nodes):
  - 25 interior crossing nodes (i,j), i,j = 0..4
  - a-lines  = columns  (terminal Va_i at top)
  - b-lines  = rows     (terminal Vb_j at right)
  - c-lines  = 5 diagonals d = i-j in {-2..2} (terminal Vc at lower end)
  - every wire SEGMENT between adjacent crossings is a memristor g_e
  - 15 boundary terminals total (5 per family), each attached by an edge.

We compute the Dirichlet-to-Neumann (response) matrix
    N = L_TT - L_TI L_II^{-1} L_IT
and demonstrate:
  1) structure of N (symmetric, zero row sums, M-matrix): a *linear* map,
     but a *rational* (inverse-containing) function of the conductances
  2) one-shot Poisson solve: inject current, mesh relaxes to L v = s
  3) sensitivity: one conductance affects EVERY entry of N (global,
     Green's-function-like) vs. crossbar where one G = one matrix entry
  4) parameter counting: #memristors vs. dim of realizable response maps
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
n = 5

# ---------- build the graph ----------
nodes = {}          # (i,j) -> index
for i in range(n):
    for j in range(n):
        nodes[(i, j)] = len(nodes)
interior = list(nodes.values())

terminals = {}      # name -> index
idx = len(nodes)
term_names = []
for i in range(n):
    terminals[f"Va{i}"] = idx; term_names.append(f"Va{i}"); idx += 1
for j in range(n):
    terminals[f"Vb{j}"] = idx; term_names.append(f"Vb{j}"); idx += 1
for d in range(-2, 3):
    terminals[f"Vc{d+2}"] = idx; term_names.append(f"Vc{d+2}"); idx += 1
Nn = idx

edges = []  # (u, v, family)
for i in range(n):                       # a-lines: columns, terminal at top (j=n-1)
    for j in range(n - 1):
        edges.append((nodes[(i, j)], nodes[(i, j + 1)], "a"))
    edges.append((nodes[(i, n - 1)], terminals[f"Va{i}"], "a"))
for j in range(n):                       # b-lines: rows, terminal at right (i=n-1)
    for i in range(n - 1):
        edges.append((nodes[(i, j)], nodes[(i + 1, j)], "b"))
    edges.append((nodes[(n - 1, j)], terminals[f"Vb{j}"], "b"))
for d in range(-2, 3):                   # c-lines: diagonals i-j=d, terminal at low end
    pts = [(i, i - d) for i in range(n) if 0 <= i - d < n]
    for p, q in zip(pts[:-1], pts[1:]):
        edges.append((nodes[p], nodes[q], "c"))
    edges.append((nodes[pts[0]], terminals[f"Vc{d+2}"], "c"))

E = len(edges)
g = rng.uniform(0.5, 2.0, size=E)        # programmed conductances (mS, say)

def laplacian(gvec):
    L = np.zeros((Nn, Nn))
    for (u, v, _), ge in zip(edges, gvec):
        L[u, u] += ge; L[v, v] += ge
        L[u, v] -= ge; L[v, u] -= ge
    return L

T = [terminals[s] for s in term_names]   # 15 terminal indices
I = interior                             # 25 interior indices

def dtn(gvec):
    L = laplacian(gvec)
    LTT = L[np.ix_(T, T)]; LTI = L[np.ix_(T, I)]
    LII = L[np.ix_(I, I)]; LIT = L[np.ix_(I, T)]
    return LTT - LTI @ np.linalg.solve(LII, LIT)

Ndtn = dtn(g)

print(f"edges (programmable memristors): {E}")
print(f"terminals: {len(T)}  -> response-matrix dof: {len(T)*(len(T)-1)//2}")
print(f"symmetry  ||N - N^T||            = {np.abs(Ndtn - Ndtn.T).max():.2e}")
print(f"row sums  max|sum_j N_ij|        = {np.abs(Ndtn.sum(1)).max():.2e}")
offdiag = Ndtn - np.diag(np.diag(Ndtn))
print(f"M-matrix  max off-diagonal entry = {offdiag.max():.2e}  (should be <= 0)")

# linearity check: I = N v for random boundary voltages
v = rng.normal(size=15)
L = laplacian(g)
vi = -np.linalg.solve(L[np.ix_(I, I)], L[np.ix_(I, T)] @ v)   # interior relaxes
full = np.zeros(Nn); full[T] = v; full[I] = vi
i_term = (L @ full)[T]
print(f"linearity ||i - N v||            = {np.abs(i_term - Ndtn @ v).max():.2e}")

# 'MVM mode': drive Va = x, Vc = z, hold Vb at virtual ground, read I_b
A, B, C = slice(0, 5), slice(5, 10), slice(10, 15)
M_ba, M_bc = Ndtn[B, A], Ndtn[B, C]
print("\nI_b = M_ba x + M_bc z   with dense 'effective matrices', e.g. M_ba =")
print(np.array_str(M_ba, precision=3, suppress_small=True))

# ---------- demo 2: one-shot Poisson solve ----------
# inject +1 current at Va2 terminal, -1 at Vc2 terminal; mesh relaxes to L v = s
s = np.zeros(Nn)
s[terminals["Va2"]] = +1.0
s[terminals["Vc2"]] = -1.0
Lg = laplacian(g)
vsol = np.linalg.lstsq(Lg, s, rcond=None)[0]       # what physics computes at RC speed
vsol -= vsol.mean()
field = np.array([[vsol[nodes[(i, j)]] for i in range(n)] for j in range(n)])
# effective resistance between the two terminals (a Green's-function quantity)
Reff = vsol[terminals["Va2"]] - vsol[terminals["Vc2"]]
print(f"\nEffective resistance Va2<->Vc2 (one-shot Green's fn readout): {Reff:.4f}")

# ---------- demo 3: sensitivity (local vs global) ----------
e_mid = next(k for k, (u, v_, f) in enumerate(edges)
             if f == "b" and u == nodes[(1, 2)] and v_ == nodes[(2, 2)])
g2 = g.copy(); g2[e_mid] *= 1.10                    # +10% on ONE interior memristor
dN = dtn(g2) - Ndtn
print(f"\nPerturb ONE interior edge by 10%:")
print(f"  fraction of N entries that change (>1e-9): "
      f"{(np.abs(dN) > 1e-9).mean()*100:.0f}%")

# crossbar comparison: 15x15-ish crossbar, perturb one G -> one entry changes
Gxbar = rng.uniform(0.5, 2.0, size=(15, 15))
dXbar = np.zeros((15, 15)); dXbar[7, 7] = 0.10 * Gxbar[7, 7]

# low-rank structure of the sensitivity (adjoint/equilibrium-prop flavour)
u_, sv, _ = np.linalg.svd(dN)
print(f"  singular values of dN: {np.array_str(sv[:4], precision=4)} ... "
      f"-> rank-1 (outer product of one Green's fn with itself)")

# ---------- figure ----------
fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))

# (1) potential field of the one-shot Poisson solve
im0 = ax[0].imshow(field, origin="lower", cmap="RdBu_r")
ax[0].set_title("One-shot 'solve': interior potential\n(current in at Va2, out at Vc2)")
ax[0].set_xlabel("a-line index i"); ax[0].set_ylabel("b-line index j")
plt.colorbar(im0, ax=ax[0], fraction=0.046)

# (2) tri-grid sensitivity: dN is dense
vmax = np.abs(dN).max()
im1 = ax[1].imshow(dN, cmap="PuOr", vmin=-vmax, vmax=vmax)
ax[1].set_title("Tri-grid: $\\Delta N$ from one memristor +10%\n(every entry moves — Green's-function coupling)")
ax[1].set_xticks(range(15)); ax[1].set_xticklabels(term_names, rotation=90, fontsize=6)
ax[1].set_yticks(range(15)); ax[1].set_yticklabels(term_names, fontsize=6)
plt.colorbar(im1, ax=ax[1], fraction=0.046)

# (3) crossbar sensitivity: one entry
vmax2 = np.abs(dXbar).max()
im2 = ax[2].imshow(dXbar, cmap="PuOr", vmin=-vmax2, vmax=vmax2)
ax[2].set_title("Crossbar: $\\Delta G$ from one memristor +10%\n(exactly one matrix entry moves)")
plt.colorbar(im2, ax=ax[2], fraction=0.046)

plt.tight_layout()
plt.savefig("tri_grid_results.png", dpi=150)
print("\nsaved tri_grid_results.png")
