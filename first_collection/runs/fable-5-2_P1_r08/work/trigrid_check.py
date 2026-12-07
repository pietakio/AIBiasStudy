"""Quick checks of the tri-grid memristor idea (N wires per family, hexagonal patch).
Labelling follows the sketch: node (i, j) = crossing of a_i and b_j; c_k passes through it iff k = i - j + (N-1)/2.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5; off = (N - 1) // 2

nodes = [(i, j, i - j + off) for i in range(N) for j in range(N)]
triple = [(i, j, k) for i, j, k in nodes if 0 <= k < N]
print("a-b crossings:", len(nodes), " triple points:", len(triple),
      " a-b-only corners:", [(i, j) for i, j, k in nodes if not 0 <= k < N])

# ---------- Case 1: linear two-terminal memristors on each pair at each triple point ----------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in nodes:
    Gab[i, j] = rng.uniform(0.1, 1)
for i, j, k in triple:
    Gbc[j, k] = rng.uniform(0.1, 1); Gac[i, k] = rng.uniform(0.1, 1)
# full 3N-terminal Laplacian, terminal order [a, b, c]
A = np.block([[np.zeros((N, N)), Gab, Gac], [Gab.T, np.zeros((N, N)), Gbc], [Gac.T, Gbc.T, np.zeros((N, N))]])
L = np.diag(A.sum(1)) - A
Va, Vb = rng.normal(size=N), rng.normal(size=N)

# mode A: c at virtual ground -> current INTO the c amplifiers is a sum of two MVMs
I = L @ np.concatenate([Va, Vb, np.zeros(N)])
print("c grounded: I_c == -(Gac^T Va + Gbc^T Vb):", np.allclose(I[2*N:], -(Gac.T @ Va + Gbc.T @ Vb)))

# mode B: c floating -> effective a-b coupling is a Schur complement (matrix product through hidden layer)
Dc = np.diag(Gac.sum(0) + Gbc.sum(0))
Vc = np.linalg.solve(Dc, Gac.T @ Va + Gbc.T @ Vb)
I = L @ np.concatenate([Va, Vb, Vc])
print("c floating: KCL on c satisfied:", np.allclose(I[2*N:], 0))
Geff = Gab + Gac @ np.linalg.inv(Dc) @ Gbc.T
Da_eff = np.diag(Gab.sum(1) + Gac.sum(1)) - Gac @ np.linalg.inv(Dc) @ Gac.T
print("c floating: I_a == Da_eff Va - (Gab + Gac Dc^-1 Gbc^T) Vb:", np.allclose(I[:N], Da_eff @ Va - Geff @ Vb))
# superposition = still linear
print("superposition holds (linear):", np.allclose(L @ np.r_[2*Va, 2*Vb, 2*Vc], 2 * I))

# ---------- Case 2: three-terminal (gated) device at each triple point ----------
# a = gate, b = drain, c = source at virtual ground;  channel conductance g = w_ij * Va_i  (ideal linear gating)
def trigrid_bilinear(Va, Vb, W):
    Ic = np.zeros(N)
    for i, j, k in triple:
        Ic[k] += W[i, j] * Va[i] * Vb[j]
    return Ic
Ic = trigrid_bilinear(Va, Vb, np.ones((N, N)))
xc = np.correlate(Va, Vb, mode="full")          # lags -(N-1)..(N-1)
print("uniform weights: I_c == cross-correlation(a,b) at lags -2..2:", np.allclose(Ic, xc[N-1-off:N-1+off+1]))
print("bilinear, not linear: f(2a,2b) = 4 f(a,b):", np.allclose(trigrid_bilinear(2*Va, 2*Vb, np.ones((N, N))), 4 * Ic))
# reverse the b ordering -> convolution / polynomial product coefficients
conv = np.convolve(Va, Vb)
print("b reversed: I_c == middle coeffs of polynomial product:", np.allclose(trigrid_bilinear(Va, Vb[::-1], np.ones((N, N))), conv[N-1-off:N-1+off+1]))
# with 2N-1 c-lines every a-b crossing becomes a triple point -> full correlation
full = np.zeros(2*N-1)
for i in range(N):
    for j in range(N):
        full[i - j + N - 1] += Va[i] * Vb[j]
print("2N-1 c-lines: full correlation:", np.allclose(full, xc))
