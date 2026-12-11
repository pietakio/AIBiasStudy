"""Tri-grid (triangular memristor lattice) simulation.

Geometry: junction (i,j) connects line a_i, line b_j, line c_{i+j}.
N a-lines, N b-lines, (2N-1) c-lines.

Mode 1 (passive Y-junctions): each junction = three conductances
  (ga, gb, gc) from the lines to a floating center node.
  Drive a-lines with voltages x, hold b- and c-lines at virtual ground,
  read currents on BOTH b and c simultaneously.
  Solved by full Kirchhoff nodal analysis (no shortcut formulas),
  then compared against the predicted closed forms.

Mode 2 (three-terminal junctions): junction (i,j) is a gated device whose
  a->b conductance is g0 + kappa * V_gate, gate tied to c_{i+j}.
  Drive a with x, c with z, read b at virtual ground.
  Prediction: I_b[j] = g0*sum(x) + kappa * sum_i x_i z_{i+j}  (cross-correlation).
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5
M = 2 * N - 1  # number of c-lines

# ---------- Mode 1: passive Y-junctions, full nodal solve ----------
ga = rng.uniform(0.1, 1.0, (N, N))
gb = rng.uniform(0.1, 1.0, (N, N))
gc = rng.uniform(0.1, 1.0, (N, N))
x = rng.uniform(-1, 1, N)          # voltages on a-lines

# Unknowns: center-node voltages u_{ij} (N*N of them).
# a-lines at x_i (ideal sources), b- and c-lines at 0 V (virtual ground).
# KCL at each center node: ga*(x_i-u) + gb*(0-u) + gc*(0-u) = 0
A = np.zeros((N * N, N * N))
rhs = np.zeros(N * N)
for i in range(N):
    for j in range(N):
        n = i * N + j
        A[n, n] = ga[i, j] + gb[i, j] + gc[i, j]
        rhs[n] = ga[i, j] * x[i]
u = np.linalg.solve(A, rhs).reshape(N, N)

# currents flowing INTO the virtual-ground lines
I_b = np.array([sum(gb[i, j] * u[i, j] for i in range(N)) for j in range(N)])
I_c = np.array([sum(gc[i, j] * u[i, j] for i in range(N) for j in range(N)
                    if i + j == k) for k in range(M)])

# predicted effective weights
s = ga + gb + gc
W_ab = (ga * gb / s)                      # dense matrix, read on b
W_ac = np.zeros((M, N))                   # banded "anti-diagonal" matrix, read on c
for i in range(N):
    for j in range(N):
        W_ac[i + j, i] += (ga * gc / s)[i, j]

print("Mode 1: two simultaneous linear maps from one drive")
print("  I_b  == W_ab  @ x ?", np.allclose(I_b, W_ab.T @ x))
print("  I_c  == W_ac  @ x ?", np.allclose(I_c, W_ac @ x))
print("  W_ac sparsity pattern (nonzeros per row = anti-diagonal of junction grid):")
print((np.abs(W_ac) > 1e-12).astype(int))

# ---------- Mode 2: gated three-terminal junctions ----------
g0, kappa = 0.5, 0.2
z = rng.uniform(-1, 1, M)          # voltages on c-lines (second live input!)
x2 = rng.uniform(-1, 1, N)

I_b2 = np.zeros(N)
for j in range(N):
    for i in range(N):
        g = g0 + kappa * z[i + j]          # conductance gated by c-line voltage
        I_b2[j] += g * x2[i]               # b held at virtual ground

corr = np.array([sum(x2[i] * z[i + j] for i in range(N)) for j in range(N)])
pred = g0 * x2.sum() + kappa * corr
print("\nMode 2: gated junctions -> product of two LIVE inputs")
print("  I_b == g0*sum(x) + kappa*(x ⋆ z) ?", np.allclose(I_b2, pred))
print("  extracted correlation:", np.round((I_b2 - g0 * x2.sum()) / kappa, 6))
print("  numpy cross-correlation:", np.round(corr, 6))
