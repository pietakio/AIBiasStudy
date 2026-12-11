"""Numerical checks for the tri-grid (three-family) memristor array.

Indexing read off the sketch: node R_ij lies on a_i and b_j, and on c_k with k = i - j + 2.
"""
import numpy as np

rng = np.random.default_rng(0)
n = 5

# ---------- 1. Geometry / incidence counts ----------
triple = [(i, j, i - j + 2) for i in range(n) for j in range(n) if 0 <= i - j + 2 < n]
ab_only = [(i, j) for i in range(n) for j in range(n) if not 0 <= i - j + 2 < n]
print("triple points:", len(triple), " a-b-only crossings:", len(ab_only))
print("formula (3n^2+1)/4 =", (3 * n * n + 1) // 4, " (n^2-1)/4 =", (n * n - 1) // 4)

# ---------- 2. Pairwise two-terminal devices: complete tripartite network ----------
A = rng.uniform(0.1, 1.0, (n, n))   # G_ab[i,j]
B = rng.uniform(0.1, 1.0, (n, n))   # G_bc[j,k]
C = rng.uniform(0.1, 1.0, (n, n))   # G_ac[i,k]
Da = np.diag(A.sum(1) + C.sum(1))
Db = np.diag(A.sum(0) + B.sum(1))
Dc = np.diag(C.sum(0) + B.sum(0))
L = np.block([[Da, -A, -C], [-A.T, Db, -B], [-C.T, -B.T, Dc]])
print("Laplacian row sums ~0:", np.allclose(L.sum(1), 0))

Va = rng.uniform(-1, 1, n)

# Mode 1: a driven, b and c at virtual ground
V = np.concatenate([Va, np.zeros(n), np.zeros(n)])
I = L @ V
print("Mode 1: I_b = -A^T Va:", np.allclose(I[n:2*n], -A.T @ Va),
      "| I_c = -C^T Va:", np.allclose(I[2*n:], -C.T @ Va))

# Mode 2: a driven, c grounded, b floating (zero net current) -- full nodal solve
Lbb = L[n:2*n, n:2*n]
Vb = np.linalg.solve(Lbb, -L[n:2*n, :n] @ Va)
V = np.concatenate([Va, Vb, np.zeros(n)])
Ic_read = -(L @ V)[2*n:]
Weff = C + A @ np.linalg.inv(Db) @ B
print("Mode 2: V_b = Db^-1 A^T Va:", np.allclose(Vb, np.linalg.inv(Db) @ A.T @ Va),
      "| I_c = (C + A Db^-1 B)^T Va:", np.allclose(Ic_read, Weff.T @ Va))
print("        W_eff entrywise >= 0:", (Weff >= 0).all())

# low-rank variant: fewer hidden (b) lines
nb = 2
A2 = rng.uniform(0.1, 1, (n, nb)); B2 = rng.uniform(0.1, 1, (nb, n))
Db2 = np.diag(A2.sum(0) + B2.sum(1))
print("        rank of two-hop term with n_b=2:", np.linalg.matrix_rank(A2 @ np.linalg.inv(Db2) @ B2))

# Mode 3: feedback -- amplifiers hold b at virtual ground by driving c
# KCL on b:  A^T Va + B Vc = 0  ->  Vc = -B^-1 A^T Va   (C is irrelevant: both ends source-driven)
Vc = -np.linalg.solve(B, A.T @ Va)
V = np.concatenate([Va, np.zeros(n), Vc])
print("Mode 3: net b-line current ~0 with Vc=-B^-1 A^T Va:", np.allclose((L @ V)[n:2*n], 0))
ev = np.linalg.eigvals(B)
print("        eig(B) real parts (random nonneg B):", np.round(np.sort(ev.real), 3))
Bdd = B + np.diag(B.sum(1))  # diagonally dominant variant
print("        min Re eig, diagonally dominant B:", np.round(np.linalg.eigvals(Bdd).real.min(), 3))

# ---------- 3. Multiplying 3-terminal element at each a-b crossing, summed on c ----------
# current injected on c_k:  sum over nodes on that c line of g_ij * u_i * v_j, with i - j = lag
u = rng.uniform(-1, 1, n); v = rng.uniform(-1, 1, n)
full = {}
for i in range(n):
    for j in range(n):
        full[i - j] = full.get(i - j, 0.0) + u[i] * v[j]
lags = np.array([full[l] for l in range(-(n - 1), n)])
print("Mode 4: c-line sums == cross-correlation(u,v), all 2n-1 lags:",
      np.allclose(lags, np.correlate(u, v, mode="full")))
print("        with j reversed -> polynomial product:",
      np.allclose(np.array([sum(u[i] * v[::-1][j] for i in range(n) for j in range(n) if i - j == l)
                            for l in range(-(n - 1), n)]),
                  np.convolve(u, v)))
print("        lags available with only 5 c lines: ", sorted({k - 2 for (_, _, k) in triple}))
