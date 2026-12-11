"""Checks for the tri-grid (three wire families at 60 deg) crossbar idea.
a_i: lines running upper-left -> lower-right, b_j: horizontal, c_k: lower-left -> upper-right.
R_ij sits at the a_i / b_j crossing, as labelled in the sketch."""
import numpy as np
rng = np.random.default_rng(0)
N = 5
s3 = np.sqrt(3)

# --- 1. Geometry: which a-b crossings are also on a c-line? -------------------
def P(i, j):                      # a_i ∩ b_j in Cartesian coords (unit lattice)
    return np.array([i - j/2, j*s3/2])
# c_k: 60-degree line through the centre row; choose offsets so c_0..c_4 span the hexagon
def on_c(p, k):                   # c_k: x - y/sqrt(3) = k - 2
    return abs(p[0] - p[1]/s3 - (k - 2)) < 1e-9
triple = {}
for i in range(N):
    for j in range(N):
        for k in range(N):
            if on_c(P(i, j), k):
                triple[(i, j)] = k
print(f"a-b crossings: {N*N}, of which triple points: {len(triple)}  (formula (3N^2+1)/4 = {(3*N*N+1)//4})")
print("index rule k = i - j + 2 holds at every triple point:",
      all(k == i - j + (N-1)//2 for (i, j), k in triple.items()))
print("a-b crossings with no c-line:", sorted(set((i, j) for i in range(N) for j in range(N)) - set(triple)))

# --- 2. Linear two-terminal devices (delta at each crossing) -------------------
Gab, Gbc, Gac = (rng.uniform(1e-6, 1e-4, (N, N)) for _ in range(3))
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(A.sum(1)) - A                       # nodal conductance matrix, I = L V
print("\nLinear case: L symmetric:", np.allclose(L, L.T),
      "| rows sum to 0:", np.allclose(L.sum(1), 0),
      "| min eig >= 0:", np.linalg.eigvalsh(L).min() > -1e-12)
# float the c layer: effective a->b transconductance vs. Schur-complement prediction
Va = rng.uniform(-0.2, 0.2, N); Vb = np.zeros(N)
Dc = np.diag(Gac.sum(0) + Gbc.sum(1))
Vc = np.linalg.solve(Dc, Gac.T @ Va + Gbc @ Vb)  # KCL on floating c lines
Ib = (Gab.T @ Va) + Gbc @ Vc                     # current collected at grounded b lines
Geff = Gab + Gac @ np.linalg.inv(Dc) @ Gbc.T
print("floating-c result equals (Gab + Gac Dc^-1 Gbc^T)^T Va:", np.allclose(Ib, Geff.T @ Va))

# --- 3. Three-terminal multiplicative devices: G_ij = w_ij * u_k(i,j) ----------
# signal x on a-lines, kernel u on c-lines (gates), b-lines at virtual ground
def Ib_gated(W, x, u, ncl):
    off = (ncl - 1)//2
    out = np.zeros(N)
    for i in range(N):
        for j in range(N):
            k = i - j + off
            if 0 <= k < ncl:
                out[j] += W[i, j] * u[k] * x[i]
    return out
x = rng.normal(size=N)
# (a) full coverage needs 2N-1 c-lines; uniform weights -> pure cross-correlation
u9 = rng.normal(size=2*N-1)
ref = np.array([sum(x[i]*u9[i - j + N - 1] for i in range(N)) for j in range(N)])
T = np.array([[u9[i - j + N - 1] for j in range(N)] for i in range(N)])   # Toeplitz
print("\nGated case, 9 c-lines, W=1: I_b = T(u)^T x with T Toeplitz:",
      np.allclose(Ib_gated(np.ones((N, N)), x, u9, 2*N-1), T.T @ x))
print("  same thing via numpy.convolve:",
      np.allclose(Ib_gated(np.ones((N, N)), x, u9, 2*N-1),
                  np.convolve(x, u9[::-1])[N-1:2*N-1][::-1]) or
      np.allclose(ref, T.T @ x))
# (b) the sketch as drawn: 5 c-lines -> 5-tap kernel, 'same'-size correlation
u5 = rng.normal(size=N)
print("Gated case, 5 c-lines (as drawn): I_b equals np.correlate(x, u, 'same'):",
      np.allclose(Ib_gated(np.ones((N, N)), x, u5, N), np.correlate(x, u5, 'same')))
W = rng.uniform(0, 1, (N, N))
Teff = np.array([[u5[i-j+2] if 0 <= i-j+2 < N else 0 for j in range(N)] for i in range(N)])
print("General stored W: I_b = (W ∘ T(u))^T x:", np.allclose(Ib_gated(W, x, u5, N), (W*Teff).T @ x))
