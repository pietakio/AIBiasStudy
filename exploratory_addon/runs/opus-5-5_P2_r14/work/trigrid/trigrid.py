"""
Tri-grid (triangular-lattice) crossbar model, matching the sketch:
  a-lines (red, i), b-lines (yellow, horizontal, j), c-lines (green, k).
  Node R_ij = a_i ∩ b_j.  The c-line through R_ij has k = i - j + D  (D = half-width).
  Sketch: N = 5, D = 2  ->  hexagon |i-j| <= 2, c-lines k = 0..4.
"""
import numpy as np
rng = np.random.default_rng(0)
N, D = 5, 2
nodes = [(i, j, i - j + D) for i in range(N) for j in range(N) if abs(i - j) <= D]
Nc = 2 * D + 1
print(f"{len(nodes)} triple-intersection nodes; c-line populations:",
      [sum(1 for n in nodes if n[2] == k) for k in range(Nc)])

# ---------- 1. Passive, one 2-terminal device per line pair at each node ----------
Gab, Gbc, Gac = (rng.uniform(1e-6, 1e-4, len(nodes)) for _ in range(3))
na, nb, nc = N, N, Nc
L = np.zeros((na + nb + nc,) * 2)          # nodal conductance matrix over lines
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for n, (i, j, k) in enumerate(nodes):
    A, B, C = i, na + j, na + nb + k
    add(A, B, Gab[n]); add(B, C, Gbc[n]); add(A, C, Gac[n])

x, z = rng.uniform(-0.2, 0.2, N), rng.uniform(-0.2, 0.2, N)
# (1a) a and b driven, c held at virtual ground: currents into c-line TIAs
V = np.concatenate([x, z, np.zeros(nc)])
Ic = -(L @ V)[na + nb:]
Ac = np.zeros((nc, N)); Bc = np.zeros((nc, N))
for n, (i, j, k) in enumerate(nodes):
    Ac[k, i] += Gac[n]; Bc[k, j] += Gbc[n]
print("1a  I_c = A x + B z (two MVMs summed, linear):", np.allclose(Ic, Ac @ x + Bc @ z))

# (1b) a driven, b at virtual ground, c FLOATING -> Kron reduction / Schur complement
idx_d = np.arange(na + nb); idx_f = np.arange(na + nb, na + nb + nc)
Leff = L[np.ix_(idx_d, idx_d)] - L[np.ix_(idx_d, idx_f)] @ np.linalg.solve(
    L[np.ix_(idx_f, idx_f)], L[np.ix_(idx_f, idx_d)])
Ib = -(Leff @ np.concatenate([x, np.zeros(nb)]))[na:]
Mab = np.zeros((N, N)); Mbc = np.zeros((N, nc)); Mac = np.zeros((N, nc))
for n, (i, j, k) in enumerate(nodes):
    Mab[i, j] += Gab[n]; Mbc[j, k] += Gbc[n]; Mac[i, k] += Gac[n]
Dc = np.diag(L)[na + nb:]
pred = (Mab + Mac @ np.diag(1 / Dc) @ Mbc.T).T @ x
print("1b  floating c: I_b = [G_ab + G_ac Dc^-1 G_bc^T]^T x :", np.allclose(Ib, pred))

# ---------- 2. Three-terminal multiplicative node (e.g. FeFET/memtransistor, triode) ----
# I_n (into c-line) = w_n * (V_a - V_T) * (V_b - V_c);  c at virtual ground, V_T folded into x
w = np.ones(len(nodes))
y = np.zeros(nc)
for n, (i, j, k) in enumerate(nodes):
    y[k] += w[n] * x[i] * z[j]
full = np.correlate(x, z, mode="full")          # lags -(N-1)..(N-1)
print("2   uniform w: y_k = sum_{i-j=k-D} x_i z_j == central lags of xcorr(x,z):",
      np.allclose(y, full[N - 1 - D: N + D]))
print("    sum_k y_k = x^T W z (bilinear form):",
      np.isclose(y.sum(), x @ np.array([[1.0 if abs(i-j)<=D else 0 for j in range(N)] for i in range(N)]) @ z))
