"""Numerical checks of tri-grid (three wire families A, B, C) circuit claims.

Model: ideal wires (no line resistance), linear two-terminal conductances
between every pair of wires from different families (complete tripartite graph).
"""
import numpy as np

rng = np.random.default_rng(0)
nA, nB, nC = 5, 4, 6
G_AB = rng.uniform(0.1, 1.0, (nA, nB))
G_BC = rng.uniform(0.1, 1.0, (nB, nC))
G_AC = rng.uniform(0.1, 1.0, (nA, nC))

# Full weighted Laplacian of the tripartite network, node order [A, B, C]
N = nA + nB + nC
W = np.zeros((N, N))
a, b, c = slice(0, nA), slice(nA, nA + nB), slice(nA + nB, N)
W[a, b] = G_AB; W[b, a] = G_AB.T
W[b, c] = G_BC; W[c, b] = G_BC.T
W[a, c] = G_AC; W[c, a] = G_AC.T
L = np.diag(W.sum(1)) - W          # I_injected = L @ V


def solve(clamped, V_clamped):
    """Nodal analysis: clamp some nodes, float the rest (zero injected current)."""
    V = np.zeros(N)
    cl = np.zeros(N, bool); cl[clamped] = True
    V[cl] = V_clamped
    fl = ~cl
    if fl.any():
        V[fl] = np.linalg.solve(L[np.ix_(fl, fl)], -L[np.ix_(fl, cl)] @ V[cl])
    return V, L @ V                # node voltages, injected currents


idx = np.arange(N)
VA = rng.normal(size=nA)

# (1) All layers clamped: A driven, B and C at virtual ground -> two MVMs
V, I = solve(idx, np.concatenate([VA, np.zeros(nB), np.zeros(nC)]))
print("(1) fan-out MVM  B:", np.allclose(-I[b], G_AB.T @ VA),
      " C:", np.allclose(-I[c], G_AC.T @ VA))

# (2) Middle layer B floating: effective A->C operator = direct + product path
cl = np.concatenate([idx[a], idx[c]])
V, I = solve(cl, np.concatenate([VA, np.zeros(nC)]))
D_B = np.diag(G_AB.sum(0) + G_BC.sum(1))
M_eff = G_AC.T + G_BC.T @ np.linalg.inv(D_B) @ G_AB.T
print("(2) floating-B   I_C = (G_CA + G_CB D_B^-1 G_BA) V_A:",
      np.allclose(-I[c], M_eff @ VA))
print("    hidden node = weighted average:",
      np.allclose(V[b], np.linalg.inv(D_B) @ (G_AB.T @ VA)))
print("    rank of product path:", np.linalg.matrix_rank(G_BC.T @ np.linalg.inv(D_B) @ G_AB.T),
      "(= n_B =", nB, ")")

# (3) Terminal behaviour is still a resistor network (Kron reduction):
#     reduced matrix is a symmetric Laplacian with non-positive off-diagonals
fl = np.zeros(N, bool); fl[b] = True
Lr = L[np.ix_(~fl, ~fl)] - L[np.ix_(~fl, fl)] @ np.linalg.solve(L[np.ix_(fl, fl)], L[np.ix_(fl, ~fl)])
off = Lr - np.diag(np.diag(Lr))
print("(3) Kron-reduced: symmetric:", np.allclose(Lr, Lr.T),
      " off-diag <= 0:", (off <= 1e-12).all(),
      " zero row sums:", np.allclose(Lr.sum(1), 0))

# (4) A clamped, B and C both floating: passive solve of an SDD linear system
V, I = solve(idx[a], VA)
print("(4) B,C floating: all floating voltages inside [min V_A, max V_A]:",
      (V[nA:] >= VA.min() - 1e-12).all() and (V[nA:] <= VA.max() + 1e-12).all())

# (5) Triple-point geometry: wires at 0, 60, 120 degrees through common points.
#     Lattice point p(i,j) = i*a1 + j*a2 ; which C wire does it sit on?
a1 = np.array([1.0, 0.0]); a2 = np.array([0.5, np.sqrt(3) / 2])
n = 6
nC_dir = np.array([np.cos(np.deg2rad(120)), np.sin(np.deg2rad(120))])   # C wire direction
normal = np.array([nC_dir[1], -nC_dir[0]])                               # normal to C wires
spacing = normal @ a1
kmap = np.array([[int(round((normal @ (i * a1 + j * a2)) / spacing)) for j in range(n)] for i in range(n)])
ii, jj = np.meshgrid(range(n), range(n), indexing="ij")
print("(5) C-wire index at triple point (i,j) equals i+j:", (kmap == ii + jj).all(),
      "| number of C wires:", len(np.unique(kmap)), "= 2n-1 =", 2 * n - 1)

#     Gated (bilinear) cell at each triple point: I_k = sum_{i+j=k} w_ij x_i y_j
x = rng.normal(size=n); y = rng.normal(size=n)
Iout = np.zeros(2 * n - 1)
for i in range(n):
    for j in range(n):
        Iout[kmap[i, j]] += 1.0 * x[i] * y[j]
print("    uniform weights -> discrete convolution x*y:", np.allclose(Iout, np.convolve(x, y)))

# (6) Connectivity per wire: K_{n,n,n} vs K_{1.5n,1.5n}
m = 12
print("(6) 3n wires: tri-grid devices =", 3 * m * m, " crossbar (1.5n x 1.5n) =", int(2.25 * m * m))
