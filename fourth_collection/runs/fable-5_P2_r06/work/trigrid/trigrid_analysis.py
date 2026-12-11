"""
Analysis of a planar three-family ("tri-grid") resistive crossbar.

Line families:  a_i (i=0..Na-1), b_j (j=0..Nb-1), c_k (k=0..Nc-1).
Planar triangular geometry forces each a_i x b_j junction to lie on a unique
c-line, k = k(i,j) (for a regular lattice, k = i + j).

Regime 1: passive linear junction devices, ALL lines driven / virtual ground
          -> superposition: output is a sum of two ordinary MVMs. Nothing new.
Regime 2: passive linear devices, c-lines left FLOATING
          -> Kirchhoff solves an implicit system: one-shot Schur complement,
             i.e. a product of two programmable matrices with a diagonal
             (degree) normalization. Verified against brute-force nodal analysis.
Regime 3: multiplicative (gated) junctions, read on c-lines
          -> the geometric constraint k = i + j hardwires delta(i+j-k):
             the array computes the CONVOLUTION of two live input vectors.
"""
import numpy as np

rng = np.random.default_rng(7)

# ---------------------------------------------------------------- Regime 1+2
Na, Nb, Nc = 5, 5, 6
A = rng.uniform(0.1, 1.0, (Na, Nb))   # a-b junction conductances (mS)
B = rng.uniform(0.1, 1.0, (Na, Nc))   # a-c junction conductances
C = rng.uniform(0.1, 1.0, (Nc, Nb))   # c-b junction conductances
x = rng.uniform(-1, 1, Na)            # voltages applied to a-lines

# --- Brute-force modified nodal analysis (independent ground truth) ---------
# Node ordering: [a (0..Na-1), b (..), c (..)].  a-lines: stiff voltage
# sources (Norton, Gs=1e7 mS). b-lines: ammeters to ground (Gm=1e7 mS).
# c-lines: floating (KCL only).
def brute_force(A, B, C, x, c_floating=True, y=None):
    N = Na + Nb + Nc
    G = np.zeros((N, N)); I = np.zeros(N)
    def stamp(p, q, g):
        G[p, p] += g; G[q, q] += g; G[p, q] -= g; G[q, p] -= g
    for i in range(Na):
        for j in range(Nb): stamp(i, Na + j, A[i, j])
        for k in range(Nc): stamp(i, Na + Nb + k, B[i, k])
    for k in range(Nc):
        for j in range(Nb): stamp(Na + Nb + k, Na + j, C[k, j])
    Gs = 1e7
    for i in range(Na):                      # drive a-lines at x_i
        G[i, i] += Gs; I[i] += Gs * x[i]
    for j in range(Nb):                      # b-lines: virtual ground
        G[Na + j, Na + j] += Gs
    if not c_floating:                       # optionally drive c-lines at y_k
        for k in range(Nc):
            G[Na+Nb+k, Na+Nb+k] += Gs; I[Na+Nb+k] += Gs * y[k]
    v = np.linalg.solve(G, I)
    I_b = Gs * v[Na:Na+Nb]                   # current into each b ammeter
    return I_b, v

# Regime 1: c driven at y  ->  expect  I_b = A^T x + C^T y  (pure superposition)
y = rng.uniform(-1, 1, Nc)
I_b1, _ = brute_force(A, B, C, x, c_floating=False, y=y)
pred1 = A.T @ x + C.T @ y
print("Regime 1 (all lines driven): max |I_b - (A^T x + C^T y)| =",
      f"{np.abs(I_b1 - pred1).max():.3e}")

# Regime 2: c floating -> closed form  I_b = (A^T + C^T D^-1 B^T) x,
#           D = diag(B^T 1 + C 1)   (Schur complement of the c-block)
I_b2, v = brute_force(A, B, C, x, c_floating=True)
D = np.diag(B.T @ np.ones(Na) + C @ np.ones(Nb))
M_eff = A.T + C.T @ np.linalg.inv(D) @ B.T
pred2 = M_eff @ x
print("Regime 2 (c floating):       max |I_b - M_eff x|          =",
      f"{np.abs(I_b2 - pred2).max():.3e}")
print("  -> effective matrix is A^T + C^T D^-1 B^T : a one-shot PRODUCT of two")
print("     programmable matrices (deg-normalized), computed by Kirchhoff alone.")
# sanity: the product term is NOT representable by any single-crossbar sum here
print("  rank of coupling term C^T D^-1 B^T:",
      np.linalg.matrix_rank(C.T @ np.linalg.inv(D) @ B.T))

# ---------------------------------------------------------------- Regime 3
# Multiplicative junctions (e.g. c-line gates a transconductance between a and
# b, or a and b gate injection into c). Geometry: junction (i,j) feeds c_{i+j}.
# Drive a with x, b with y, read currents on c (virtual ground):
#   I_c[k] = sum_{i+j=k} g_ij * x_i * y_j
N = 6
xa = rng.uniform(-1, 1, N)
yb = rng.uniform(-1, 1, N)
g  = np.ones((N, N))                         # uniform weights -> plain convolution
I_c = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        I_c[i + j] += g[i, j] * xa[i] * yb[j]
print("\nRegime 3 (multiplicative junctions, read on c):")
print("  max |I_c - conv(x, y)| =",
      f"{np.abs(I_c - np.convolve(xa, yb)).max():.3e}")
print("  -> geometric constraint k=i+j realizes delta(i+j-k): the tri-grid")
print("     convolves two LIVE analog vectors in a single parallel step;")
print("     nonuniform g_ij gives a programmable 'weighted convolution'")
print("     I_k = sum_i g_i,k-i x_i y_{k-i}  (position-dependent kernels).")
