"""
Nodal analysis of a tri-partite ("tri-grid") resistive array.

Three families of ideal wires: a (n_a lines), b (n_b lines), c (n_c lines).
Pairwise coupling conductance matrices:
    Gab[i,j] : device between a_i and b_j
    Gbc[j,k] : device between b_j and c_k
    Gca[k,i] : device between c_k and a_i
Each line is one ideal node. We solve KCL exactly and compare with
the analytic predictions for two operating modes.
"""
import numpy as np

rng = np.random.default_rng(42)

def solve_trigrid(Gab, Gbc, Gca, Va=None, Vb=None, Vc=None):
    """Fixed voltages where given (arrays), floating where None.
    Returns (V_all, I_injected) with node ordering [a..., b..., c...].
    I_injected is the current each source must supply (meaningful at fixed nodes).
    """
    n_a, n_b = Gab.shape
    n_c = Gbc.shape[1]
    N = n_a + n_b + n_c
    # Full Laplacian of the device network
    L = np.zeros((N, N))
    A = slice(0, n_a); B = slice(n_a, n_a + n_b); C = slice(n_a + n_b, N)
    L[A, B] = -Gab;      L[B, A] = -Gab.T
    L[B, C] = -Gbc;      L[C, B] = -Gbc.T
    L[C, A] = -Gca;      L[A, C] = -Gca.T
    np.fill_diagonal(L, -L.sum(axis=1) + np.diag(L))

    V = np.zeros(N)
    fixed = np.zeros(N, dtype=bool)
    for sl, val in ((A, Va), (B, Vb), (C, Vc)):
        if val is not None:
            V[sl] = val
            fixed[sl] = True
    free = ~fixed
    if free.any():
        # KCL at floating nodes: L[free,free] V_free = -L[free,fixed] V_fixed
        V[free] = np.linalg.solve(L[np.ix_(free, free)],
                                  -L[np.ix_(free, fixed)] @ V[fixed])
    I = L @ V   # current injected by sources into each node
    return V, I

n = 5
# random positive conductances (memristors), arbitrary units
Gab = rng.uniform(0.1, 1.0, (n, n))
Gbc = rng.uniform(0.1, 1.0, (n, n))
Gca = rng.uniform(0.1, 1.0, (n, n))
Va = rng.uniform(-1, 1, n)
Vc = rng.uniform(-1, 1, n)

print("=== Mode 1: drive a and c, b at virtual ground ===")
V, I = solve_trigrid(Gab, Gbc, Gca, Va=Va, Vb=np.zeros(n), Vc=Vc)
Ib = -I[n:2*n]                      # current flowing INTO the b readout
pred = Gab.T @ Va + Gbc @ Vc        # note Gbc[j,k]: b_j--c_k, so I_b = Gbc @ Vc
print("I_b (simulated):", np.round(Ib, 6))
print("I_b (predicted):", np.round(pred, 6))
print("max |error|:", np.abs(Ib - pred).max())

print("\n=== Mode 2: drive a, b at virtual ground, c FLOATING ===")
V, I = solve_trigrid(Gab, Gbc, Gca, Va=Va, Vb=np.zeros(n), Vc=None)
Ib = -I[n:2*n]
Gac = Gca.T                          # a_i -- c_k coupling
Gcb = Gbc.T                          # c_k -- b_j coupling
D = np.diag(Gac.sum(axis=0) + Gcb.sum(axis=1))
M_eff = Gab.T + Gcb.T @ np.linalg.inv(D) @ Gac.T
pred = M_eff @ Va
print("I_b (simulated):", np.round(Ib, 6))
print("I_b (predicted):", np.round(pred, 6))
print("max |error|:", np.abs(Ib - pred).max())

print("\nEffective matrix seen from a->b (contains matrix PRODUCT Gcb^T D^-1 Gac^T):")
print(np.round(M_eff, 3))

print("\n=== Mode 2b: can we isolate a clean normalized matrix product? ===")
# Suppress direct a-b coupling (program Gab ~ 0): pure two-hop product
V, I = solve_trigrid(np.full((n, n), 1e-9), Gbc, Gca, Va=Va, Vb=np.zeros(n), Vc=None)
Ib = -I[n:2*n]
P = Gcb.T @ np.linalg.inv(D) @ Gac.T          # row-normalized product
print("two-hop I_b (simulated):", np.round(Ib, 6))
print("Gcb^T D^-1 Gac^T @ Va   :", np.round(P @ Va, 6))
print("max |error|:", np.abs(Ib - P @ Va).max())
