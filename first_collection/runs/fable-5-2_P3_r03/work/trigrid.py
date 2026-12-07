"""Tri-grid memristor array: checks on Rachel's 5+5+5 wire triangular layout.
Index convention read off the drawing: node R_ij sits on a_i, b_j and c_k with k = i - j + 2."""
import numpy as np
rng = np.random.default_rng(0)
N, S = 5, 2
nodes = [(i, j, i - j + S) for i in range(N) for j in range(N) if 0 <= i - j + S < N]
print("triple points:", len(nodes), " a-b crossings with no c wire:", N*N - len(nodes))

# ---------- Case 1: passive two-terminal devices (a delta of 3 memristors per node) ----------
Gab, Gbc, Gca = np.zeros((N, N)), np.zeros((N, N)), np.zeros((N, N))
for i, j, k in nodes:
    Gab[i, j], Gbc[j, k], Gca[k, i] = rng.uniform(0.1, 1, 3)
A, B, C = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)
W = np.zeros((3*N, 3*N))
W[A, B], W[B, C], W[C, A] = Gab, Gbc, Gca
W = W + W.T
L = np.diag(W.sum(1)) - W                      # weighted Laplacian of the tripartite graph
Va = rng.normal(size=N)

# (1a) drive A, virtual-ground B and C: two independent mat-vecs at once
I = L @ np.r_[Va, np.zeros(2*N)]
print("1a  I_B == -Gab^T Va:", np.allclose(I[B], -Gab.T @ Va), "| I_C == -Gca Va:", np.allclose(I[C], -Gca @ Va))

# (1b) drive A, ground C, FLOAT B: skip path + normalised two-hop path
Db = np.diag(L[B, B].diagonal())
Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)
Ic = L[C, A] @ Va + L[C, B] @ Vb
print("1b  I_C == -(Gca + Gbc^T Db^-1 Gab^T) Va:", np.allclose(Ic, -(Gca + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va))

# (1c) drive A, FLOAT B and C: a genuine linear solve; transfer matrix is row-stochastic
F = slice(N, 3*N)
T = np.linalg.solve(L[F, F], -L[F, A])
print("1c  transfer matrix >= 0:", (T > -1e-12).all(), "| rows sum to 1:", np.allclose(T.sum(1), 1))
print("    L_FF is diagonal?", np.allclose(L[F, F], np.diag(L[F, F].diagonal())), "(False => real matrix inversion)")
# bipartite comparison: float the columns of an ordinary crossbar -> floating block is diagonal
print("    ordinary crossbar floating block diagonal? True by construction (no column-column devices)")

# ---------- Case 2: one gated (three-terminal) device per node: I = g * Vc * (Va - Vb) ----------
a, b, c = rng.normal(size=N), rng.normal(size=N), rng.normal(size=N)
Ib = np.zeros(N); Ia = np.zeros(N)
for i, j, k in nodes:
    Ib[j] += a[i] * c[k]        # drive a, gate c, read b at virtual ground (uniform g = 1)
    Ia[i] += b[j] * c[k]        # drive b, gate c, read a
print("2a  read on B  == cross-correlation of a with c (central 5 lags):",
      np.allclose(Ib, np.correlate(a, c, 'full')[N-1-S:2*N-1-S]))
print("2b  read on A  == convolution b*c (central 5 of 9 terms):",
      np.allclose(Ia, np.convolve(b, c, 'full')[S:S+N]))
# polynomial product example
p, q = np.array([1, 2, 0, 0, 0.]), np.array([0, 0, 1, 3, 0.])   # (1+2x) and (x^2+3x^3) with c offset
Ia = np.zeros(N)
for i, j, k in nodes: Ia[i] += p[j] * q[k]
print("2c  (1+2x)*(x^2+3x^3) full coeffs:", np.convolve(p, q)[:6], "-> array reads x^2..x^6:", Ia)
