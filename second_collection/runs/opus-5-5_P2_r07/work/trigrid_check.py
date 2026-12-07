import numpy as np
rng = np.random.default_rng(0)
N = 6

def solve(G, fixed):
    """Nodal analysis of a resistive network. G: symmetric conductance matrix
    between nodes. fixed: dict node->voltage. Returns node voltages and the
    current injected at each fixed node."""
    n = G.shape[0]
    L = np.diag(G.sum(1)) - G                     # Kirchhoff/Laplacian matrix
    f = np.array(sorted(fixed)); u = np.setdiff1d(np.arange(n), f)
    V = np.zeros(n); V[f] = [fixed[k] for k in f]
    if len(u):
        V[u] = np.linalg.solve(L[np.ix_(u, u)], -L[np.ix_(u, f)] @ V[f])
    return V, L @ V

# Three line families A, B, C (N lines each), two-terminal devices on every pair
A, B, C = np.arange(N), np.arange(N, 2*N), np.arange(2*N, 3*N)
Gab, Gac, Gbc = (rng.uniform(0.1, 1, (N, N)) for _ in range(3))
G = np.zeros((3*N, 3*N))
for X, Y, M in [(A, B, Gab), (A, C, Gac), (B, C, Gbc)]:
    G[np.ix_(X, Y)] = M; G[np.ix_(Y, X)] = M.T

# Case 1: drive A, hold B and C at virtual ground
va = rng.uniform(-1, 1, N)
fixed = {**{a: va[i] for i, a in enumerate(A)}, **{k: 0 for k in np.r_[B, C]}}
_, I = solve(G, fixed)
print("1) Drive A, B and C at virtual ground: two ordinary MVMs")
print("   I_B == -Gab^T va:", np.allclose(I[B], -Gab.T @ va),
      "| I_C == -Gac^T va:", np.allclose(I[C], -Gac.T @ va))

# Case 2: drive A, sense B at virtual ground, leave C floating
fixed = {**{a: va[i] for i, a in enumerate(A)}, **{b: 0 for b in B}}
_, I = solve(G, fixed)
Dc = np.diag(Gac.sum(0) + Gbc.sum(0))             # total conductance at each C node
Geff = Gab + Gac @ np.linalg.solve(Dc, Gbc.T)     # Kron reduction (Schur complement)
print("2) Float C: effective A->B matrix is Gab + Gac Dc^-1 Gbc^T (still linear in V)")
print("   matches:", np.allclose(I[B], -Geff.T @ va))

# Case 3: three-terminal (gated) device at triple points of a triangular lattice.
# Device at (i,j) connects A_i to B_j; its gate is C line k = i - j + (N-1).
# Linearized device: g = g0 + kappa * V_gate.
g0, kappa = 0.5, 0.2
vc = rng.uniform(-1, 1, 2*N - 1)
Iout = np.array([sum((g0 + kappa*vc[i-j+N-1]) * va[i] for i in range(N)) for j in range(N)])
xcorr = np.array([sum(va[i]*vc[i-j+N-1] for i in range(N)) for j in range(N)])
print("3) Gated devices on the triangular lattice: I_B[j] = g0*sum(va) + kappa*(va correlated with vc)")
print("   matches:", np.allclose(Iout, g0*va.sum() + kappa*xcorr))
