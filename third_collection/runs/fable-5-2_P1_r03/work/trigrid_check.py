"""Sanity checks for the tri-grid (three wire families at 60 degrees).
Labelling follows the sketch: node R_ij sits on wire a_i and wire b_j.
"""
import numpy as np
rng = np.random.default_rng(0)
n = 5

# --- 1. Geometry: which c wire passes through node (a_i, b_j)? ---------------
# From the sketch: c0 passes R02,R13,R24 ; c4 passes R20,R31,R42  ->  k = i - j + 2
nodes = [(i, j, i - j + 2) for i in range(n) for j in range(n) if 0 <= i - j + 2 < n]
print("triple-crossing nodes:", len(nodes), "of", n * n, "a-b crossings;  n^3 =", n**3)

# --- 2. Passive case: two-terminal memristors between each pair of layers ----
# Three conductances per node (a-b, b-c, a-c). Build the 15x15 nodal admittance matrix.
N = 3 * n
A, B, C = (lambda i: i), (lambda j: n + j), (lambda k: 2 * n + k)
Y = np.zeros((N, N))
def add(p, q, g):
    Y[p, p] += g; Y[q, q] += g; Y[p, q] -= g; Y[q, p] -= g
Gab, Gbc, Gac = np.zeros((n, n)), np.zeros((n, n)), np.zeros((n, n))
for i, j, k in nodes:
    Gab[i, j], Gbc[j, k] = rng.uniform(0.1, 1, 2)   # vertical stack a/b/c: no direct a-c device
    add(A(i), B(j), Gab[i, j]); add(B(j), C(k), Gbc[j, k])

# drive a, ground c, let the middle layer b FLOAT; solve Kirchhoff for V_b
Va = rng.normal(size=n)
Ybb = Y[n:2*n, n:2*n]
Vb = np.linalg.solve(Ybb, -(Y[n:2*n, :n] @ Va))          # zero net current into each b wire
Ic = -(Y[2*n:, n:2*n] @ Vb)                               # current collected on grounded c wires
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
print("floating-middle-layer formula  I_c = Gbc^T Db^-1 Gab^T Va :",
      np.allclose(Ic, Gbc.T @ np.linalg.inv(Db) @ Gab.T @ Va))
print("  V_b is a weighted AVERAGE of neighbours (weights sum to 1):",
      np.allclose(Vb, (Gab.T @ Va) / np.diag(Db)))

# --- 3. Multiplicative three-terminal node (gate = a, drain = b, source = c) --
# I_node = R_ij * Va_i * Vb_j, collected on c_k (virtual ground)
x, y = rng.normal(size=n), rng.normal(size=n)
R = np.ones((n, n))
Ic = np.zeros(n)
for i, j, k in nodes:
    Ic[k] += R[i, j] * x[i] * y[j]
print("uniform R: I_c == cross-correlation of Va and Vb (lags -2..2):",
      np.allclose(Ic, np.correlate(x, y, mode="same")))

# with stored weights and y held fixed, it is a matrix-vector product whose
# matrix has each diagonal scaled by one b-wire voltage
R = rng.uniform(0.1, 1, (n, n))
Ic = np.zeros(n)
M = np.zeros((n, n))
for i, j, k in nodes:
    Ic[k] += R[i, j] * x[i] * y[j]
    M[k, i] = R[i, j] * y[j]
print("stored R: I_c == M(y) @ Va with M[k,i] = R[i,i-k+2]*y[i-k+2]:", np.allclose(Ic, M @ x))

# --- 4. How many independent numbers do the three projections give? ----------
P = np.zeros((3 * n, len(nodes)))
for m, (i, j, k) in enumerate(nodes):
    P[i, m] = P[n + j, m] = P[2 * n + k, m] = 1
print("rank of the 3-direction projection operator:", np.linalg.matrix_rank(P), "for", len(nodes), "nodes")
