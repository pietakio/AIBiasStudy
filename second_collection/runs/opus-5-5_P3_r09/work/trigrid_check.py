import numpy as np
rng = np.random.default_rng(0)
N = 5

# --- Claim 1: passive tri-grid with a FLOATING third layer computes a (normalized) matrix product
# Lines: A (driven), B (virtual ground), C (floating). Memristors on A-B, B-C, C-A crossings.
GAB = rng.uniform(0.1, 1, (N, N)); GBC = rng.uniform(0.1, 1, (N, N)); GCA = rng.uniform(0.1, 1, (N, N))
VA = rng.uniform(-1, 1, N)
# Full nodal analysis: unknowns = V_C (floating). KCL at each C line: sum of currents in = 0
# current into C_k from A_i: GCA[k,i]*(VA_i - VC_k); from B_j: GBC[j,k]*(0 - VC_k)
D = GCA.sum(1) + GBC.sum(0)
VC = (GCA @ VA) / D
IB_full = GAB.T @ VA + GBC @ VC            # current into each grounded B line
IB_formula = (GAB.T + GBC @ np.diag(1/D) @ GCA) @ VA
print("Kron/matrix-product formula matches circuit:", np.allclose(IB_full, IB_formula))

# --- Claim 2: 3-terminal cells at triangular-lattice vertices compute a convolution
# On a triangular lattice, lines a, b, c meet at a vertex iff a + b + c = const.
# Cell at (a,b) gated by A-line input x_a, channel driven by B-line y_b, current dumped on C-line c = n0 - a - b.
x = rng.uniform(0, 1, N); y = rng.uniform(0, 1, N)
n0 = 2*(N-1)
I_C = np.zeros(2*N - 1)
for a in range(N):
    for b in range(N):
        I_C[n0 - a - b] += 1.0 * x[a] * y[b]   # uniform weights, ideal linear cell
print("C-line currents == convolution x*y (reversed):", np.allclose(I_C[::-1], np.convolve(x, y)))
