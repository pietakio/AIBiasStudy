"""Sanity checks for the tri-grid (three wire families a, b, c on a triangular lattice).
Geometry: line a_i, b_j, c_k meet at a common point iff i + j + k = s.
For N = 5 lines per family and a hexagonal active region, s = 6."""
import numpy as np
rng = np.random.default_rng(0)
N, s = 5, 6
verts = [(i, j, s - i - j) for i in range(N) for j in range(N) if 0 <= s - i - j < N]
print("triple points in hexagon:", len(verts), "| a-b crossings total:", N * N)

# ---- Case A: passive two-terminal memristors, one per wire pair at each vertex (delta) ----
Gab, Gbc, Gac = (np.zeros((N, N)) for _ in range(3))
for i, j, k in verts:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])   # 15-node adjacency
L = np.diag(A.sum(1)) - A                                           # graph Laplacian
Va = rng.uniform(-1, 1, N)

# A1: all lines clamped (b, c at virtual ground) -> two independent MVMs
I = L @ np.concatenate([Va, np.zeros(2 * N)])
print("clamped: I_b = -Gab^T Va :", np.allclose(I[N:2*N], -Gab.T @ Va),
      "| I_c = -Gac^T Va :", np.allclose(I[2*N:], -Gac.T @ Va))

# A2: b floating, c at virtual ground -> Kron reduction
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Vb = np.linalg.solve(Db, Gab.T @ Va)                  # floating lines = weighted means
I = L @ np.concatenate([Va, Vb, np.zeros(N)])
print("floating b: KCL on b satisfied:", np.allclose(I[N:2*N], 0),
      "| I_c = -(Gac^T + Gbc^T Db^-1 Gab^T) Va :",
      np.allclose(I[2*N:], -(Gac.T + Gbc.T @ np.linalg.solve(Db, Gab.T)) @ Va))
print("rows of Db^-1 Gab^T sum to <= 1 (sub-stochastic):",
      np.round(np.linalg.solve(Db, Gab.T).sum(1), 3))

# ---- Case B: multiplicative three-terminal vertex element, I = W_ij * a_i * b_j into c_k ----
a, b = rng.uniform(-1, 1, N), rng.uniform(-1, 1, N)
Ic = np.zeros(N)
for i, j, k in verts:
    Ic[k] += a[i] * b[j]                              # uniform weights
print("hexagon, uniform W: I_c reversed == np.convolve(a,b,'same'):",
      np.allclose(Ic[::-1], np.convolve(a, b, "same")))
Ic_corr = np.zeros(N)
for i, j, k in verts:
    Ic_corr[k] += a[i] * b[::-1][j]                   # feed b on reversed wire order
print("reversed b wiring gives cross-correlation:",
      np.allclose(Ic_corr[::-1], np.correlate(a, b, "same")))

# rhombus region (all 25 a-b crossings, needs 2N-1 = 9 c-lines) -> full convolution
Ifull = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        Ifull[i + j] += a[i] * b[j]
print("rhombus with 9 c-lines == full convolution:", np.allclose(Ifull, np.convolve(a, b)))

# three-fold symmetry: the same trilinear form read out on any family
W = {v: rng.uniform(0.1, 1) for v in verts}
c = rng.uniform(-1, 1, N)
T = sum(W[v] * a[v[0]] * b[v[1]] * c[v[2]] for v in verts)
ga = np.zeros(N); gb = np.zeros(N); gc = np.zeros(N)
for (i, j, k), w in W.items():
    ga[i] += w * b[j] * c[k]; gb[j] += w * a[i] * c[k]; gc[k] += w * a[i] * b[j]
print("T = a.ga = b.gb = c.gc:", np.allclose([a @ ga, b @ gb, c @ gc], T))
