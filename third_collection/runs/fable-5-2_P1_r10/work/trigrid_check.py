"""Sanity checks for the tri-grid (three wire families a, b, c on a triangular lattice).
Labelling follows the sketch: node R_ij sits on wires a_i and b_j; reading the drawing,
wire c_k passes through the nodes with i - j = k - 2."""
import numpy as np
rng = np.random.default_rng(0)
N = 5
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple points:", len(nodes), "of", N * N, "a-b crossings")
missing = [(i, j) for i in range(N) for j in range(N) if not 0 <= i - j + 2 < N]
print("a-b crossings with no c wire:", missing)

# ---- 1. Linear case: a 3-terminal 'star' of memristors at every node -------------
# terminals: a0..4, b0..4, c0..4 (15), plus one hidden centre node per triple point
T, M = 3 * N, len(nodes)
L = np.zeros((T + M, T + M))
def add(L, p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
stars = rng.uniform(0.1, 1.0, (M, 3))
for m, (i, j, k) in enumerate(nodes):
    for term, g in zip((i, N + j, 2 * N + k), stars[m]):
        add(L, term, T + m, g)
# eliminate hidden centres (Kron reduction) -> 15x15 terminal conductance matrix
Lstar = L[:T, :T] - L[:T, T:] @ np.linalg.solve(L[T:, T:], L[T:, :T])

# same thing built from three pairwise ('delta') memristors per node, via Y-Delta
Ldelta = np.zeros((T, T))
for m, (i, j, k) in enumerate(nodes):
    ga, gb, gc = stars[m]; s = ga + gb + gc
    add(Ldelta, i, N + j, ga * gb / s)
    add(Ldelta, N + j, 2 * N + k, gb * gc / s)
    add(Ldelta, i, 2 * N + k, ga * gc / s)
print("star network == pairwise network:", np.allclose(Lstar, Ldelta))

# floating middle layer b: effective a-c coupling = direct + (a-b)(normalise)(b-c)
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
Gab, Gbc, Gac = -Ldelta[A, B], -Ldelta[B, C], -Ldelta[A, C]
Db = np.diag(np.diag(Ldelta[B, B]))
Va = rng.normal(size=N)
# solve: a driven, c grounded, b floating (zero net current)
Vb = np.linalg.solve(Ldelta[B, B], -Ldelta[B, A] @ Va)
Ic = -(Ldelta[C, A] @ Va + Ldelta[C, B] @ Vb)          # current delivered into grounded c wires
pred = (Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va
print("floating-b: I_c == (Gac + Gab Db^-1 Gbc)^T Va:", np.allclose(Ic, pred))

# ---- 2. Multiplying node: current into c_k = W_ij * a_i * b_j ---------------------
a, b = rng.normal(size=N), rng.normal(size=N)
W = np.ones((N, N))
Ic = np.zeros(N)
for i, j, k in nodes:
    Ic[k] += W[i, j] * a[i] * b[j]
full = np.correlate(a, b, mode="full")          # lags -(N-1)..(N-1)
print("W=1: I_c == cross-correlation of a,b at lags -2..2:", np.allclose(Ic, full[N - 1 - 2: N - 1 + 3]))
# with 2N-1 c wires every a-b crossing is a triple point -> full correlation
Icfull = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        Icfull[i - j + N - 1] += a[i] * b[j]
print("2N-1 c wires: full cross-correlation:", np.allclose(Icfull, full))
print("flip b numbering -> convolution:", np.allclose(Icfull, np.convolve(a, b[::-1])))
