"""Tri-grid checks, using the indexing in the sketch: R_ij sits on a_i, b_j and c_k with k = i - j + 2."""
import numpy as np
rng = np.random.default_rng(0)
n = 5
sites = [(i, j, i - j + 2) for i in range(n) for j in range(n) if 0 <= i - j + 2 < n]
print("triple points:", len(sites), "| pairwise a-b crossings:", n * n)

# --- Case 1: multiplying 3-terminal element, I = g * Vc * (Va - Vb), b lines at virtual ground
a, c = rng.normal(size=n), rng.normal(size=n)
Ib = np.zeros(n)
for i, j, k in sites:
    Ib[j] += a[i] * c[k]                      # uniform g = 1
print("b = corr(a,c), 'same':", np.allclose(Ib, np.correlate(a, c, mode="same")))

b = rng.normal(size=n)
Ia = np.zeros(n)
for i, j, k in sites:
    Ia[i] += b[j] * c[k]                      # read out on a instead
print("a = conv(b,c), 'same':", np.allclose(Ia, np.convolve(b, c, mode="same")))

# --- Case 2: passive delta of 3 two-terminal conductances per site; a driven, c grounded, b floating
Gab, Gbc, Gac = np.zeros((n, n)), np.zeros((n, n)), np.zeros((n, n))
for i, j, k in sites:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1, 3)
N = 3 * n                                      # nodes: a(0..4) b(5..9) c(10..14)
L = np.zeros((N, N))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i, j, k in sites:
    add(i, n + j, Gab[i, j]); add(n + j, 2 * n + k, Gbc[j, k]); add(i, 2 * n + k, Gac[i, k])
Va = rng.normal(size=n)
Vb = np.linalg.solve(L[n:2*n, n:2*n], -L[n:2*n, :n] @ Va)   # KCL on floating b lines, Vc = 0
Ic = -(L[2*n:, :n] @ Va + L[2*n:, n:2*n] @ Vb)              # current into the c virtual grounds
D = np.diag(Gab.sum(0) + Gbc.sum(1))
print("Ic = (Gac^T + Gbc^T D^-1 Gab^T) Va:", np.allclose(Ic, (Gac.T + Gbc.T @ np.linalg.inv(D) @ Gab.T) @ Va))
