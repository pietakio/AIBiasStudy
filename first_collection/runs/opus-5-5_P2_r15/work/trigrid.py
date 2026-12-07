"""Tri-grid (triangular-lattice) crossbar: structure and two node models.
Families: a (i), b (j), c (k). Lattice constraint inferred from the sketch:
nodes exist where k = i - j + 2 lies in 0..N-1 (19 nodes for N=5, hexagon)."""
import numpy as np
rng = np.random.default_rng(0)
N = 5
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("nodes:", len(nodes), "(square crossbar would have", N*N, ")")
for j in reversed(range(N)):
    print(f" b{j}:", [f"R{i}{j}/c{k}" for (i, jj, k) in nodes if jj == j])

# ---- Model 1: passive delta (3 two-terminal memristors per node) ----
Gab, Gbc, Gca = (rng.uniform(1e-5, 1e-4, len(nodes)) for _ in range(3))
M = 3 * N
def idx(f, n): return {"a": 0, "b": N, "c": 2 * N}[f] + n
L = np.zeros((M, M))  # conductance (Laplacian) matrix of the line network
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for n, (i, j, k) in enumerate(nodes):
    add(idx("a", i), idx("b", j), Gab[n]); add(idx("b", j), idx("c", k), Gbc[n]); add(idx("c", k), idx("a", i), Gca[n])
# All lines voltage-driven -> I = L V  (pure linear map, superposition holds)
V1, V2 = rng.normal(size=M), rng.normal(size=M)
print("\nPassive: superposition error:", np.abs(L @ (V1 + V2) - L @ V1 - L @ V2).max())
# Float the c-lines: effective a/b network = Schur complement (one-step 'nonlinear-in-G' map)
ab = np.arange(2 * N); c = np.arange(2 * N, 3 * N)
Leff = L[np.ix_(ab, ab)] - L[np.ix_(ab, c)] @ np.linalg.solve(L[np.ix_(c, c)], L[np.ix_(c, ab)])
print("Floating-c effective a-b coupling differs from direct Gab by rank <=", np.linalg.matrix_rank(Leff - L[np.ix_(ab, ab)], tol=1e-12))

# ---- Model 2: multiplicative node (c-line gates an a-b channel), I_node = w * Vc * (Va - Vb) ----
x, y = rng.normal(size=N), rng.normal(size=N)   # x on a-lines, y on c-lines, b-lines at virtual ground
w = np.ones(len(nodes))
Ib = np.zeros(N)
for n, (i, j, k) in enumerate(nodes):
    Ib[j] += w[n] * y[k] * x[i]
# Expected: correlation  Ib[j] = sum_i x_i y_{i-j+2}
ref = np.array([sum(x[i] * y[i - j + 2] for i in range(N) if 0 <= i - j + 2 < N) for j in range(N)])
print("\nMultiplicative nodes, uniform w:")
print(" b-currents == correlation:", np.allclose(Ib, ref))
# Relabel j' = N-1-j  -> becomes 'same'-mode convolution of x and y
print(" with c-index reversed (y fed as y[::-1]) == np.convolve(x,y,'same'):", np.allclose(Ib, np.convolve(x, y[::-1], "same")))
# Extend c-family to 2N-1 lines (rhombus, all N^2 nodes) -> full linear convolution on c outputs
z = rng.normal(size=N)  # z on b-lines, read c currents with node I = w*Va*Vb product
Ic = np.zeros(2 * N - 1)
for i in range(N):
    for jr in range(N):          # jr = reversed b index
        Ic[i + jr] += x[i] * z[jr]
print(" rhombus (2N-1 c-lines) == full convolution:", np.allclose(Ic, np.convolve(x, z, "full")))
