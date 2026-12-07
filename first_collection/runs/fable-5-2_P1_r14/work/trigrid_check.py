"""Tri-grid crossbar sanity checks, using the geometry of the sketch:
a_i x b_j cross at node (i,j); c_k runs along the diagonal i - j = k - 2.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5
off = 2  # c_k touches nodes with i - j = k - off

# ---- which crossings exist -------------------------------------------------
triples = [(i, j, i - j + off) for i in range(N) for j in range(N)
           if 0 <= i - j + off < N]
print("a-b crossings:", N * N, "| triple points:", len(triples))

# two-terminal devices: one per wire pair at each triple point
Gab = rng.uniform(0.1, 1, (N, N))            # every a-b pair crosses
Gac = np.zeros((N, N)); Gbc = np.zeros((N, N))
for i, j, k in triples:
    Gac[i, k] = rng.uniform(0.1, 1)
    Gbc[j, k] = rng.uniform(0.1, 1)
print("a-c devices:", (Gac > 0).sum(), "| b-c devices:", (Gbc > 0).sum())

# ---- full nodal analysis: wires are the only electrical nodes ---------------
n = 3 * N
A = np.zeros((n, n))                          # weighted adjacency
A[:N, N:2*N] = Gab; A[:N, 2*N:] = Gac; A[N:2*N, 2*N:] = Gbc
A = A + A.T
L = np.diag(A.sum(1)) - A                     # current INTO the network = L @ V

# Mode 1: everything driven -> three superposed MVMs
Va, Vb, Vc = rng.normal(size=(3, N))
I = L @ np.r_[Va, Vb, Vc]
Ib_formula = Gab.sum(0) * Vb + Gbc.sum(1) * Vb - Gab.T @ Va - Gbc @ Vc
print("mode 1 (all driven) matches superposition:", np.allclose(I[N:2*N], Ib_formula))

# Mode 2: a driven, b at virtual ground, c floating -> Kron reduction
Vb0 = np.zeros(N)
Dc = np.diag(Gac.sum(0) + Gbc.sum(0))
Vc_float = np.linalg.solve(Dc, Gac.T @ Va + Gbc.T @ Vb0)
Ib = (L @ np.r_[Va, Vb0, Vc_float])[N:2*N]
Geff = Gab + Gac @ np.linalg.inv(Dc) @ Gbc.T
print("mode 2 KCL on floating c wires ~0:", np.allclose((L @ np.r_[Va, Vb0, Vc_float])[2*N:], 0))
print("mode 2 I_b = -(Gab + Gac Dc^-1 Gbc^T)^T Va:", np.allclose(Ib, -Geff.T @ Va))
print("   rank of c-mediated term:", np.linalg.matrix_rank(Gac @ np.linalg.inv(Dc) @ Gbc.T))

# ---- Mode 3: three-terminal multiplying node (ideal) -----------------------
# node (i,j) injects W_ij * x_i * y_j into the c wire on its diagonal
x, y = rng.normal(size=(2, N))
W = np.ones((N, N))
Ic = np.zeros(N)
for i, j, k in triples:
    Ic[k] += W[i, j] * x[i] * y[j]
full = np.correlate(x, y, mode="full")        # lags -(N-1)..(N-1)
print("mode 3 c-currents == cross-correlation at lags -2..2:",
      np.allclose(Ic, full[N - 1 - off: N - 1 + off + 1]))
# reverse the b ordering -> convolution / polynomial product (central coefficients)
Ic2 = np.zeros(N)
for i, j, k in triples:
    Ic2[k] += x[i] * y[::-1][j]
conv = np.convolve(x, y)                      # coefficients 0..2N-2
print("        reversed b -> polynomial-product coeffs:",
      np.allclose(Ic2, conv[N - 1 - off: N - 1 + off + 1]))

# ---- device count per wire --------------------------------------------------
for n_ in (5, 32, 256):
    print(f"wires={3*n_}: tripartite pairs={3*n_*n_}, best bipartite split={(3*n_//2)*(3*n_-3*n_//2)}")
