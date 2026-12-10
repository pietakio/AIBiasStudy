"""Tri-grid (three wire families on a triangular lattice) -- sanity checks.
Convention: wires a_i, b_j, c_k (i,j,k = 0..n-1) meet at a triple point iff i+j+k = s.
For the drawn 5+5+5 hexagon, n = 5, s = 6."""
import numpy as np
rng = np.random.default_rng(0)
n, s = 5, 6

# 1. Geometry / device count
triples = [(i, j, s - i - j) for i in range(n) for j in range(n) if 0 <= s - i - j < n]
print(f"triple points: {len(triples)}  | pairwise crossings per family pair: {n*n}"
      f"  | two-wire crossings outside hexagon per pair: {n*n-len(triples)}")
mask = np.array([[0 <= s - i - j < n for j in range(n)] for i in range(n)])
print("a-b sites that are triple points (rows i, cols j):\n", mask.astype(int))

# 2. Linear regime: pairwise two-terminal conductances at each triple point
Gab = rng.uniform(0.1, 1, (n, n)) * mask      # a_i - b_j
Gbc = rng.uniform(0.1, 1, (n, n)) * mask      # b_j - c_k
Gac = rng.uniform(0.1, 1, (n, n)) * mask      # a_i - c_k
Z = np.zeros((n, n))
W = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
Y = np.diag(W.sum(1)) - W                     # 15x15 nodal admittance (graph Laplacian)
A, B, C = slice(0, n), slice(n, 2*n), slice(2*n, 3*n)
Va = rng.uniform(-1, 1, n)

# mode (i): drive A, B and C at virtual ground -> two MVMs
V = np.zeros(3*n); V[A] = Va; I = Y @ V
print("mode i  : I_b = -Gab^T Va :", np.allclose(I[B], -Gab.T @ Va),
      "| I_c = -Gac^T Va :", np.allclose(I[C], -Gac.T @ Va))

# mode (iii): drive A, C at virtual ground, B floating -> Kron reduction
Vb = np.linalg.solve(Y[B, B], -Y[B, A] @ Va)
V = np.zeros(3*n); V[A] = Va; V[B] = Vb; I = Y @ V
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Geff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("mode iii: I_c = -(Gac^T + Gbc^T Db^-1 Gab^T) Va :", np.allclose(I[C], -Geff @ Va),
      "| floating-B KCL residual:", np.abs(I[B]).max())

# 3. Multiplicative three-terminal site: i_c contribution = w_ij * a_i * b_j at (i, j, k=s-i-j)
a, b = rng.uniform(-1, 1, n), rng.uniform(-1, 1, n)
Ic = np.zeros(n)
for i, j, k in triples:
    Ic[k] += a[i] * b[j]
# c_k collects anti-diagonal i+j = s-k ; reverse to index by i+j = 2..6
print("mode NL : c-line currents == np.convolve(a,b,'same') :",
      np.allclose(Ic[::-1], np.convolve(a, b, mode='same')))

# 4. Sneak paths: two-terminal conductance seen between one a and one b wire, all else floating
def geff(Y, p, q):
    keep = [x for x in range(Y.shape[0]) if x != q]          # ground q
    rhs = np.zeros(len(keep)); rhs[keep.index(p)] = 1.0
    v = np.linalg.solve(Y[np.ix_(keep, keep)], rhs)
    return 1.0 / v[keep.index(p)]
def lap(W): return np.diag(W.sum(1)) - W
O = np.ones((n, n))
bip = lap(np.block([[Z, O], [O, Z]]))
tri_full = lap(np.block([[Z, O, O], [O, Z, O], [O, O, Z]]))
tri_hex = lap(np.block([[Z, mask, mask], [mask.T, Z, mask], [mask.T, mask.T, Z]]).astype(float))
print(f"uniform G=1, target device = 1:  5x5 crossbar reads {geff(bip,0,n):.3f} | "
      f"tri-grid (75 devices) reads {geff(tri_full,0,n):.3f} | "
      f"tri-grid hexagon only (57), site a2-b2 reads {geff(tri_hex,2,n+2):.3f}")
