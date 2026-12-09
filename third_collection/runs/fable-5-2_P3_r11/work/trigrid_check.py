"""Sanity checks for the tri-grid (three line families a, b, c on a triangular lattice).
Idealised: zero wire resistance, ideal devices."""
import numpy as np
rng = np.random.default_rng(0)
N, K = 5, 6            # 5 lines per family; triple points satisfy i + j + k = K

# --- 1. Geometry / counting -------------------------------------------------
triple = [(i, j, K - i - j) for i in range(N) for j in range(N) if 0 <= K - i - j < N]
print("triple points:", len(triple), "| a-b crossings with no c line:", N*N - len(triple))
print("pairwise crossings total:", 3*N*N, "| held at triple points:", 3*len(triple))

# --- 2. Two-terminal memristors on every pairwise crossing (linear case) ----
Gab, Gbc, Gca = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))   # Gxy[x_index, y_index]
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gca.T], [Gab.T, Z, Gbc], [Gca, Gbc.T, Z]])   # tripartite adjacency
Y = np.diag(A.sum(1)) - A                                            # I = Y V  (3N-port)
print("\nY symmetric:", np.allclose(Y, Y.T), "| rows sum to 0:", np.allclose(Y.sum(1), 0))

# mode A: drive a, hold b and c at virtual ground -> two mat-vecs from one input
Va = rng.normal(size=N)
I = Y @ np.concatenate([Va, np.zeros(2*N)])
print("fan-out  I_b = -Gab^T Va:", np.allclose(I[N:2*N], -Gab.T @ Va),
      "| I_c = -Gca Va:", np.allclose(I[2*N:], -Gca @ Va))

# mode B: drive a, ground c, let b FLOAT -> solve full network, compare to formula
a, b, c = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)
Vb = np.linalg.solve(Y[b, b], -Y[b, a] @ Va)            # KCL on floating b lines
Ic_sim = Y[c, a] @ Va + Y[c, b] @ Vb
Db = np.diag(Y[b, b])
Geff = Gca + Gbc.T @ np.diag(1/Db) @ Gab.T               # direct path + path through b
print("float-b  I_c = -(Gca + Gbc^T Db^-1 Gab^T) Va:", np.allclose(Ic_sim, -Geff @ Va))

# --- 3. Three-terminal device at each triple point (conductance set by c) ----
# device (i,j): a_i -> b_j conductance = g_ij * s_k, with k = K - i - j
s = rng.normal(size=N)          # live signal on the c lines (gate)
Va = rng.normal(size=N)         # live signal on the a lines
g = np.ones((N, N))             # uniform stored weights
Ib = np.zeros(N)
for i, j, k in triple:
    Ib[j] += g[i, j] * s[k] * Va[i]
print("\ngated    I_b (read j=4..0) == np.convolve(s, Va, 'same'):",
      np.allclose(Ib[::-1], np.convolve(s, Va, 'same')))
