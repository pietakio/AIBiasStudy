"""Tri-grid memristor network: nodal-analysis experiments.
Site (i,j): a-line i, b-line j, c-line k = i - j + (N-1)  (diagonals, as in the sketch)."""
import numpy as np
rng = np.random.default_rng(1)
N = 5
K = 2*N - 1
c_of = lambda i, j: i - j + (N - 1)

# Pairwise memristors at every triple point: a-b, b-c, a-c
Gab = rng.uniform(0.1, 1, (N, N))
Gbc = np.zeros((N, K)); Gac = np.zeros((N, K))
for i in range(N):
    for j in range(N):
        Gbc[j, c_of(i, j)] = rng.uniform(0.1, 1)
        Gac[i, c_of(i, j)] = rng.uniform(0.1, 1)

def laplacian():
    n = N + N + K
    W = np.zeros((n, n))
    A, B, C = slice(0, N), slice(N, 2*N), slice(2*N, n)
    W[A, B] = Gab; W[B, C] = Gbc; W[A, C] = Gac
    W = W + W.T
    return np.diag(W.sum(1)) - W

def solve(Va, Vb=None, Vc=None):
    """Lines with given voltage are driven; lines given None float. Returns all V and injected I."""
    L = laplacian(); n = L.shape[0]
    fixed = np.full(n, np.nan)
    fixed[:N] = Va if Va is not None else np.nan
    if Vb is not None: fixed[N:2*N] = Vb
    if Vc is not None: fixed[2*N:] = Vc
    d = ~np.isnan(fixed); f = ~d
    V = fixed.copy()
    if f.any():
        V[f] = np.linalg.solve(L[np.ix_(f, f)], -L[np.ix_(f, d)] @ fixed[d])
    return V, L @ V   # I = current injected into each line

x = rng.uniform(-1, 1, N); y = rng.uniform(-1, 1, N)

# 1) All lines driven (c at virtual ground): output on c lines
_, I = solve(x, y, np.zeros(K))
Ic = -I[2*N:]
print("1) Ic == Gac^T x + Gbc^T y :", np.allclose(Ic, Gac.T @ x + Gbc.T @ y))

# 2) Superposition test: is there ANY x*y cross term? (would be needed for a 3-tensor)
f = lambda x, y: -solve(x, y, np.zeros(K))[1][2*N:]
cross = f(x, y) - f(x, 0*y) - f(0*x, y)
print("2) max |cross term x*y|      :", np.abs(cross).max(), "-> purely linear")

# 3) Float the b layer, drive a, ground c: Kron reduction / Schur complement
_, I = solve(x, None, np.zeros(K))
Ic_float = -I[2*N:]
Db = Gab.sum(0) + Gbc.sum(1)                    # total conductance at each b line
Geff = Gac + Gab @ np.diag(1/Db) @ Gbc           # a->c effective coupling
print("3) floating-b Ic == (Gac + Gab Db^-1 Gbc)^T x :", np.allclose(Ic_float, Geff.T @ x))

# 4) Multiplicative sites (memtransistor: a=source, c=drain, b=gate)
#    I_site = g_ij * (1 + kappa*Vb_j) * Va_i ; summed along c-line k = i - j
kappa = 0.3
g = np.ones((N, N))
Ic_mt = np.zeros(K)
for i in range(N):
    for j in range(N):
        Ic_mt[c_of(i, j)] += g[i, j] * (1 + kappa*y[j]) * x[i]
Ic_base = np.zeros(K)                             # same read with gates at 0
for i in range(N):
    for j in range(N):
        Ic_base[c_of(i, j)] += g[i, j] * x[i]
corr = np.correlate(x, y, mode="full")            # sum_{i-j=k} x_i y_j
print("4) memtransistor tri-grid gives cross-correlation:",
      np.allclose((Ic_mt - Ic_base)/kappa, corr))
