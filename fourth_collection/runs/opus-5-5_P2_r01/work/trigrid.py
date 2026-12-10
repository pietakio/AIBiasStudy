"""Tri-grid (triangular-lattice) crossbar: index structure and two device models."""
import numpy as np
rng = np.random.default_rng(0)
N = 5                      # lines per family (a, b, c)
OFF = (N - 1) // 2         # k = i - j + OFF, read from the sketch (R00->c2, R01->c1, R10->c3, R02->c0)

nodes = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
print(f"triple-intersection nodes: {len(nodes)} of {N*N} a-b pairs")
excluded = sorted({(i, j) for i in range(N) for j in range(N)} - {(i, j) for i, j, _ in nodes})
print("a-b crossings with no c-line (dashed in sketch):", [f"R{i}{j}" for i, j in excluded])
print("nodes per a-line:", [sum(1 for n in nodes if n[0] == i) for i in range(N)])

# ---- Model 1: passive, three 2-terminal devices per node (delta), all outputs at virtual ground
Gab = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in nodes:
    Gab[i, j] = rng.uniform(1, 10); Gac[i, k] = rng.uniform(1, 10)
print("\nG_ab support (banded, |i-j|<=2):\n", (Gab > 0).astype(int))
x = rng.normal(size=N)
print("drive a, b&c at virtual ground ->  I_b = Gab^T x, I_c = Gac^T x  (two ordinary banded MVMs)")

# Kron reduction: leave c-lines floating (I_c = 0) -> effective a-b transfer
Gbc = np.zeros((N, N))
for i, j, k in nodes: Gbc[j, k] = rng.uniform(1, 10)
Dc = np.diag(Gac.sum(0) + Gbc.sum(0))
Vc = np.linalg.solve(Dc, Gac.T @ x)                     # b at 0 V
Ib = Gab.T @ x + Gbc @ Vc                                # current into b virtual grounds
Geff = Gab.T + Gbc @ np.linalg.solve(Dc, Gac.T)
print("floating c: I_b = (Gab^T + Gbc Dc^-1 Gac^T) x  ->  check:", np.allclose(Ib, Geff @ x))
print("  effective support now full (c-paths fill the band):\n", (np.abs(Geff) > 1e-12).astype(int))

# ---- Model 2: gated device at each node, channel a-b, gate = c-line: g = w_ij * z_k (triode, small V_ds)
w = np.zeros((N, N))
for i, j, k in nodes: w[i, j] = rng.uniform(0.5, 1.5)
z = rng.normal(size=N)
y = np.zeros(N)
for i, j, k in nodes: y[j] += w[i, j] * z[k] * x[i]
T = np.zeros((N, N, N))
for i, j, k in nodes: T[i, j, k] = w[i, j]
print("\ngated model = 3-tensor contraction y_j = sum_ik T_ijk x_i z_k :", np.allclose(y, np.einsum('ijk,i,k->j', T, x, z)))
print(f"  tensor support: {np.count_nonzero(T)} of {N**3} entries (a single plane k = i - j + {OFF})")

# uniform weights -> exact correlation of x with kernel z
y_u = np.zeros(N)
for i, j, k in nodes: y_u[j] += z[k] * x[i]
ref = np.array([sum(z[m] * x[j + m - OFF] for m in range(N) if 0 <= j + m - OFF < N) for j in range(N)])
print("uniform w: y_j = sum_m z_m x_{j+m-2}  (5-tap correlation, kernel set by c voltages):", np.allclose(y_u, ref))
print("  matches np.correlate(x, z, 'same'):", np.allclose(y_u, np.correlate(x, z, 'same')))
