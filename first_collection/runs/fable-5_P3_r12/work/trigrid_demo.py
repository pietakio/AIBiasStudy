"""Tri-grid (3-layer) memristor array: Kirchhoff-level verification of its computing modes."""
import numpy as np

rng = np.random.default_rng(7)
N = 4

# Random positive conductances for the three pairwise crossbars
Gab = rng.uniform(0.1, 1.0, (N, N))   # a_i -- b_j
Gbc = rng.uniform(0.1, 1.0, (N, N))   # b_j -- c_k  (indexed [j,k])
Gac = rng.uniform(0.1, 1.0, (N, N))   # a_i -- c_k

def laplacian(Gab, Gbc, Gac):
    """Full 3N-node conductance Laplacian. Node order: a(0..N-1), b(N..2N-1), c(2N..3N-1)."""
    L = np.zeros((3*N, 3*N))
    for i in range(N):
        for j in range(N):
            for p, q, g in [(i, N+j, Gab[i, j]),
                            (N+i, 2*N+j, Gbc[i, j]),
                            (i, 2*N+j, Gac[i, j])]:
                L[p, p] += g; L[q, q] += g
                L[p, q] -= g; L[q, p] -= g
    return L

def solve(L, clamped, Vclamp):
    """Clamp some nodes to voltages, let the rest float. Return node voltages and injected currents."""
    n = L.shape[0]
    free = np.setdiff1d(np.arange(n), clamped)
    V = np.zeros(n); V[clamped] = Vclamp
    if len(free):
        V[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, clamped)] @ Vclamp)
    return V, L @ V   # L@V = external current injected at each node

L = laplacian(Gab, Gbc, Gac)
a_idx = np.arange(N); b_idx = np.arange(N, 2*N); c_idx = np.arange(2*N, 3*N)
Va = rng.normal(size=N); Vb = rng.normal(size=N)

# ---- Demo 1: fused dual MVM --------------------------------------------------
# Drive layers a AND b, read layer c at virtual ground (TIAs).
V, I = solve(L, np.concatenate([a_idx, b_idx, c_idx]), np.concatenate([Va, Vb, np.zeros(N)]))
I_c_meas = -I[c_idx]                      # current absorbed by the TIAs on c
I_c_pred = Gac.T @ Va + Gbc.T @ Vb        # sum of two MVMs in one shot
print("Demo 1  (drive a & b, read c @ virtual gnd):  I_c = Gac^T Va + Gbc^T Vb")
print("   max |measured - predicted| =", np.max(np.abs(I_c_meas - I_c_pred)))

# ---- Demo 2: one-shot two-hop composition ------------------------------------
# Drive a, read b at virtual ground, let layer c FLOAT.
V, I = solve(L, np.concatenate([a_idx, b_idx]), np.concatenate([Va, np.zeros(N)]))
I_b_meas = -I[b_idx]
D = Gac.sum(axis=0) + Gbc.sum(axis=0)     # total conductance hanging on each floating c node
I_b_pred = Gab.T @ Va + Gbc @ ((Gac.T @ Va) / D)   # direct hop + normalized two-hop a->c->b
print("\nDemo 2  (drive a, read b, c floating):  I_b = Gab^T Va + Gbc D^{-1} Gac^T Va")
print("   max |measured - predicted| =", np.max(np.abs(I_b_meas - I_b_pred)))
print("   note: D^{-1}Gac^T has columns summing to <=1 -> c computes weighted AVERAGES of a")

# ---- Demo 3: native complex arithmetic via Z3 (three-phase) symmetry ---------
# Block-circulant tri-grid  M = circ(A,B,C)  acting on 3 'phase rails' == complex MVM
w = np.exp(2j*np.pi/3)
A, B, C = (rng.uniform(0, 1, (N, N)) for _ in range(3))   # all NONNEGATIVE (physical!)
M = np.block([[A, B, C], [C, A, B], [B, C, A]])
W_hat = A + w*B + w**2*C                                   # the equivalent complex matrix
x = rng.normal(size=N) + 1j*rng.normal(size=N)
rails_in  = np.concatenate([np.real(w**p * x) for p in range(3)])   # balanced 3-phase encoding
rails_out = M @ rails_in
y_dec = (2/3) * sum(w**(-p) * rails_out[p*N:(p+1)*N] for p in range(3))
print("\nDemo 3  (Z3-symmetric tri-grid = complex MVM with nonneg conductances):")
print("   max |decoded - W_hat @ x| =", np.max(np.abs(y_dec - W_hat @ x)))
