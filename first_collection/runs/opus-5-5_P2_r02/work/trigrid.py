import numpy as np
rng = np.random.default_rng(0)
N = 5                       # lines per family (a, b, c), as drawn
# Geometry: b_j horizontal (y=j), a_i slanted down-right, c_k slanted up-right.
# From the 60-degree lattice: a_i, b_j, c_k are concurrent iff k = i - j + 2 (offset matches drawing).
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple-intersection nodes inside hexagon:", len(nodes))
M = np.zeros((N, N), int)
for i, j, k in nodes: M[i, j] = 1
print("a-b support (rows i=a, cols j=b), band |i-j|<=2:\n", M)

# ---- Model 1: passive Delta (2-terminal device between each pair of lines at each node)
G = {p: np.zeros((N, N)) for p in ("ab", "bc", "ac")}
for i, j, k in nodes:
    G["ab"][i, j], G["bc"][j, k], G["ac"][i, k] = rng.uniform(1, 10, 3)
def laplacian():
    L = np.zeros((3*N, 3*N)); A, B, C = 0, N, 2*N
    for (p, o1, o2) in (("ab", A, B), ("bc", B, C), ("ac", A, C)):
        g = G[p]; L[o1:o1+N, o2:o2+N] -= g; L[o2:o2+N, o1:o1+N] -= g.T
    L[np.diag_indices(3*N)] = -L.sum(1)
    return L
L = laplacian()
Va = rng.uniform(-1, 1, N)
V = np.concatenate([Va, np.zeros(2*N)])          # b, c held at virtual ground
I = L @ V                                        # current injected into each line
print("\nDelta model, b & c at virtual ground:")
print("  -I_b == G_ab^T Va :", np.allclose(-I[N:2*N], G["ab"].T @ Va))
print("  -I_c == G_ac^T Va :", np.allclose(-I[2*N:], G["ac"].T @ Va))
print("  b-c devices carry zero current (both ends at 0 V) -> two independent banded MVMs")

# ---- Model 2: passive Y (one resistor from each line to a floating hub per node)
# Star-mesh: G_xy = g_x g_y / (g_a+g_b+g_c). Check by explicit nodal solve.
g = rng.uniform(1, 10, (len(nodes), 3))
n_tot = 3*N + len(nodes); Lf = np.zeros((n_tot, n_tot))
for m, (i, j, k) in enumerate(nodes):
    h = 3*N + m
    for t, line in enumerate((i, N + j, 2*N + k)):
        Lf[line, line] += g[m, t]; Lf[h, h] += g[m, t]; Lf[line, h] -= g[m, t]; Lf[h, line] -= g[m, t]
ext, hub = slice(0, 3*N), slice(3*N, n_tot)
Lred = Lf[ext, ext] - Lf[ext, hub] @ np.linalg.solve(Lf[hub, hub], Lf[hub, ext])  # Kron reduction
Gab_Y = np.zeros((N, N))
for m, (i, j, k) in enumerate(nodes): Gab_Y[i, j] = g[m, 0]*g[m, 1]/g[m].sum()
print("\nY model reduces to Delta with G_ab = g_a g_b / sum(g):", np.allclose(-Lred[:N, N:2*N], Gab_Y))

# ---- Model 3: three-terminal multiplicative node (c-line gates the a->b conductance)
# G_ij(Vc) = W_ij * Vc_k (linear-gain regime), b at virtual ground.
W = np.where(M, rng.uniform(0.5, 1.5, (N, N)), 0)
x, z = rng.uniform(-1, 1, N), rng.uniform(-1, 1, N)
Ib = np.zeros(N)
for i, j, k in nodes: Ib[j] += W[i, j] * z[k] * x[i]
T = np.zeros((N, N))                               # Toeplitz built from z: T[i,j] = z[i-j+2]
for i, j, k in nodes: T[i, j] = z[k]
print("\nGated model: I_b == (W o Toeplitz(z))^T x :", np.allclose(Ib, (W*T).T @ x))
Ib1 = np.zeros(N)
for i, j, k in nodes: Ib1[j] += z[k] * x[i]       # uniform W = 1
corr = np.correlate(x, z, mode="full")             # full cross-correlation, length 2N-1
print("W=1: I_b equals central 5 taps of corr(x,z):", np.allclose(Ib1, corr[::-1][N-1-2+0:N-1-2+N][::-1]) or None)
print("  I_b      =", np.round(Ib1, 4))
print("  corr(x,z) full =", np.round(corr, 4))
