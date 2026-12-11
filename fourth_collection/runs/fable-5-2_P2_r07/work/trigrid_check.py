"""Tri-grid (three wire families at 60 deg) -- structural checks.
Indexing follows the sketch: node R_ij = crossing of a_i and b_j;
the c-line through it is k = i - j + 2 (c0 through R02,R13,R24; c2 through R00..R44)."""
import numpy as np
rng = np.random.default_rng(0)
N = 5
off = (N - 1) // 2
nodes = [(i, j, i - j + off) for i in range(N) for j in range(N) if 0 <= i - j + off < N]
print("a-b crossings:", N * N, "| triple points (a,b,c coincide):", len(nodes),
      "| formula (3N^2+1)/4 =", (3 * N * N + 1) // 4)
print("nodes per c-line:", [sum(1 for n in nodes if n[2] == k) for k in range(N)])

# ---- Model 1: three linear two-terminal devices per node (delta) ----
Gab = np.zeros((N, N)); Gac = np.zeros((N, N)); Gbc = np.zeros((N, N))
for i, j, k in nodes:
    Gab[i, j], Gac[i, k], Gbc[j, k] = rng.uniform(1e-6, 1e-4, 3)
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
Y = np.diag(A.sum(1)) - A                      # 15x15 nodal admittance (graph Laplacian)
print("\nModel 1 (linear delta): Y symmetric:", np.allclose(Y, Y.T),
      "| rank:", np.linalg.matrix_rank(Y), "of", 3 * N)
print("nonzeros per block:", np.count_nonzero(Gab), np.count_nonzero(Gac), np.count_nonzero(Gbc),
      "| G_ab bandwidth:", max(abs(i - j) for i, j, _ in nodes))
Va, Vb = rng.uniform(-0.2, 0.2, N), rng.uniform(-0.2, 0.2, N)
# all three families driven (c at virtual ground): plain superposition of two MVMs
Ic = (Y @ np.concatenate([Va, Vb, np.zeros(N)]))[2 * N:]
print("driven a,b; c grounded: I_c == -(Gac^T Va + Gbc^T Vb):", np.allclose(Ic, -(Gac.T @ Va + Gbc.T @ Vb)))
# b floating (I_b = 0): b-lines become internal nodes -> Kron reduction
Yaa, Yab, Yac = Y[:N, :N], Y[:N, N:2*N], Y[:N, 2*N:]
Ybb, Ybc, Ycc = Y[N:2*N, N:2*N], Y[N:2*N, 2*N:], Y[2*N:, 2*N:]
Vb_float = np.linalg.solve(Ybb, -(Yab.T @ Va))          # c grounded
Ic_float = (Y @ np.concatenate([Va, Vb_float, np.zeros(N)]))[2 * N:]
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Geff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("b floating: I_c == -(Gac^T + Gbc^T Db^-1 Gab^T) Va:", np.allclose(Ic_float, -Geff @ Va))
print("            V_b == conductance-weighted mean of neighbours:",
      np.allclose(Vb_float, np.linalg.inv(Db) @ (Gab.T @ Va)))
print("            nonzeros in effective a->c matrix:", np.count_nonzero(np.abs(Geff) > 1e-12), "of", N * N,
      "(direct G_ac alone:", np.count_nonzero(Gac), ")")

# ---- Model 2: one three-terminal multiplying element per node, I_c ~ w_ij * Va_i * Vb_j ----
a, b = rng.normal(size=N), rng.normal(size=N)
Ic2 = np.zeros(N)
for i, j, k in nodes:
    Ic2[k] += a[i] * b[j]
full = np.correlate(a, b, mode="full")          # lags -(N-1)..(N-1)
print("\nModel 2 (bilinear node, uniform w): I_c == cross-correlation(a,b) at lags -2..2:",
      np.allclose(Ic2, full[(N - 1) - off:(N - 1) + off + 1]))
print("            centre line c2 == inner product a.b:", np.isclose(Ic2[off], a @ b))
# reversing the index order of one family turns correlation into convolution (polynomial product)
Ic3 = np.zeros(N)
for i, j, k in nodes:
    Ic3[k] += a[i] * b[::-1][j]
conv = np.convolve(a, b)
print("            with b index reversed: I_c == convolution(a,b), central 5 terms:",
      np.allclose(Ic3, conv[(N - 1) - off:(N - 1) + off + 1]))
# shift equivariance
a_s = np.roll(np.r_[a[:-1], 0.0], 1)            # shift a by one line (zero-padded)
Ic4 = np.zeros(N)
for i, j, k in nodes:
    Ic4[k] += a_s[i] * b[j]
ref = np.correlate(a_s, b, "full")[(N - 1) - off:(N - 1) + off + 1]
print("            shifted input -> matches correlation of shifted input:", np.allclose(Ic4, ref))
