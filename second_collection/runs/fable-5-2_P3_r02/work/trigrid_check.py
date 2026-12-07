"""Sanity checks for the tri-grid (three wire families A, B, C) idea.

Model: N wires per family, a two-terminal conductance at every A-B, B-C and A-C
crossing (a tripartite resistor network). Wires are treated as ideal (no line
resistance).
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
G_ab = rng.uniform(0.1, 1.0, (N, N))   # A_i -- B_j
G_bc = rng.uniform(0.1, 1.0, (N, N))   # B_j -- C_k
G_ac = rng.uniform(0.1, 1.0, (N, N))   # A_i -- C_k

# Full nodal (Laplacian) matrix, node order [A, B, C]
Z = np.zeros((N, N))
W = np.block([[Z, G_ab, G_ac], [G_ab.T, Z, G_bc], [G_ac.T, G_bc.T, Z]])
L = np.diag(W.sum(1)) - W
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
v_a = rng.uniform(-1, 1, N)

# ---- Mode 1: drive A, hold C at virtual ground, let B float ----------------
# Brute force: solve Kirchhoff's current law on the floating B wires.
v_b = np.linalg.solve(L[B, B], -L[B, A] @ v_a)          # C is at 0 V
i_c = G_ac.T @ v_a + G_bc.T @ v_b                        # current into C wires
# Closed form: direct path + path through a normalised hidden layer.
D_b = np.diag(G_ab.sum(0) + G_bc.sum(1))
M_eff = G_ac.T + G_bc.T @ np.linalg.inv(D_b) @ G_ab.T
print("Mode 1  max |brute - closed form| :", np.abs(i_c - M_eff @ v_a).max())

# ---- Mode 2: drive A, let BOTH B and C float, read voltages ----------------
F = slice(N, 3 * N)
v_f = np.linalg.solve(L[F, F], -L[F, A] @ v_a)
P = np.linalg.solve(L[F, F], -L[F, A])                   # v_float = P v_a
print("Mode 2  P entries >= 0            :", bool((P >= 0).all()))
print("Mode 2  rows of P sum to 1        :", np.allclose(P.sum(1), 1))
# Is the B<->C coupling doing real work?  Compare with dropping G_bc.
W0 = W.copy(); W0[B, C] = 0; W0[C, B] = 0
L0 = np.diag(W0.sum(1)) - W0
P0 = np.linalg.solve(L0[F, F], -L0[F, A])
print("Mode 2  change in P from B-C links :", np.abs(P - P0).max())
print("Mode 2  off-diagonal block of L_FF nonzero ->",
      "a genuine coupled linear solve" if np.abs(L[B, C]).max() > 0 else "trivial")

# ---- Triple-point geometry: which (i, j, k) actually meet? -----------------
# Family A: y = i*h ; B: lines at 60 deg ; C: lines at 120 deg, all through
# the points of a triangular lattice p = m*e1 + n*e2.
e1 = np.array([1.0, 0.0]); e2 = np.array([0.5, np.sqrt(3) / 2])
triples = set()
for m in range(-6, 7):
    for n in range(-6, 7):
        i = n            # horizontal line index (constant n)
        j = m            # 60-degree line index (constant m)
        k = -(m + n)     # 120-degree line index (constant m + n)
        triples.add((i, j, k))
print("Triple points: all satisfy i + j + k = 0 :",
      all(sum(t) == 0 for t in triples))

# ---- Gated (three-terminal) devices on that lattice -> convolution ---------
# If the C wire is the output and the device at (i, j) passes current
# proportional to x_i * y_j (multiplying element), then wire k collects
# sum_{i+j=k} x_i y_j : polynomial multiplication / convolution, by geometry.
x = rng.integers(-3, 4, 4); y = rng.integers(-3, 4, 4)
out = np.zeros(len(x) + len(y) - 1)
for i, xi in enumerate(x):
    for j, yj in enumerate(y):
        out[i + j] += xi * yj          # the wire with index i + j sums it
print("Gated tri-grid == np.convolve      :", np.allclose(out, np.convolve(x, y)))
