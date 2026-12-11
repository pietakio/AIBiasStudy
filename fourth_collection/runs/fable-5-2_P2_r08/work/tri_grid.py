"""
Tri-grid (three wire families at 60 degrees) -- numerical checks.

Labelling follows the sketch: a_i, b_j, c_k with i, j, k in 0..N-1.
A triple point exists where all three wires meet.  From the sketch
(c0 passes through R02, R13, R24; c4 through R20, R31, R42):
        k = i - j + (N-1)/2,   valid when 0 <= k <= N-1.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
h = (N - 1) // 2

# ---------------------------------------------------------------- geometry
sites = [(i, j, i - j + h) for i in range(N) for j in range(N)
         if 0 <= i - j + h < N]
print(f"N = {N}: a-b crossings = {N*N}, triple points = {len(sites)}, "
      f"formula (3N^2+1)/4 = {(3*N*N+1)//4}")

# ------------------------------------------------- model 1: passive 'delta'
# three independent two-terminal conductances at each triple point
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gca = np.zeros((N, N))
for i, j, k in sites:
    Gab[i, j] = rng.uniform(0.1, 1.0)
    Gbc[j, k] = rng.uniform(0.1, 1.0)
    Gca[k, i] = rng.uniform(0.1, 1.0)

# full nodal admittance matrix, node order [a | b | c]
W = np.block([[np.zeros((N, N)), Gab,              Gca.T],
              [Gab.T,            np.zeros((N, N)), Gbc],
              [Gca,              Gbc.T,            np.zeros((N, N))]])
Y = np.diag(W.sum(1)) - W          # I_injected = Y @ V
A, B, C = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)

Va = rng.uniform(-1, 1, N)

# (i) a driven, b and c at virtual ground: two independent MVMs
V = np.zeros(3*N); V[A] = Va
I = Y @ V
print("\n[passive] b, c grounded:")
print("  I_b == -Gab^T Va :", np.allclose(I[B], -Gab.T @ Va))
print("  I_c == -Gca   Va :", np.allclose(I[C], -Gca @ Va))

# (ii) a driven, b grounded, c floating: Kron reduction / Schur complement
Dc = np.diag(Gca.sum(1) + Gbc.sum(0))
Vc = np.linalg.solve(Y[C, C], -Y[C, A] @ Va)          # KCL on floating c
V = np.zeros(3*N); V[A] = Va; V[C] = Vc
I = Y @ V
Geff = Gab + Gca.T @ np.linalg.inv(Dc) @ Gbc.T
print("[passive] c floating:")
print("  net current into c wires ~ 0 :", np.allclose(I[C], 0))
print("  I_b == -Geff^T Va, Geff = Gab + Gac Dc^-1 Gcb :",
      np.allclose(I[B], -Geff.T @ Va))
print("  V_c == weighted mean of neighbours :",
      np.allclose(Vc, (Gca @ Va) / np.diag(Dc)))
print("  rank(Gab) =", np.linalg.matrix_rank(Gab),
      " rank(Geff) =", np.linalg.matrix_rank(Geff),
      " nonzeros Gab/Geff =", np.count_nonzero(Gab), "/",
      np.count_nonzero(np.abs(Geff) > 1e-12))

# (iii) a driven, b and c floating: the grid settles to a linear solve
F = np.r_[B, C]
F = np.arange(N, 3*N)
M = Y[np.ix_(F, F)]
rhs = -Y[np.ix_(F, np.arange(N))] @ Va
Vf = np.linalg.solve(M, rhs)
print("[passive] b and c floating:")
print("  system matrix is 2N x 2N, symmetric:", np.allclose(M, M.T),
      " min eig = %.3f" % np.linalg.eigvalsh(M).min(),
      " cond = %.1f" % np.linalg.cond(M))

# linearity check: whatever the termination, the map V -> I is linear
print("  (all passive modes are linear in the applied voltages)")

# ------------------------------- model 2: multiplicative three-terminal site
# site current between a_i and b_j is  w_ij * Va_i * g(Vc_k),  g linear here
a = rng.uniform(-1, 1, N); b = rng.uniform(-1, 1, N); c = rng.uniform(-1, 1, N)

out_b = np.zeros(N); out_a = np.zeros(N)
for i, j, k in sites:                 # uniform weights w = 1
    out_b[j] += a[i] * c[k]           # drive a (signal), c (gate); read b
    out_a[i] += b[j] * c[k]           # drive b (signal), c (gate); read a
print("\n[three-terminal, uniform weights]")
print("  read on b == cross-correlation(a, c), 'same' :",
      np.allclose(out_b, np.correlate(a, c, mode="same")))
print("  read on a == convolution(b, c), 'same'       :",
      np.allclose(out_a, np.convolve(b, c, mode="same")))

# degrees of freedom of the programmable bilinear map
print(f"  programmable weights: {len(sites)} of the {N**3} entries of a "
      f"general N x N x N tensor (support on the plane k = i - j + {h})")
