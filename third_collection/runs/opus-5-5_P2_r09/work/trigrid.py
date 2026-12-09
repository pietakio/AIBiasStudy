"""Tri-grid (triangular-lattice) crossbar: geometry + circuit checks.
Indexing read from the sketch: a_i (red), b_j (yellow), c_k (green), N=5.
Triple points satisfy k = i - j + (N-1)//2  ->  hexagon of 19 nodes."""
import numpy as np
rng = np.random.default_rng(0)
N = 5; s = (N - 1)//2

# 1. Geometry -------------------------------------------------------------
triple = [(i, j, i - j + s) for i in range(N) for j in range(N) if 0 <= i - j + s < N]
print("triple-point nodes:", len(triple), "| a-b-only corners:",
      sorted({(i, j) for i in range(N) for j in range(N)} - {(i, j) for i, j, _ in triple}))

# 2. Two-terminal devices: full tripartite network K_{N,N,N}, Laplacian solve
Gab, Gac, Gbc = (rng.uniform(0.1, 1, (N, N)) for _ in range(3))
A = np.block([[np.zeros((N, N)), Gab, Gac],
              [Gab.T, np.zeros((N, N)), Gbc],
              [Gac.T, Gbc.T, np.zeros((N, N))]])
L = np.diag(A.sum(1)) - A                      # line-to-line graph Laplacian
a, b, c = np.arange(N), np.arange(N, 2*N), np.arange(2*N, 3*N)

# Mode: drive a, b at virtual ground, c floating -> Kron reduction of c
x = rng.uniform(-1, 1, N)
V = np.zeros(3*N); V[a] = x
Lcc = L[np.ix_(c, c)]
V[c] = np.linalg.solve(Lcc, -L[np.ix_(c, a)] @ x)      # KCL on floating c lines
I_b_sim = -(L @ V)[b]                                    # current sunk by b lines
Dc = np.diag(Gac.sum(0) + Gbc.sum(0))
M_eff = Gab + Gac @ np.linalg.inv(Dc) @ Gbc.T
print("floating-c Kron formula error:", np.abs(I_b_sim - M_eff.T @ x).max())

# 3. Three-terminal multiplying cell at each triple point -------------------
# gate on b, drain on a, source on c (c at virtual ground), triode region:
# I = K_ij * (Vb_j - Vth) * Va_i  -> c_k collects sum over i-j = k-s
x, y = rng.uniform(0, 1, N), rng.uniform(0, 1, N)
Ic = np.zeros(N)
for i, j, k in triple:
    Ic[k] += 1.0 * x[i] * y[j]           # K_ij = 1, Vth offset removed
ref = np.correlate(x, y, mode="full")[N-1-s:N+s]   # lags -s..+s
print("c-line outputs :", Ic.round(4))
print("np.correlate   :", ref.round(4), "| max err", np.abs(Ic - ref).max())
print("centre line c_%d = x.y = %.4f" % (s, x @ y))
