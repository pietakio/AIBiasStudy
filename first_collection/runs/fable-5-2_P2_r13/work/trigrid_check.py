"""Numerical checks for the three-family (a, b, c) triangular crossbar.

Index convention read off the sketch: node R_ij sits on a_i and b_j, and the
c-line through it is c_k with k = i - j + m, where m = (N-1)/2.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
m = (N - 1) // 2
nodes = [(i, j, i - j + m) for i in range(N) for j in range(N) if 0 <= i - j + m < N]
print(f"N={N}: triple points = {len(nodes)}  (3m^2+3m+1 = {3*m*m+3*m+1}), "
      f"a-b crossings without a c-line = {N*N-len(nodes)}")
print("nodes per line:", [sum(1 for n in nodes if n[0] == i) for i in range(N)])


def laplacian(Gab, Gbc, Gca):
    """3N x 3N nodal conductance matrix, wire order [a | b | c]."""
    L = np.zeros((3 * N, 3 * N))
    def add(p, q, g):
        L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
    for i in range(N):
        for j in range(N):
            add(i, N + j, Gab[i, j])
    for j in range(N):
        for k in range(N):
            add(N + j, 2 * N + k, Gbc[j, k])
    for k in range(N):
        for i in range(N):
            add(2 * N + k, i, Gca[k, i])
    return L


# ---- Case 1: delta node (three independent two-terminal devices per node) ----
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gca = np.zeros((N, N))
for i, j, k in nodes:
    Gab[i, j], Gbc[j, k], Gca[k, i] = rng.uniform(0.1, 1.0, 3)
L = laplacian(Gab, Gbc, Gca)
Va = rng.normal(size=N)
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)

# (1a) a driven, b and c clamped at virtual ground
V = np.concatenate([Va, np.zeros(2 * N)])
I = L @ V
print("\n[delta] b,c clamped:  I_b = Gab^T Va ?", np.allclose(-I[B], Gab.T @ Va),
      "| I_c = Gca Va ?", np.allclose(-I[C], Gca @ Va))

# (1b) a driven, b floating, c clamped  -> Kron reduction of the b layer
Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)
Ic = -(L[C, A] @ Va + L[C, B] @ Vb)
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
pred = (Gca + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va
print("[delta] b floating:   I_c = (Gca + Gbc^T Db^-1 Gab^T) Va ?", np.allclose(Ic, pred))
print("        b-line voltages are convex combinations of Va:",
      np.allclose((np.linalg.inv(Db) @ Gab.T).sum(1) <= 1, True))

# ---- Case 2: star (Y) node, one internal floating node per triple point ----
ga, gb, gc = (rng.uniform(0.1, 1.0, len(nodes)) for _ in range(3))
M = 3 * N + len(nodes)
LY = np.zeros((M, M))
for n, (i, j, k) in enumerate(nodes):
    for wire, g in ((i, ga[n]), (N + j, gb[n]), (2 * N + k, gc[n])):
        p = 3 * N + n
        LY[p, p] += g; LY[wire, wire] += g; LY[p, wire] -= g; LY[wire, p] -= g
E, X = slice(0, 3 * N), slice(3 * N, M)
LY_red = LY[E, E] - LY[E, X] @ np.linalg.solve(LY[X, X], LY[X, E])
Gab2 = np.zeros((N, N)); Gbc2 = np.zeros((N, N)); Gca2 = np.zeros((N, N))
for n, (i, j, k) in enumerate(nodes):
    s = ga[n] + gb[n] + gc[n]
    Gab2[i, j] = ga[n] * gb[n] / s; Gbc2[j, k] = gb[n] * gc[n] / s; Gca2[k, i] = gc[n] * ga[n] / s
print("\n[star]  Kron-reduced network == delta network via Y-Delta ?",
      np.allclose(LY_red, laplacian(Gab2, Gbc2, Gca2)))

# ---- Case 3: bilinear three-terminal node (e.g. triode FET: a=drain, b=gate, c=source) ----
a, b = rng.normal(size=N), rng.normal(size=N)
Ic = np.zeros(N)
for i, j, k in nodes:
    Ic[k] += a[i] * b[j]                       # uniform node gain
print("\n[bilinear] uniform gain: I_c == cross-correlation(a, b), 'same' window ?",
      np.allclose(Ic, np.correlate(a, b, mode="same")))
# roles permuted: c-line sets the gain of a whole diagonal -> a->b map is Toeplitz
h = rng.normal(size=N)
T = np.zeros((N, N))
for i, j, k in nodes:
    T[j, i] = h[k]
is_toeplitz = all(np.allclose(np.diag(T, d), np.diag(T, d)[0]) for d in range(-m, m + 1))
print("[bilinear] c used as control: a->b matrix is Toeplitz (kernel = c vector) ?", is_toeplitz)
print("           I_b == correlation of a with kernel h ?",
      np.allclose(T @ a, np.correlate(a, h, mode="same")),
      "| == convolution with the reversed kernel ?",
      np.allclose(T @ a, np.convolve(a, h[::-1], mode="same")))

# ---- Geometry at equal wire pitch p ----
area_node = 2 / np.sqrt(3)
print(f"\narea per triple point = {area_node:.3f} p^2 (square crossbar: 1 p^2)")
print(f"pairwise overlaps per p^2: tri-grid {3/area_node:.2f} vs 2.00 for an orthogonal 3-layer stack")
