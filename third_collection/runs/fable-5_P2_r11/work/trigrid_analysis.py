"""
Tri-grid (three-wire-family) resistive array analysis.

Three families of lines: a (N), b (M), c (P).
Devices may sit at a-b, a-c, b-c crossings (two-terminal case),
or at triple points i+j+k = const (three-terminal case).

Check 1: PASSIVE two-terminal network, b-lines floating, c-lines virtual ground.
         Claim: I_c = (Gbc^T D^{-1} Gab^T + Gac^T) V_a,  D = diag(deg of b lines)
         i.e. a one-step *normalized matrix-chain product* (Schur complement
         of the tripartite Laplacian onto the b block).

Check 2: Triangular-grid index bookkeeping with gated (3-terminal) devices at
         triple points: vertex (i,k) joins a_i, c_k and horizontal line b_{i+k}.
         Drive a_i = x_i, gate with c_k = w_k, read b at virtual ground.
         Claim: I_m = sum_{i+k=m} x_i w_k  ==  full linear convolution (x * w).
"""
import numpy as np

rng = np.random.default_rng(42)

# ---------- Check 1: floating middle family => Schur complement product ----
N, M, P = 5, 6, 4                       # distinct sizes to catch index errors
Gab = rng.uniform(0.1, 1.0, (N, M))     # conductances a_i -- b_j
Gbc = rng.uniform(0.1, 1.0, (M, P))     # conductances b_j -- c_k
Gac = rng.uniform(0.1, 1.0, (N, P))     # direct a_i -- c_k couplings
Va  = rng.normal(size=N)                # driven input voltages on a-lines
# c-lines held at virtual ground (0 V), b-lines floating (no external current)

# Ground-truth: build the full (N+M+P)-node graph Laplacian and solve KCL.
T = N + M + P
G = np.zeros((T, T))
ia, ib, ic = np.arange(N), N + np.arange(M), N + M + np.arange(P)
G[np.ix_(ia, ib)] = Gab;  G[np.ix_(ib, ia)] = Gab.T
G[np.ix_(ib, ic)] = Gbc;  G[np.ix_(ic, ib)] = Gbc.T
G[np.ix_(ia, ic)] = Gac;  G[np.ix_(ic, ia)] = Gac.T
L = np.diag(G.sum(1)) - G               # graph Laplacian

V = np.zeros(T)
V[ia] = Va                               # Vc = 0 fixed
# Floating b nodes: (L V)_b = 0  ->  solve for Vb
Lbb = L[np.ix_(ib, ib)]
rhs = -(L[np.ix_(ib, ia)] @ Va)          # Vc = 0 contributes nothing
Vb  = np.linalg.solve(Lbb, rhs)
V[ib] = Vb
I_into_c = -(L @ V)[ic]                  # current delivered INTO the c terminals

# Closed form claimed in the analysis:
D = np.diag(Gab.sum(0) + Gbc.sum(1))     # total conductance hanging on each b line
I_formula = (Gbc.T @ np.linalg.inv(D) @ Gab.T + Gac.T) @ Va

print("Check 1: floating-b tri-grid = normalized matrix-chain product")
print("  KCL solve  :", np.array2string(I_into_c, precision=5))
print("  Closed form:", np.array2string(I_formula, precision=5))
print("  max |diff| :", np.max(np.abs(I_into_c - I_formula)))
print()

# For contrast: same with Gac = 0 shows the pure two-layer 'product' term,
# i.e. the array applies  Gbc^T  D^{-1} Gab^T  -- a column-normalized product.
W_eff = Gbc.T @ np.linalg.inv(D) @ Gab.T
print("  Effective one-step operator (Gac=0 term), shape", W_eff.shape)
print("  rank:", np.linalg.matrix_rank(W_eff), " (min(N,M,P) =", min(N, M, P), ")")
print()

# ---------- Check 2: triple-point gated devices => native convolution -------
Nq = 5
x = rng.normal(size=Nq)                  # analog input voltages on a-lines
w = rng.uniform(0.1, 1.0, Nq)            # gate-controlled transconductances, c-lines
# Triangular-lattice geometry: vertex (i,k) lies on a_i, c_k and b_{i+k}.
# There are 2N-1 = 9 horizontal b-lines through a 5x5 rhombus of vertices.
I_b = np.zeros(2 * Nq - 1)
for i in range(Nq):
    for k in range(Nq):
        m = i + k                        # the b-line passing through vertex (i,k)
        I_b[m] += w[k] * x[i]            # channel current of gated device
print("Check 2: triple-point geometry => output lines collect anti-diagonals")
print("  I_b (circuit)  :", np.array2string(I_b, precision=5))
print("  np.convolve(x,w):", np.array2string(np.convolve(x, w), precision=5))
print("  max |diff|     :", np.max(np.abs(I_b - np.convolve(x, w))))
