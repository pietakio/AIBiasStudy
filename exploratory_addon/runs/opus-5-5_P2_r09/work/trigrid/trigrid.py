import numpy as np
rng = np.random.default_rng(0)
N, off = 5, 2                       # 5 lines per family; c index k = i - j + 2 (read from sketch)
nodes = [(i, j, i-j+off) for i in range(N) for j in range(N) if 0 <= i-j+off < N]
print("triple-point nodes:", len(nodes))          # expect 19 (hexagon), not 25

# --- Case 1: passive linear devices, a 'delta' of 3 conductances at each triple point ---
Gab, Gbc, Gac = (np.zeros((N, N)) for _ in range(3))
for i, j, k in nodes:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(1e-6, 1e-4, 3)
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(A.sum(1)) - A                        # network Laplacian: I = L V
assert np.allclose(L, L.T)                       # reciprocal and symmetric: still a matrix map

# Mode: drive a, b grounded (virtual ground), c left floating (I_c = 0)
a, b, c = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)
Va = rng.uniform(0, 0.2, N)
Vc = np.linalg.solve(L[c, c], -L[c, a] @ Va)     # floating c settles
Ib = L[b, a] @ Va + L[b, c] @ Vc                 # current into grounded b lines
Dc = np.diag(L[c, c].diagonal())
Geff = Gab + Gac @ np.linalg.inv(Dc) @ Gbc.T     # Kron reduction (exact here because
print("Kron/Schur check:", np.allclose(-Ib, Geff.T @ Va))  # there are no c-c couplings)

# --- Case 2: multiplicative 3-terminal cell, I_node = w_ij * V_a[i] * V_b[j] onto line c_k ---
x, y = rng.normal(size=N), rng.normal(size=N)
Ic = np.zeros(N)
for i, j, k in nodes:
    Ic[k] += x[i] * y[j]                         # w = 1
full = np.correlate(x, y, mode="full")           # lags -(N-1)..(N-1)
lags = np.arange(-(N-1), N)
print("c-line readout == cross-correlation at lags -2..2:",
      np.allclose(Ic, [full[lags == k-off][0] for k in range(N)]))
