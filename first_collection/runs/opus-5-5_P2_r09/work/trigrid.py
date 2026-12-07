"""Tri-grid (three line families, triangular lattice) analysis.
Indexing from the sketch: a_i (red), b_j (yellow, horizontal), c_k (green).
Vertex R_ij exists iff k = i - j + s (s = (n-1)/2) lies in [0, n-1]  -> hexagon."""
import numpy as np
rng = np.random.default_rng(0)
n = 5; s = (n - 1)//2
V = [(i, j, i - j + s) for i in range(n) for j in range(n) if 0 <= i - j + s < n]
print("vertices in hexagon:", len(V), "(formula 3(n^2-1)/4+1 =", 3*(n*n-1)//4 + 1, ")")

# ---------- Case A: passive pairwise (delta) devices at every triple point ----------
A, B, C = range(0, n), range(n, 2*n), range(2*n, 3*n)
Gab = np.zeros((n, n)); Gbc = np.zeros((n, n)); Gac = np.zeros((n, n))
for i, j, k in V:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(1, 10, 3)
L = np.zeros((3*n, 3*n))
def link(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i, j, k in V:
    link(A[i], B[j], Gab[i, j]); link(B[j], C[k], Gbc[j, k]); link(A[i], C[k], Gac[i, k])

x, y = rng.normal(size=n), rng.normal(size=n)
# Mode 1: drive a and b, c at virtual ground -> current into each c line
Vn = np.concatenate([x, y, np.zeros(n)])
Ic_sim = -(L @ Vn)[2*n:]
print("Mode 1  I_c = Gac^T x + Gbc^T y :", np.allclose(Ic_sim, Gac.T @ x + Gbc.T @ y))

# Mode 2: drive a, c at virtual ground, b lines floating -> Schur complement
fixed = list(A) + list(C); free = list(B)
Vf = np.concatenate([x, np.zeros(n)])
Vb = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fixed)] @ Vf)
Vall = np.zeros(3*n); Vall[fixed] = Vf; Vall[free] = Vb
Ic_sim2 = -(L @ Vall)[2*n:]
D = Gab.sum(0) + Gbc.sum(1)
M_eff = Gac.T + Gbc.T @ np.diag(1/D) @ Gab.T
print("Mode 2  I_c = [Gac^T + Gbc^T D^-1 Gab^T] x :", np.allclose(Ic_sim2, M_eff @ x))
print("        L symmetric, rows sum to 0:", np.allclose(L, L.T), np.allclose(L.sum(1), 0))

# ---------- Case C: multiplicative three-terminal device at each triple point ----------
# a = gate, b->c channel, c at virtual ground:  I_v = w_v * x_i * y_j
w = np.ones(len(V))
Ic = np.zeros(n)
for (i, j, k), wv in zip(V, w):
    Ic[k] += wv * x[i] * y[j]
full = np.correlate(x, y, mode='full')       # lags -(n-1)..(n-1)
print("Case C (w=1) equals cross-correlation at lags -s..s:",
      np.allclose(Ic, full[n-1-s:n+s][::-1]) or np.allclose(Ic, full[n-1-s:n+s]))

# Rhombus layout (all n^2 a-b pairs, 2n-1 c lines along k = i + j) -> full linear convolution
Ir = np.zeros(2*n - 1)
for i in range(n):
    for j in range(n):
        Ir[i + j] += x[i] * y[j]
print("Rhombus layout = full convolution (polynomial product):", np.allclose(Ir, np.convolve(x, y)))

# Device-count bookkeeping: 3n lines total
for nn in (5, 33, 257):
    ss = (nn+1)//2
    tri = 3*(3*ss*(ss-1)+1)
    xbar = (3*nn//2)*(3*nn - 3*nn//2)
    print(f"n={nn}: tri-grid delta devices={tri}, crossbar w/ same {3*nn} lines={xbar}, ratio={tri/xbar:.3f}")
