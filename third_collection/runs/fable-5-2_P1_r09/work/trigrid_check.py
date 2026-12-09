"""Checks for the tri-grid (3 wire families a, b, c on a triangular lattice).
Labelling follows the sketch: a_i runs down-right, b_j horizontal, c_k up-right."""
import numpy as np
rng = np.random.default_rng(0)
N = 5
s3 = np.sqrt(3)

# --- 1. Geometry: which c wire passes through the a_i / b_j crossing? ---
# b_j: y = j*s3/2 ; a_i: slope -s3 through (i, 0) ; c_k: slope +s3
# anchors chosen so c0 passes through (a0,b2) and c4 through (a2,b0), as drawn
def ab_point(i, j):
    y = j * s3 / 2
    return np.array([i - y / s3, y])
def c_index(p):                      # c_k: y = s3*(x - (k-2))
    return p[1] and (p[0] - p[1] / s3) + 2 or p[0] + 2
K = np.array([[round(ab_point(i, j)[0] - ab_point(i, j)[1] / s3 + 2) for j in range(N)] for i in range(N)])
print("c-index at crossing (a_i, b_j)  [rows i, cols j]; valid if 0..4:\n", K)
assert all(K[i, j] == i - j + 2 for i in range(N) for j in range(N))
triple = (K >= 0) & (K < N)
print("triple points:", triple.sum(), "| a-b-only crossings:", (~triple).sum(),
      "| c wires needed to cover all 25:", len(np.unique(K)))

# --- 2. Passive 2-terminal devices: complete tripartite resistive network ---
Gab, Gbc, Gca = (rng.uniform(0.1, 1, (N, N)) for _ in range(3))   # Gab[i,j], Gbc[j,k], Gca[k,i]
n = 3 * N
A = np.zeros((n, n))
A[:N, N:2*N] = Gab; A[N:2*N, 2*N:] = Gbc; A[2*N:, :N] = Gca
A = A + A.T
L = np.diag(A.sum(1)) - A                                        # I = L V
Va = rng.normal(size=N)
# (i) drive a and b, c at virtual ground
Vb = rng.normal(size=N)
I = L @ np.concatenate([Va, Vb, np.zeros(N)])
print("drive a,b / sense c:  I_c == -(Gca Va + Gbc^T Vb):",
      np.allclose(I[2*N:], -(Gca @ Va + Gbc.T @ Vb)))
# (ii) drive a, float b, c at virtual ground
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Vb_float = np.linalg.solve(Db, Gab.T @ Va)
I = L @ np.concatenate([Va, Vb_float, np.zeros(N)])
print("float b: net current into b wires ~ 0:", np.allclose(I[N:2*N], 0))
print("float b: I_c == -(Gca + Gbc^T Db^-1 Gab^T) Va:",
      np.allclose(I[2*N:], -(Gca + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va))
P = np.linalg.inv(Db) @ Gab.T
print("float b: V_b = P Va, row sums of P (<1, sub-stochastic):", np.round(P.sum(1), 3))
print("shortest loop in graph: triangles present ->", np.trace(np.linalg.matrix_power((A > 0) * 1., 3)) > 0)

# --- 3. Three-terminal device at each triple point: a=drain, b=source(virtual gnd), c=gate ---
# I_b[j] = sum_i w[i,j] * Vc[i-j+2] * Va[i]   (triode-like: conductance proportional to gate drive)
w = np.ones((N, N))
Vc = rng.normal(size=N)
Ib = np.array([sum(w[i, j] * Vc[K[i, j]] * Va[i] for i in range(N) if triple[i, j]) for j in range(N)])
print("hexagon, unit weights: I_b == 5-tap 'same' cross-correlation of Va with kernel Vc:",
      np.allclose(Ib, np.correlate(Va, Vc, mode="same")))
print("   (= 'same' convolution with the c wires read in reverse order):",
      np.allclose(Ib, np.convolve(Va, Vc[::-1], mode="same")))
Geff = np.array([[Vc[K[i, j]] if triple[i, j] else 0 for j in range(N)] for i in range(N)])
print("effective a->b matrix is banded Toeplitz (constant along diagonals):\n", np.round(Geff, 2))

# full parallelogram with 2N-1 collecting wires: a=drain, b=gate, c=source
# reverse b labelling (j' = N-1-j) so the collecting index is i + j'
Vg = rng.normal(size=N)
Ic = np.zeros(2 * N - 1)
for i in range(N):
    for jp in range(N):
        Ic[i + jp] += Va[i] * Vg[jp]
print("parallelogram + 9 c wires: I_c == full convolution (polynomial product):",
      np.allclose(Ic, np.convolve(Va, Vg)))
Icyc = Ic[:N].copy(); Icyc[:N-1] += Ic[N:]                         # tie c_k to c_{k+N}
print("tie c_k to c_(k+N): cyclic convolution (diagonal in Fourier basis):",
      np.allclose(Icyc, np.fft.ifft(np.fft.fft(Va) * np.fft.fft(Vg)).real))
