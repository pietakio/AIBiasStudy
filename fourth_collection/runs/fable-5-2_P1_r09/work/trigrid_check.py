"""Tri-grid memristor array: numerical checks of the claims.
Indexing follows the sketch: a_i and b_j cross at R_ij; c_k passes through R_ij when i - j = k - 2.
"""
import numpy as np
rng = np.random.default_rng(0)
n = 5
sites = [(i, j, i - j + 2) for i in range(n) for j in range(n) if 0 <= i - j + 2 < n]
print("triple points:", len(sites), " a-b only corners:", n*n - len(sites))

# --- 1. passive two-terminal devices on every pair at every triple point (a 'delta' per site)
Gab = np.zeros((n, n)); Gbc = np.zeros((n, n)); Gac = np.zeros((n, n))
for i, j, k in sites:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1, 3)

def laplacian(Gab, Gbc, Gac):
    W = np.zeros((3*n, 3*n))
    W[:n, n:2*n] = Gab; W[n:2*n, 2*n:] = Gbc; W[:n, 2*n:] = Gac
    W = W + W.T
    return np.diag(W.sum(1)) - W

L = laplacian(Gab, Gbc, Gac)
A, B, C = slice(0, n), slice(n, 2*n), slice(2*n, 3*n)

# mode 1: drive b and c, read a at virtual ground
vb, vc = rng.normal(size=n), rng.normal(size=n)
V = np.concatenate([np.zeros(n), vb, vc])
Ia = (L @ V)[A]
print("mode 1  I_a = -(Gab vb + Gac vc):", np.allclose(Ia, -(Gab @ vb + Gac @ vc)))

# mode 2: float b (I_b = 0), drive c, read a at virtual ground
Vb = np.linalg.solve(L[B, B], -L[B, C] @ vc)          # a held at 0
Ia = L[A, B] @ Vb + L[A, C] @ vc
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Weff = Gac + Gab @ np.linalg.inv(Db) @ Gbc
print("mode 2  I_a = -(Gac + Gab Db^-1 Gbc) vc:", np.allclose(Ia, -Weff @ vc))
S = np.linalg.inv(Db) @ np.hstack([Gab.T, Gbc])
print("        floating-b voltages = row-stochastic average of a,c voltages; row sums:", np.round(S.sum(1), 12))

# --- 2. gated (three-terminal, multiplicative) device: I_ij = g_ij * z_k * (Vb_j - Va_i)
g = np.zeros((n, n))
for i, j, k in sites: g[i, j] = rng.uniform(0.1, 1)
x, z = rng.normal(size=n), rng.normal(size=n)
M = np.zeros((n, n))
for i, j, k in sites: M[i, j] = g[i, j] * z[k]
T = np.array([[z[i-j+2] if 0 <= i-j+2 < n else 0 for j in range(n)] for i in range(n)])
print("mode 3  M(z) = g ∘ Toeplitz(z):", np.allclose(M, g * T))
g1 = (g > 0).astype(float)
print("        uniform g -> I_a = conv(z, x, 'same'):", np.allclose((g1 * T) @ x, np.convolve(z, x, mode='same')))
print("        I_a  :", np.round((g1*T) @ x, 4))
print("        conv :", np.round(np.convolve(z, x, mode='same'), 4))
