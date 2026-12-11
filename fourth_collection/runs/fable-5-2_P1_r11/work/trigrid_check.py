"""Sanity checks for the tri-grid crossbar idea (labels follow the sketch:
a_i = red, b_j = yellow, c_k = green, R_ij = crossing of a_i and b_j)."""
import numpy as np

rng = np.random.default_rng(0)
N = 5

# --- 1. Geometry: which a/b crossings also have a c wire through them? -------
# Three line families with unit normals 120 degrees apart; spacing 1.
ang = np.deg2rad([0, 120, 240])
n = np.stack([np.cos(ang), np.sin(ang)], axis=1)          # normals of a, b, c
off = (N - 1) / 2                                          # centre each family


def crossing(i, j):
    """Point where a_i and b_j cross."""
    return np.linalg.solve(n[:2], [i - off, j - off])


triples = {}
for i in range(N):
    for j in range(N):
        kc = n[2] @ crossing(i, j) + off                   # c "index" at that point
        k = int(round(kc))
        assert abs(kc - k) < 1e-9                          # always lands on the c lattice
        if 0 <= k < N:
            triples[(i, j)] = k
print(f"a-b crossings: {N*N}, triple points: {len(triples)}")
print("index rule i+j+k constant:", {i + j + k for (i, j), k in triples.items()})
# (the sketch numbers one family in the opposite direction, giving k = i - j + 2)
k_of = {(i, j): i - j + 2 for i in range(N) for j in range(N) if 0 <= i - j + 2 < N}
print("a-b crossings with no c wire:", sorted(set((i, j) for i in range(N) for j in range(N)) - set(k_of)))

# --- 2. Linear two-terminal devices, stack a-b-c, middle layer floating ------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N))
for (i, j), k in k_of.items():
    Gab[i, j] = rng.uniform(0.1, 1.0)                      # device between a_i and b_j
    Gbc[j, k] = rng.uniform(0.1, 1.0)                      # device between b_j and c_k
# Full nodal analysis on the 3N wires (order: a, b, c)
A = np.zeros((3 * N, 3 * N))
A[:N, N:2 * N] = Gab; A[N:2 * N, 2 * N:] = Gbc
A = A + A.T
L = np.diag(A.sum(1)) - A                                  # graph Laplacian
Va = rng.uniform(-1, 1, N)
# a driven, c held at 0 V (virtual ground), b floating => solve KCL on b
Lbb = L[N:2 * N, N:2 * N]
Vb = np.linalg.solve(Lbb, -L[N:2 * N, :N] @ Va)
Ic = -(L[2 * N:, N:2 * N] @ Vb)                            # current into the c amplifiers
D = np.diag(Gab.sum(0) + Gbc.sum(1))
print("floating-b formula  Ic = Gbc^T D^-1 Gab^T Va :",
      np.allclose(Ic, Gbc.T @ np.linalg.solve(D, Gab.T @ Va)))
print("  b wires sit at weighted average of neighbours:",
      np.allclose(Vb, np.linalg.solve(D, Gab.T @ Va)))

# --- 3. Three-terminal (gated) junctions: c wire sets the a-b conductance ----
# Full lag range needs 2N-1 c wires: k = i - j + (N-1)
a = rng.uniform(0, 1, N); h = rng.uniform(0, 1, 2 * N - 1)  # h_k = g(V_ck)
Ib = np.array([sum(h[i - j + N - 1] * a[i] for i in range(N)) for j in range(N)])
print("gated tri-grid, unit weights == correlation of h with a:",
      np.allclose(Ib, np.correlate(h, a, mode="valid")[::-1]))  # b index runs opposite to lag
W = rng.uniform(0, 1, (N, N))
M = W * np.array([[h[i - j + N - 1] for j in range(N)] for i in range(N)])
print("general case: effective matrix = W (Hadamard) Toeplitz(h); rank",
      np.linalg.matrix_rank(M))
