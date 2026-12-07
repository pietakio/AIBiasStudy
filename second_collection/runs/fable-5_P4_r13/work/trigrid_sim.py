"""
Tri-grid (tripartite memristor network) — verification of operating modes.

Three line families A, B, C with N lines each.
Devices: G_ab[i,j] between a_i,b_j ; G_bc[j,k] between b_j,c_k ; G_ca[k,i] between c_k,a_i.

We solve the *full* nodal (Kirchhoff) equations with Dirichlet conditions on
driven/grounded lines, and compare measured currents against the closed-form
predictions for each mode.
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5

# random positive conductances (uS-scale memristor values)
Gab = rng.uniform(10e-6, 100e-6, (N, N))   # a_i -- b_j
Gbc = rng.uniform(10e-6, 100e-6, (N, N))   # b_j -- c_k
Gca = rng.uniform(10e-6, 100e-6, (N, N))   # c_k -- a_i

# ---- full nodal solver for the tripartite network ----------------------
def solve_network(Va=None, Vb=None, Vc=None):
    """Any family given a voltage vector is Dirichlet-clamped; families
    passed as None are floating. Returns (V, I) where I is the net current
    *into* each node from the network (for clamped nodes = source/TIA current)."""
    # node ordering: A:0..N-1, B:N..2N-1, C:2N..3N-1
    W = np.zeros((3*N, 3*N))
    W[0:N,     N:2*N] = Gab
    W[N:2*N,   2*N:3*N] = Gbc
    W[2*N:3*N, 0:N]  = Gca
    W = W + W.T                              # symmetric conductance graph
    L = np.diag(W.sum(1)) - W                # Laplacian
    V = np.zeros(3*N); clamped = np.zeros(3*N, bool)
    for vals, sl in [(Va, slice(0, N)), (Vb, slice(N, 2*N)), (Vc, slice(2*N, 3*N))]:
        if vals is not None:
            V[sl] = vals; clamped[sl] = True
    f = ~clamped
    if f.any():                              # solve floating nodes: L_ff V_f = -L_fc V_c
        V[f] = np.linalg.solve(L[np.ix_(f, f)], -L[np.ix_(f, ~f)] @ V[~f])
    I = -L @ V                               # current delivered into each node
    return V, I

Va = rng.uniform(-0.2, 0.2, N)
Vc = rng.uniform(-0.2, 0.2, N)

print("=== Mode 1: drive A, ground B and C  ->  two MVMs simultaneously ===")
V, I = solve_network(Va=Va, Vb=np.zeros(N), Vc=np.zeros(N))
Ib, Ic = I[N:2*N], I[2*N:3*N]
print("I_b  == Gab^T Va :", np.allclose(Ib, Gab.T @ Va))
print("I_c  == Gca   Va :", np.allclose(Ic, Gca @ Va))

print("\n=== Mode 2: drive A and C, ground B  ->  fused y = M1 x + M2 u ===")
V, I = solve_network(Va=Va, Vb=np.zeros(N), Vc=Vc)
Ib = I[N:2*N]
print("I_b == Gab^T Va + Gbc Vc :", np.allclose(Ib, Gab.T @ Va + Gbc @ Vc))

print("\n=== Mode 3: drive A, ground B, let C FLOAT -> Schur complement ===")
V, I = solve_network(Va=Va, Vb=np.zeros(N))
Ib = I[N:2*N]
Vc_float = V[2*N:3*N]
D = np.diag(Gca.sum(1) + Gbc.sum(0))         # total conductance hanging on each c_k
Vc_pred = np.linalg.solve(D, Gca @ Va)
M_eff   = Gab.T + Gbc @ np.linalg.solve(D, Gca)   # Schur complement operator
print("V_c settles to D^-1 Gca Va      :", np.allclose(Vc_float, Vc_pred))
print("I_b == (Gab^T + Gbc D^-1 Gca) Va:", np.allclose(Ib, M_eff @ Va))
print("  -> effective operator contains the PRODUCT Gbc D^-1 Gca of two")
print("     programmable matrices, computed in one analog relaxation step.")

print("\n=== Bonus: Mode 2 as an RNN cell  h' = tanh(W h + U x) ===")
h  = rng.uniform(-0.1, 0.1, N); x = rng.uniform(-0.1, 0.1, N)
_, I = solve_network(Va=h, Vb=np.zeros(N), Vc=x)
h_new = np.tanh(1e4 * I[N:2*N])              # TIA gain + nonlinearity in periphery
print("one-shot recurrent pre-activation, no intermediate ADC/DAC:", h_new.round(3))
