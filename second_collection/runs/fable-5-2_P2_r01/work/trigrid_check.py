"""
Numerical checks for the tri-grid (three wire families A, B, C) memristive network.

Check 1: linear two-terminal devices, A driven, B floating, C at virtual ground.
         Claim: I_C = (G_AC^T + G_BC^T D_B^{-1} G_AB^T) V_A   (Kron reduction / Schur complement)
Check 2: index geometry. Lines x=i, y=j, x+y=k meet in triple points only when k=i+j.
         With a multiplicative (gated) node, C-line gating gives a Hankel operator
         => cross-correlation; A,B drive with C readout gives convolution.
Check 3: sneak-path comparison, bipartite vs tripartite (uniform conductance g).
"""
import numpy as np
rng = np.random.default_rng(0)

# ---------- Check 1 ----------
NA, NB, NC = 6, 4, 5
G_AB = rng.uniform(0.1, 1.0, (NA, NB))
G_BC = rng.uniform(0.1, 1.0, (NB, NC))
G_AC = rng.uniform(0.1, 1.0, (NA, NC))
n = NA + NB + NC
W = np.zeros((n, n))
a = slice(0, NA); b = slice(NA, NA + NB); c = slice(NA + NB, n)
W[a, b] = G_AB; W[b, a] = G_AB.T
W[b, c] = G_BC; W[c, b] = G_BC.T
W[a, c] = G_AC; W[c, a] = G_AC.T
L = np.diag(W.sum(1)) - W                 # graph Laplacian: I = L V
VA = rng.normal(size=NA)
# unknown: V_B (floating, zero net current). V_C = 0.
VB = np.linalg.solve(L[b, b], -L[b, a] @ VA)
V = np.concatenate([VA, VB, np.zeros(NC)])
I = L @ V
I_C_brute = -I[c]                          # current flowing INTO the C virtual grounds
D_B = np.diag(G_AB.sum(0) + G_BC.sum(1))
I_C_formula = (G_AC.T + G_BC.T @ np.linalg.inv(D_B) @ G_AB.T) @ VA
print("Check 1  max|brute - formula| =", np.abs(I_C_brute - I_C_formula).max())
print("         net current at floating B nodes =", np.abs(I[b]).max())

# ---------- Check 2 ----------
N = 8
x = rng.normal(size=N)          # on A lines (index i)
y = rng.normal(size=N)          # on B lines (index j)
cc = rng.normal(size=2 * N - 1) # on C lines (index k = i + j)
# (a) bilinear node, read on C: I_k = sum_{i+j=k} x_i y_j
I_k = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        I_k[i + j] += x[i] * y[j]
print("Check 2a max|I_k - conv(x,y)| =", np.abs(I_k - np.convolve(x, y)).max())
# (b) C lines gate the A-B devices: G_ij = g0 * c_{i+j}; read on B: I_j = sum_i c_{i+j} x_i
H = np.array([[cc[i + j] for j in range(N)] for i in range(N)])   # Hankel matrix
I_j = H.T @ x
ref = np.correlate(cc, x, mode="valid")    # sum_i c[j+i] x[i], j = 0..N-1
print("Check 2b max|Hankel MVM - xcorr(c,x)| =", np.abs(I_j - ref).max())
print("         devices: Hankel/Toeplitz in plain crossbar stores N^2 =", N * N,
      "conductances for", 2 * N - 1, "free parameters")

# ---------- Check 3 ----------
def r_eff(Wm, s, t):
    Lm = np.diag(Wm.sum(1)) - Wm
    Lp = np.linalg.pinv(Lm)
    return Lp[s, s] + Lp[t, t] - 2 * Lp[s, t]
print("Check 3  floating-line read of one cell, all devices g=1 (ideal value R=1):")
for N in (4, 16, 64):
    bip = np.zeros((2 * N, 2 * N)); bip[:N, N:] = 1; bip[N:, :N] = 1
    tri = np.ones((3 * N, 3 * N))
    for k in range(3):
        tri[k * N:(k + 1) * N, k * N:(k + 1) * N] = 0
    print(f"   N={N:3d}  bipartite R_eff={r_eff(bip, 0, N):.4f}   tripartite R_eff={r_eff(tri, 0, N):.4f}")
