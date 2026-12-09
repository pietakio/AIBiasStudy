"""Sanity checks for the tri-layer (triangular) crossbar idea.
Labelling follows the sketch: node R_ij sits on a_i and b_j."""
import numpy as np
rng = np.random.default_rng(0)
N = 5

# --- 1. Geometry: which c-line passes through R_ij? -------------------------
# position of R_ij: i steps along b (horizontal), j steps along the a-direction
e_i = np.array([1.0, 0.0]); e_j = np.array([-0.5, np.sqrt(3)/2])
c_dir = np.array([0.5, np.sqrt(3)/2])           # direction of c wires
n_c = np.array([-c_dir[1], c_dir[0]])           # normal to c wires
offs = {(i, j): round(float((i*e_i + j*e_j) @ n_c) / (np.sqrt(3)/2), 6)
        for i in range(N) for j in range(N)}
assert all(abs(v - (j - i)) < 1e-9 for (i, j), v in offs.items())
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("c index = i - j + 2 ; triple points with 5 wires/family:", len(nodes), "of", N*N)
print("a-b crossings with no c wire:", sorted((i, j) for i in range(N) for j in range(N) if not 0 <= i-j+2 < N))

# --- 2. Linear 2-terminal devices (a-b, b-c, c-a memristor at every node) ---
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in nodes:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1, 3)
# full nodal (Laplacian) matrix of the tripartite network, node order a,b,c
Z = np.zeros((N, N))
W = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(W.sum(1)) - W
Va = rng.normal(size=N)
# (a) drive a, hold b and c at virtual ground -> two MVPs at once
I = L @ np.concatenate([Va, np.zeros(2*N)])
print("two MVPs at once:", np.allclose(-I[N:2*N], Gab.T @ Va), np.allclose(-I[2*N:], Gac.T @ Va))
# (b) drive a, ground b, FLOAT c -> solve KCL on c, compare to closed form
Lcc = L[2*N:, 2*N:]; Lca = L[2*N:, :N]
Vc = np.linalg.solve(Lcc, -Lca @ Va)
Ib = -(L[N:2*N, :N] @ Va + L[N:2*N, 2*N:] @ Vc)
Dc = np.diag(Gac.sum(0) + Gbc.sum(0))
Geff = Gab.T + Gbc @ np.linalg.inv(Dc) @ Gac.T
print("floating-c closed form  I_b = (Gab^T + Gbc Dc^-1 Gac^T) Va :", np.allclose(Ib, Geff @ Va))

# --- 3. Three-terminal multiplying node: I(node) = w_ij * x_i * y_j onto c_k
M = 9                                            # full parallelogram: 2N-1 c wires
x, y = rng.normal(size=N), rng.normal(size=N)
Ic = np.zeros(M)
for i in range(N):
    for j in range(N):
        Ic[i - j + N - 1] += x[i] * y[j]         # uniform weights
print("c currents == cross-correlation of x and y:", np.allclose(Ic, np.correlate(x, y, 'full')))
Ic2 = np.zeros(M)
for i in range(N):
    for j in range(N):
        Ic2[i + (N-1-j)] += x[i] * y[N-1-j]      # reverse the b numbering
print("reverse one family's numbering -> convolution:", np.allclose(Ic2, np.convolve(x, y[::-1][::-1])) or np.allclose(Ic2, np.convolve(x, y)))
