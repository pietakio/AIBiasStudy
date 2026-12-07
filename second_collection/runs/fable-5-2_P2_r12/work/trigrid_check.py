"""Numerical checks for the tri-grid (three wire families A, B, C) analysis.

Check 1: floating middle layer -> Kron-reduced transfer conductance
         G_eff = G_AC + G_AB D_B^{-1} G_BC   (skip term + normalized product)
Check 2: two floating layers -> passive solve of a Laplacian (SDD) system
Check 3: triple-point geometry (k = i + j) with a multiplicative three-terminal
         element -> polynomial multiplication / cross-correlation
Check 4: all wires driven -> reduces to an ordinary N x 2N crossbar
"""
import numpy as np

rng = np.random.default_rng(0)
N = 6

# ---------- pairwise ("kagome") variant: complete tripartite graph K_{N,N,N}
G_AB = rng.uniform(1e-6, 1e-4, (N, N))   # siemens
G_BC = rng.uniform(1e-6, 1e-4, (N, N))
G_AC = rng.uniform(1e-6, 1e-4, (N, N))

Z = np.zeros((N, N))
W = np.block([[Z, G_AB, G_AC], [G_AB.T, Z, G_BC], [G_AC.T, G_BC.T, Z]])
L = np.diag(W.sum(1)) - W                 # weighted graph Laplacian, I = L V
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)

# Check 1: A driven, B floating, C at virtual ground
V_A = rng.uniform(-0.2, 0.2, N)
V_B = np.linalg.solve(L[B, B], -L[B, A] @ V_A)          # KCL on floating B, V_C = 0
I_C = -(L[C, A] @ V_A + L[C, B] @ V_B)                   # current collected by C TIAs
D_B = np.diag(G_AB.sum(0) + G_BC.sum(1))
G_eff = G_AC + G_AB @ np.linalg.inv(D_B) @ G_BC          # N x N, A -> C
print("Check 1  max |I_C - G_eff^T V_A| / |I_C| :",
      np.abs(I_C - G_eff.T @ V_A).max() / np.abs(I_C).max())
P = np.linalg.inv(D_B) @ G_AB.T
print("         V_B = P V_A with P >= 0, row sums of P <= 1:",
      bool((P >= 0).all()), float(P.sum(1).max()))

# Check 2: A driven, B and C both floating -> solves L_ff V_f = -L_fA V_A
F = slice(N, 3 * N)
V_f = np.linalg.solve(L[F, F], -L[F, A] @ V_A)
Vfull = np.concatenate([V_A, V_f])
print("Check 2  KCL residual on floating nodes:", np.abs((L @ Vfull)[F]).max())
print("         floating voltages inside [min V_A, max V_A] (maximum principle):",
      bool(V_f.min() >= V_A.min() and V_f.max() <= V_A.max()))
ev = np.linalg.eigvalsh(L[F, F])
print("         L_ff symmetric positive definite, cond =", ev.max() / ev.min())

# Check 4: everything driven, A at virtual ground -> plain N x 2N MVM
V_Bd, V_Cd = rng.uniform(-0.2, 0.2, N), rng.uniform(-0.2, 0.2, N)
I_A = -(L @ np.concatenate([np.zeros(N), V_Bd, V_Cd]))[A]
print("Check 4  all driven == [G_AB G_AC] @ [V_B; V_C]:",
      np.allclose(I_A, np.hstack([G_AB, G_AC]) @ np.concatenate([V_Bd, V_Cd])))

# ---------- triple-point variant: A_i, B_j, C_k coincide iff k = i + j
# lattice point p = i*e1 + j*e2 ; A: i = const, B: j = const, C: i + j = const
a, b = rng.normal(size=N), rng.normal(size=N)
y = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        y[i + j] += a[i] * b[j]          # ideal multiplier at site (i,j) feeding C_{i+j}
print("Check 3a C-wire currents == polynomial product a*b:", np.allclose(y, np.convolve(a, b)))

c = rng.normal(size=2 * N - 1)           # signals on C used as gates, sense on B
z = np.array([sum(a[i] * c[i + j] for i in range(N)) for j in range(N)])
print("Check 3b B-wire currents == cross-correlation of c with a:",
      np.allclose(z, np.correlate(c, a, mode="valid")))

T = rng.uniform(0, 1, (N, N))            # programmable weight per site
yk = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        yk[i + j] += T[i, j] * a[i] * b[j]
print("Check 3c sum_k y_k == a^T T b (bilinear form resolved by antidiagonal):",
      np.isclose(yk.sum(), a @ T @ b))
