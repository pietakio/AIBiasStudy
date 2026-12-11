"""Numerical checks for the tri-grid (three wire families at 60 degrees).
Index convention taken from the sketch: device label R_ij sits on a_i and b_j;
the c-line through that point is k = i - j + (N-1)/2.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5; off = (N - 1) // 2

# --- 1. geometry: which (i,j) crossings also carry a c-line?
pts = [(i, j, i - j + off) for i in range(N) for j in range(N) if 0 <= i - j + off < N]
print("a-b crossings:", N * N, "| triple points:", len(pts),
      "| missing:", sorted((i, j) for i in range(N) for j in range(N) if not 0 <= i - j + off < N))

# --- 2. linear two-terminal devices on every pair at each triple point
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in pts:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)

# full nodal (Laplacian) matrix on the 3N wires, ordering [a, b, c]
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(A.sum(1)) - A

Va = rng.uniform(-1, 1, N)
# a driven, c held at virtual ground, b floating -> solve KCL on b
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Vb = np.linalg.solve(Db, Gab.T @ Va)
V = np.concatenate([Va, Vb, np.zeros(N)])
I = L @ V
print("max |KCL residual| on floating b wires:", np.abs(I[N:2*N]).max())
Ic_nodal = -I[2*N:]                       # current flowing into the c virtual grounds
Ic_formula = (Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va
print("Kron-reduction formula matches nodal solve:", np.allclose(Ic_nodal, Ic_formula))

# --- 3. gated (three-terminal, multiplicative) device at each triple point
#        channel a_i -> b_j, conductance W_ij * c_k
W = np.zeros((N, N))
for i, j, k in pts: W[i, j] = 1.0        # uniform weights
a = rng.uniform(0, 1, N); c = rng.uniform(0, 1, N)
Ib = np.array([sum(W[i, j] * a[i] * c[i - j + off] for i in range(N) if 0 <= i - j + off < N)
               for j in range(N)])
print("uniform-weight gated tri-grid == cross-correlation of a and c:",
      np.allclose(Ib, np.correlate(a, c, mode="same")))
