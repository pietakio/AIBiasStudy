"""
Nodal analysis of Rachel's tri-grid (three-family memristor crossbar).

Wire families: a (N wires), b (N wires), c (N wires).
Device populations: Gab[i,j] between a_i,b_j ; Gbc[j,k] between b_j,c_k ;
Gac[i,k] between a_i,c_k.  (Three interleaved crossbars.)

We treat each wire as one ideal node (no wire resistance) and solve KCL.
"""
import numpy as np

rng = np.random.default_rng(42)
N = 5

def solve_network(Gab, Gbc, Gac, clamps):
    """clamps: dict node_index -> voltage. Nodes 0..N-1 = a, N..2N-1 = b, 2N..3N-1 = c.
    Returns (V_all, I_into_clamped) where I is current flowing INTO the network
    at each clamped node (dict)."""
    M = 3 * N
    L = np.zeros((M, M))          # Laplacian
    def add(p, q, g):
        L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
    for i in range(N):
        for j in range(N):
            add(i,       N + j, Gab[i, j])
    for j in range(N):
        for k in range(N):
            add(N + j,   2*N + k, Gbc[j, k])
    for i in range(N):
        for k in range(N):
            add(i,       2*N + k, Gac[i, k])

    clamped = sorted(clamps)
    free    = [n for n in range(M) if n not in clamps]
    Vc = np.array([clamps[n] for n in clamped])
    if free:
        Lff = L[np.ix_(free, free)]
        Lfc = L[np.ix_(free, clamped)]
        Vf = np.linalg.solve(Lff, -Lfc @ Vc)
    else:
        Vf = np.array([])
    V = np.zeros(M)
    V[clamped] = Vc
    V[free] = Vf
    I = L @ V                      # current injected at each node
    return V, {n: I[n] for n in clamped}

# random "programmed" conductances (arbitrary units)
Gab = rng.uniform(0.1, 1.0, (N, N))
Gbc = rng.uniform(0.1, 1.0, (N, N))
Gac = rng.uniform(0.1, 1.0, (N, N))
x = rng.uniform(-1, 1, N)   # drive on a
z = rng.uniform(-1, 1, N)   # drive on c

print("="*70)
print("MODE 1: drive a with x, drive c with z, read b at virtual ground")
print("Prediction:  I_b = Gab^T x + Gbc z   (fused dual MVM, one shot)")
clamps = {i: x[i] for i in range(N)}
clamps.update({2*N + k: z[k] for k in range(N)})
clamps.update({N + j: 0.0 for j in range(N)})
V, I = solve_network(Gab, Gbc, Gac, clamps)
I_b = np.array([-I[N + j] for j in range(N)])   # current flowing out into the TIA
pred = Gab.T @ x + Gbc @ z
print("simulated :", np.round(I_b, 6))
print("predicted :", np.round(pred, 6))
print("max error :", np.abs(I_b - pred).max())

print()
print("="*70)
print("MODE 2: drive a with x, let b FLOAT (hidden layer), read c at 0")
print("Prediction: I_c = (Gac^T + Gbc^T D^-1 Gab^T) x,")
print("            D = diag(sum_i Gab[i,j] + sum_k Gbc[j,k])  (Schur complement)")
clamps = {i: x[i] for i in range(N)}
clamps.update({2*N + k: 0.0 for k in range(N)})
V, I = solve_network(Gab, Gbc, Gac, clamps)
I_c = np.array([-I[2*N + k] for k in range(N)])
D = np.diag(Gab.sum(axis=0) + Gbc.sum(axis=1))
M_eff = Gac.T + Gbc.T @ np.linalg.inv(D) @ Gab.T
pred = M_eff @ x
print("simulated :", np.round(I_c, 6))
print("predicted :", np.round(pred, 6))
print("max error :", np.abs(I_c - pred).max())

print()
print("="*70)
print("MODE 2b: one-shot MATRIX PRODUCT. Turn a-c devices OFF (HRS ~ 0).")
print("Then  M_eff = Gbc^T D^-1 Gab^T  -- a factored (rank-limited) product")
Gac0 = np.full((N, N), 1e-6)     # HRS leakage
V, I = solve_network(Gab, Gbc, Gac0, clamps)
I_c = np.array([-I[2*N + k] for k in range(N)])
D = np.diag(Gab.sum(axis=0) + Gbc.sum(axis=1) + Gac0.sum(axis=0)*0)  # leakage negligible
pred = (Gbc.T @ np.linalg.inv(D) @ Gab.T) @ x
print("simulated :", np.round(I_c, 6))
print("predicted :", np.round(pred, 6))
print("max rel err:", (np.abs(I_c - pred) / np.abs(pred)).max())

print()
print("="*70)
print("MODE 3: role rotation -- same chip, drive b, read a; different matrix pair")
clamps = {N + j: x[j] for j in range(N)}
clamps.update({i: 0.0 for i in range(N)})
clamps.update({2*N + k: 0.0 for k in range(N)})
V, I = solve_network(Gab, Gbc, Gac, clamps)
I_a = np.array([-I[i] for i in range(N)])
pred = Gab @ x
print("I_a sim   :", np.round(I_a, 6))
print("Gab x     :", np.round(pred, 6))
print("max error :", np.abs(I_a - pred).max())
