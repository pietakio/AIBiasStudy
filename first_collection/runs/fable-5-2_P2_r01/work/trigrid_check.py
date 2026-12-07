"""Sanity checks for the tri-grid (three wire families at 60 deg) idea."""
import numpy as np
rng = np.random.default_rng(0)
N = 5; h = N // 2

# 1. Geometry: three families with normals at 0/120/240 deg (n_a+n_b+n_c = 0).
ang = np.deg2rad([0, 120, 240])
n = np.stack([np.cos(ang), np.sin(ang)], axis=1)
triples, ab_only = [], []
for i in range(-h, h + 1):
    for j in range(-h, h + 1):
        x = np.linalg.solve(n[:2], [i, j])        # crossing of a_i and b_j
        k = n[2] @ x                               # which c line passes through it
        assert abs(k + i + j) < 1e-12              # always k = -(i+j)
        (triples if abs(round(k)) <= h else ab_only).append((i, j, int(round(k))))
print(f"N={N}: a-b crossings={N*N}, triple points={len(triples)}, a-b only={len(ab_only)}")
print("formula (3N^2+1)/4 =", (3 * N * N + 1) // 4)

# 2. Pairwise (two-terminal) devices: tripartite Laplacian, float the b family.
Gab, Gbc, Gac = (rng.uniform(1e-6, 1e-4, (N, N)) for _ in range(3))
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(A.sum(1)) - A
Va = rng.uniform(-0.2, 0.2, N)
# unknowns: Vb (floating, zero net current). Vc = 0 (virtual ground).
Lbb = L[N:2*N, N:2*N]; Lba = L[N:2*N, :N]
Vb = np.linalg.solve(Lbb, -Lba @ Va)
Ic_nodal = (L @ np.concatenate([Va, Vb, np.zeros(N)]))[2*N:]
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Ic_formula = -(Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va
print("Schur/skip-connection formula matches nodal solve:", np.allclose(Ic_nodal, Ic_formula))

# 3. Three-terminal (gated) device at each triple point: I_b,j = sum_i W_ij * a_i * c_{-(i+j)}
a = rng.normal(size=N); c = rng.normal(size=N)
Ib = np.zeros(N)
for (i, j, k) in triples:
    Ib[j + h] += 1.0 * a[i + h] * c[k + h]         # uniform W = 1
# compare with cross-correlation/convolution: sum_i a_i c_{-(i+j)} = (a * c)[-j]
full = np.convolve(a, c)                           # index m = (i+h)+(k+h) = 2h - j
print("uniform-W gated tri-grid = central N taps of conv(a,c):",
      np.allclose(Ib, full[[2*h - j for j in range(-h, h + 1)]]))
