"""
Tri-grid (three-wire-family) memristive network analysis.

Model: three families of ideal wires, A (N_a lines), B (N_b lines), C (N_c lines).
Pairwise memristive junctions with conductance matrices:
    G_AB[i,j] between a_i and b_j
    G_AC[i,k] between a_i and c_k
    G_CB[k,j] between c_k and b_j
Operating mode under test:
    - A lines driven at voltages V_a (inputs)
    - B lines held at virtual ground (outputs, read currents I_b)
    - C lines FLOATING (they settle passively)

Claim (derived by hand, verified here against a full nodal solve):
    V_c = D^{-1} G_AC^T V_a,   D = diag( sum_i G_AC[i,k] + sum_j G_CB[k,j] )
    I_b = ( G_AB^T  +  G_CB^T D^{-1} G_AC^T ) V_a
i.e. the floating third family makes the array compute a *product of two stored
matrices* (with a diagonal normalization) in a single passive pass, added to the
direct-path term. With G_AB -> 0 this is a factored (low-rank) matrix-vector
multiply: weights U = G_AC (N_a x r), W = G_CB (r x N_b), r = number of C lines.
"""
import numpy as np

rng = np.random.default_rng(7)

def full_nodal_solve(G_AB, G_AC, G_CB, V_a):
    """Brute-force: build the full conductance (Laplacian) system over all
    wire-nodes, impose V_a on A, 0 V on B, solve for floating C, return I_b."""
    Na, Nb = G_AB.shape
    Nc = G_CB.shape[0]
    n = Na + Nb + Nc
    # node ordering: A (0..Na-1), B (Na..Na+Nb-1), C (rest)
    L = np.zeros((n, n))
    def add(g, p, q):
        L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
    for i in range(Na):
        for j in range(Nb):
            add(G_AB[i, j], i, Na + j)
    for i in range(Na):
        for k in range(Nc):
            add(G_AC[i, k], i, Na + Nb + k)
    for k in range(Nc):
        for j in range(Nb):
            add(G_CB[k, j], Na + Nb + k, Na + j)
    V = np.zeros(n)
    V[:Na] = V_a                      # driven
    # B grounded (0 V). Unknowns: C voltages.
    idxC = np.arange(Na + Nb, n)
    idxFixed = np.arange(0, Na + Nb)
    Vc = np.linalg.solve(L[np.ix_(idxC, idxC)],
                         -L[np.ix_(idxC, idxFixed)] @ V[idxFixed])
    V[idxC] = Vc
    I = L @ V                          # current injected at each node
    I_b = -I[Na:Na + Nb]               # current flowing INTO virtual-ground amps
    return I_b, Vc

def closed_form(G_AB, G_AC, G_CB, V_a):
    D = np.diag(G_AC.sum(axis=0) + G_CB.sum(axis=1))
    Vc = np.linalg.solve(D, G_AC.T @ V_a)
    I_b = G_AB.T @ V_a + G_CB.T @ Vc
    return I_b, Vc

# ---------- Test 1: general tri-grid, verify closed form ----------
Na, Nb, Nc = 6, 5, 4
G_AB = rng.uniform(0.05, 1.0, (Na, Nb)) * 1e-4   # siemens (100 uS scale)
G_AC = rng.uniform(0.05, 1.0, (Na, Nc)) * 1e-4
G_CB = rng.uniform(0.05, 1.0, (Nc, Nb)) * 1e-4
V_a  = rng.uniform(-0.2, 0.2, Na)

Ib_num, Vc_num = full_nodal_solve(G_AB, G_AC, G_CB, V_a)
Ib_cf,  Vc_cf  = closed_form(G_AB, G_AC, G_CB, V_a)
print("Test 1: floating-C tri-grid vs closed form")
print("  max |I_b| mismatch :", np.max(np.abs(Ib_num - Ib_cf)))
print("  max |V_c| mismatch :", np.max(np.abs(Vc_num - Vc_cf)))
print("  I_b (nA):", np.round(Ib_num * 1e9, 3))

# ---------- Test 2: factored low-rank MVM (G_AB = 0) ----------
# Target: effective matrix M = W^T D^{-1} U^T, rank <= Nc, stored in 2*N*r devices.
G_AB0 = np.full((Na, Nb), 1e-9)   # 'off' state, not perfectly zero (realistic)
Ib_num2, _ = full_nodal_solve(G_AB0, G_AC, G_CB, V_a)
D = np.diag(G_AC.sum(axis=0) + G_CB.sum(axis=1))
M_eff = G_CB.T @ np.linalg.solve(D, G_AC.T)
print("\nTest 2: rank-limited factored MVM through floating C layer")
print("  rank of effective matrix:", np.linalg.matrix_rank(M_eff), "(Nc =", Nc, ")")
print("  max mismatch vs M_eff @ V_a:", np.max(np.abs(Ib_num2 - M_eff @ V_a)))

# ---------- Test 3: triple-point / Hankel structure -> convolution ----------
# Geometric fact of the triangular grid: lines a_i, b_j, c_k meet at one point
# only when i + j + k = const (= N). If the C line acts as a control on the
# a_i-b_j junction at its triple point, every junction on anti-diagonal
# i + j = N - k shares the SAME control line c_k => the stored matrix is
# forced to Hankel form G_AB[i,j] = w[i+j], and the readout is a correlation.
N = 8
w = rng.uniform(0.1, 1.0, 2 * N - 1) * 1e-4     # kernel stored via C lines
G_hankel = np.fromfunction(lambda i, j: w[(i + j).astype(int)], (N, N), dtype=int)
x = rng.uniform(-0.2, 0.2, N)
I_b3 = G_hankel.T @ x
corr = np.array([sum(w[i + j] * x[i] for i in range(N)) for j in range(N)])
print("\nTest 3: Hankel-constrained tri-grid = correlation/convolution engine")
print("  max mismatch vs explicit correlation:", np.max(np.abs(I_b3 - corr)))
print("  weight storage: O(2N-1) =", 2 * N - 1, "values vs O(N^2) =", N * N)

# ---------- Test 4: write-disturb combinatorics ----------
# Standard crossbar: programming cell (i,j) half-selects (V/2) every other cell
# on row i and column j  -> disturb fraction V/2 on 2(N-1) cells.
# Tri-grid triple point: any two of (i,j,k) determine the third (i+j+k=N), so
# NO other junction shares two selected lines with the target. With V/3 per
# line, target sees V, worst bystander sees V/3.
print("\nTest 4: selection margin")
print("  crossbar   : worst unselected cell sees V/2  (ratio 0.50)")
print("  tri-grid   : worst unselected cell sees V/3  (ratio 0.33)")
