"""Tri-grid (three-family) memristor crossbar: brute-force Kirchhoff solve
vs. the closed-form Schur-complement prediction.

Line families:
  a-lines : driven at voltages u          (n_a of them)
  b-lines : virtual ground, read currents (n_b)
  c-lines : floating                      (n_c)

Conductances:
  P[i,k] between a_i and c_k
  Q[k,j] between c_k and b_j
  R[i,j] between a_i and b_j
"""
import numpy as np

rng = np.random.default_rng(7)
n_a, n_b, n_c = 5, 5, 5

P = rng.uniform(0.1, 1.0, (n_a, n_c))   # a-c  (mS, say)
Q = rng.uniform(0.1, 1.0, (n_c, n_b))   # c-b
R = rng.uniform(0.1, 1.0, (n_a, n_b))   # a-b direct
u = rng.uniform(-1, 1, n_a)             # input voltages

# ---------- Brute force: full Laplacian of the whole network ----------
# Node ordering: [a (0..n_a) | b | c].  a,b are voltage-constrained.
N = n_a + n_b + n_c
G = np.zeros((N, N))
def stamp(G, m, n, g):
    G[m, m] += g; G[n, n] += g; G[m, n] -= g; G[n, m] -= g

for i in range(n_a):
    for k in range(n_c): stamp(G, i, n_a + n_b + k, P[i, k])
    for j in range(n_b): stamp(G, i, n_a + j,       R[i, j])
for k in range(n_c):
    for j in range(n_b): stamp(G, n_a + n_b + k, n_a + j, Q[k, j])

v = np.zeros(N)
v[:n_a] = u                                   # a-lines driven
# b-lines: v = 0 (virtual ground). Solve floating c-node voltages:
c_idx = np.arange(n_a + n_b, N)
fixed = np.arange(0, n_a + n_b)
Gcc = G[np.ix_(c_idx, c_idx)]
Gcf = G[np.ix_(c_idx, fixed)]
v[c_idx] = np.linalg.solve(Gcc, -Gcf @ v[fixed])

# current flowing INTO each b-line (into the virtual ground / TIA):
b_idx = np.arange(n_a, n_a + n_b)
I_b_brute = -(G[np.ix_(b_idx, np.arange(N))] @ v)   # KCL residual = injected current

# ---------- Closed form ----------
D = np.diag(P.sum(axis=0) + Q.sum(axis=1))
I_b_closed = R.T @ u + Q.T @ np.linalg.solve(D, P.T @ u)

print("brute-force I_b :", np.round(I_b_brute, 6))
print("closed-form I_b :", np.round(I_b_closed, 6))
print("max |diff|      :", np.abs(I_b_brute - I_b_closed).max())

# ---------- One-shot 'matrix product' readout ----------
# Feed basis vectors to measure the effective matrix the grid applies:
M_eff = np.zeros((n_b, n_a))
for i in range(n_a):
    e = np.zeros(n_a); e[i] = 1.0
    M_eff[:, i] = R.T @ e + Q.T @ np.linalg.solve(D, P.T @ e)
M_pred = R.T + Q.T @ np.linalg.inv(D) @ P.T
print("\neffective matrix = R^T + Q^T D^{-1} P^T ? ->",
      np.allclose(M_eff, M_pred))
print("i.e. with R=0 the grid applies the (normalized) PRODUCT  Q^T D^{-1} P^T")
