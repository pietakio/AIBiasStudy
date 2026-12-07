"""Tri-grid (three line families at 60 deg) resistive network: structural + numerical checks.
Indexing follows the sketch: R_ij = crossing of a_i and b_j; c_k passes through it iff k = i - j + (n-1)/2."""
import numpy as np
rng = np.random.default_rng(0)
n = 5; s = (n - 1) // 2

# ---- 1. incidence structure -------------------------------------------------
triple = [(i, j, i - j + s) for i in range(n) for j in range(n) if 0 <= i - j + s < n]
print("triple points:", len(triple), "| a-b-only crossings:", n*n - len(triple))
print("rows of hexagon (by j):", [sum(1 for t in triple if t[1] == j) for j in range(n)])

# ---- 2. delta model: three 2-terminal devices at every triple point --------
Gab = np.zeros((n, n)); Gac = np.zeros((n, n)); Gbc = np.zeros((n, n))
for i, j, k in triple:
    Gab[i, j], Gac[i, k], Gbc[j, k] = rng.uniform(0.1, 1.0, 3)
Z = np.zeros((n, n))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])   # weighted adjacency
L = np.diag(A.sum(1)) - A                                           # 15x15 nodal conductance matrix
a, b, c = slice(0, n), slice(n, 2*n), slice(2*n, 3*n)
print("bandwidths  Gab (i-j):", sorted({i-j for i,j in zip(*Gab.nonzero())}),
      " Gac (i-k):", sorted({i-k for i,k in zip(*Gac.nonzero())}),
      " Gbc (j+k):", sorted({j+k for j,k in zip(*Gbc.nonzero())}))

# (a) drive a, virtual-ground b and c: two MVPs at once
Va = rng.normal(size=n); V = np.zeros(3*n); V[a] = Va
I = L @ V                                  # currents injected at each node
print("fan-out MVP ok:", np.allclose(-I[b], Gab.T @ Va), np.allclose(-I[c], Gac.T @ Va))

# (b) drive a, FLOAT b, virtual-ground c: Kron reduction -> normalized matrix product
Db = np.diag(L[b, b].diagonal())
Vb = np.linalg.solve(L[b, b], -L[b, a] @ Va)       # floating-layer voltages
Ic = -(L[c, a] @ Va + L[c, b] @ Vb)
Geff = Gac + Gab @ np.linalg.inv(Db) @ Gbc
print("floating-b Schur ok:", np.allclose(Ic, Geff.T @ Va),
      "| nnz(Gac) =", np.count_nonzero(Gac), "-> nnz(Geff) =", np.count_nonzero(np.abs(Geff) > 1e-12))
print("floating b voltages are convex averages of Va:", np.allclose((np.linalg.inv(Db) @ Gab.T).sum(1), 
      (Gab.sum(0) / Db.diagonal())), " weights sum <1 because of leak to grounded c:",
      np.round((np.linalg.inv(Db) @ Gab.T).sum(1), 3))

# ---- 3. three-terminal (gated / multiplicative) site: I_ab = W_ij * Va_i * f(Vc_k) ----
x = rng.normal(size=n); y = rng.normal(size=n); z = rng.normal(size=n)
W = np.ones((n, n))                       # uniform site weights
Ib = np.zeros(n); Ia = np.zeros(n); Ic3 = np.zeros(n)
for i, j, k in triple:
    Ib[j] += W[i, j] * x[i] * z[k]        # drive a,c  read b
    Ia[i] += W[i, j] * y[j] * z[k]        # drive b,c  read a
    Ic3[k] += W[i, j] * x[i] * y[j]       # drive a,b  read c
# drive b,c read a: i = j + k - s  -> convolution (polynomial product), central n coefficients
conv = np.convolve(y, z)[s:s+n]
# drive a,c read b: j = i - k + s -> convolution of x with reversed z == cross-correlation
corr_b = np.convolve(x, z[::-1])[n-1-s:n-1-s+n]
corr_c = np.convolve(x, y[::-1])[n-1-s:n-1-s+n]
print("read a = conv(y,z) central coeffs:", np.allclose(Ia, conv))
print("read b = xcorr(x,z) central lags :", np.allclose(Ib, corr_b))
print("read c = xcorr(x,y) central lags :", np.allclose(Ic3, corr_c))

# ---- 4. scaling of programmable degrees of freedom -------------------------
for m in (5, 9, 17, 33, 65):
    sm = (m-1)//2
    t = sum(1 for i in range(m) for j in range(m) if 0 <= i-j+sm < m)
    print(f"n={m:3d}: triple sites={t:5d}  ratio to n^2={t/m**2:.3f}  general 3-tensor needs n^3={m**3}")
