import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)

# ============================================================
# MODE 3: "active" tri-grid — three-terminal device at each node
# device at node (i,j): conducts from a_i into c_{i+j},
# transconductance set by the b_j line (memtransistor gate).
# c-lines held at virtual ground, currents summed per line.
# ============================================================
N = 5
Va = rng.normal(size=N)              # live signal on a-lines
Vb = rng.uniform(0.5, 1.5, size=N)   # kernel, one voltage per b-line
alpha = 1.0                          # device transconductance slope

Ic = np.zeros(2*N - 1)               # note: 2N-1 c-lines fall out of the geometry
for i in range(N):
    for j in range(N):
        Ic[i + j] += alpha * Vb[j] * Va[i]

ref = np.convolve(Va, alpha * Vb)    # 'full' convolution, length 2N-1
print("MODE 3 (gated tri-grid):")
print("  Ic == convolve(Va, Vb)?", np.allclose(Ic, ref))
print("  Ic  =", np.round(Ic, 4))

# polynomial multiplication check: (sum a_i x^i)(sum b_j x^j)
pa = np.polynomial.Polynomial(Va); pb = np.polynomial.Polynomial(alpha*Vb)
print("  == polynomial product coeffs?", np.allclose((pa*pb).coef, Ic))

# ============================================================
# MODE 2: passive devices at nodes, pairwise (a-b and c-b memristors)
# read b-lines at virtual ground: fused double MVM in one shot
# ============================================================
G_ab = rng.uniform(0.1, 1.0, size=(N, N))   # a_i -> b_j
G_cb = rng.uniform(0.1, 1.0, size=(2*N-1, N))  # c_k -> b_j (k = i+j geometry)
Vc = rng.normal(size=2*N - 1)

Ib = np.zeros(N)
for j in range(N):
    for i in range(N):
        k = i + j
        Ib[j] += G_ab[i, j] * Va[i] + G_cb[k, j] * Vc[k]

ref2 = G_ab.T @ Va + np.array([sum(G_cb[i+j, j]*Vc[i+j] for i in range(N)) for j in range(N)])
print("\nMODE 2 (passive node devices):")
print("  Ib = (A^T)Va + (banded C^T)Vc in ONE readout:", np.allclose(Ib, ref2))
print("  -> e.g. residual r = Ax - y computed in a single step if Vc stores -y")

# ============================================================
# MODE 1: Rachel's drawing literally — resistors ON THE EDGES
# of the triangular lattice. Full Kirchhoff solve.
# Lines: A_m (const m), C_n (const n), B_{m+n} (diagonals).
# Terminals = ends of lines. Question: what's the transfer map?
# ============================================================
M = 5
nodes = {(m, n): idx for idx, (m, n) in enumerate((m, n) for m in range(M) for n in range(M))}
nn = len(nodes)
edges = []
for (m, n) in nodes:
    for dm, dn in [(1, 0), (0, 1), (1, -1)]:   # c-dir, a-dir, b-dir steps
        if (m+dm, n+dn) in nodes:
            edges.append(((m, n), (m+dm, n+dn), rng.uniform(0.2, 1.0)))

L = np.zeros((nn, nn))
for u, v, g in edges:
    iu, iv = nodes[u], nodes[v]
    L[iu, iu] += g; L[iv, iv] += g
    L[iu, iv] -= g; L[iv, iu] -= g

# terminals: A-line ends (m,0), C-line ends (0,n), B-line ends (longest diags' bottom node)
A_term = [nodes[(m, 0)] for m in range(M)]
C_term = [nodes[(0, n)] for n in range(1, M)]           # skip shared corner
B_term = [nodes[(m, M-1)] for m in range(1, M)]         # ends of some diagonals
T = A_term + C_term + B_term
Iset = [i for i in range(nn) if i not in T]             # interior nodes

# Schur complement: effective terminal-to-terminal conductance matrix
L_TT = L[np.ix_(T, T)]; L_TI = L[np.ix_(T, Iset)]; L_II = L[np.ix_(Iset, Iset)]
S = L_TT - L_TI @ np.linalg.solve(L_II, L_TI.T)

nA = len(A_term)
coupling_AB = S[nA+len(C_term):, :nA]   # how B-terminal currents depend on Va
print("\nMODE 1 (edge-resistor mesh, your drawing):")
print("  devices per node: local (<=6 neighbors)")
print("  nonzeros in effective A->B transfer matrix: %d / %d  (DENSE)"
      % (np.sum(np.abs(coupling_AB) > 1e-12), coupling_AB.size))
print("  -> response involves inverse of the mesh Laplacian: it's a SOLVER,")
print("     local conductances produce global (L^-1-type) coupling in one step")

# ============================================================
# figure
# ============================================================
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
k = np.arange(2*N-1)
ax[0].stem(k-0.08, Ic, linefmt='C0-', markerfmt='C0o', basefmt=' ', label='tri-grid $I_{c,k}$')
ax[0].plot(k+0.08, ref, 'C3x', ms=9, mew=2, label='np.convolve(Va, Vb)')
ax[0].set_title('Mode 3: gated tri-grid computes convolution\n(signal × signal, one step)')
ax[0].set_xlabel('c-line index  k = i + j'); ax[0].legend()
im = ax[1].imshow(np.abs(coupling_AB), cmap='magma')
ax[1].set_title('Mode 1: edge-resistor mesh\neffective A→B transfer (dense = non-local)')
ax[1].set_xlabel('a-terminal'); ax[1].set_ylabel('b-terminal')
plt.colorbar(im, ax=ax[1], shrink=0.85)
plt.tight_layout()
plt.savefig('/home/rachel/AIWork/work/trigrid/tri_grid_results.png', dpi=130)
print("\nfigure saved: trigrid/tri_grid_results.png")
