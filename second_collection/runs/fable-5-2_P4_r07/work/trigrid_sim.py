"""
Tri-grid memristor network: what does a three-family wire grid compute?

Three wire families A, B, C (N wires each). Two-terminal conductances sit at
pairwise crossings: G_AB[i,j], G_BC[j,k], G_AC[i,k].

Checks:
  1. Full nodal solve vs closed form when B floats (Kron reduction):
       I_C = (G_BC^T D^-1 G_AB^T + G_AC^T) V_A
  2. Maximum principle: floating voltages stay inside the range of driven ones.
  3. Reciprocity: the reduced admittance between driven sets is symmetric.
  4. Floating B and C: the network solves a linear system (true matrix inverse).
  5. Concurrent geometry (i + j + k = const): with a multiplying three-terminal
     device at each triple point, the C wires read out a weighted convolution.
"""
import numpy as np

rng = np.random.default_rng(7)
N = 6
G_AB = rng.uniform(0.1, 1.0, (N, N))
G_BC = rng.uniform(0.1, 1.0, (N, N))
G_AC = rng.uniform(0.1, 1.0, (N, N))


def laplacian(G_AB, G_BC, G_AC):
    n = G_AB.shape[0]
    W = np.zeros((3 * n, 3 * n))
    A, B, C = slice(0, n), slice(n, 2 * n), slice(2 * n, 3 * n)
    W[A, B] = G_AB
    W[B, C] = G_BC
    W[A, C] = G_AC
    W = W + W.T
    return np.diag(W.sum(1)) - W, (A, B, C)


def solve(L, fixed, v_fixed):
    """Fix voltages on `fixed` nodes, float the rest, return all voltages and
    the currents injected by the sources at every node."""
    n = L.shape[0]
    free = np.setdiff1d(np.arange(n), fixed)
    v = np.zeros(n)
    v[fixed] = v_fixed
    v[free] = np.linalg.solve(L[np.ix_(free, free)],
                              -L[np.ix_(free, fixed)] @ v_fixed)
    return v, L @ v


L, (A, B, C) = laplacian(G_AB, G_BC, G_AC)
idx = np.arange(3 * N)
V_A = rng.uniform(-1, 1, N)

# 1. drive A, ground C, float B
fixed = np.concatenate([idx[A], idx[C]])
v, i_inj = solve(L, fixed, np.concatenate([V_A, np.zeros(N)]))
I_C_sim = -i_inj[C]                      # current flowing out into the grounds
D = G_AB.sum(0) + G_BC.sum(1)            # total conductance on each B wire
I_C_formula = (G_BC.T @ np.diag(1 / D) @ G_AB.T + G_AC.T) @ V_A
print("1. floating-B closed form matches nodal solve:",
      np.allclose(I_C_sim, I_C_formula))

# 2. maximum principle
print("2. B voltages within [min, max] of driven voltages:",
      v[B].min() >= min(V_A.min(), 0) and v[B].max() <= max(V_A.max(), 0))
P = np.diag(1 / D) @ G_AB.T
print("   rows of D^-1 G_AB^T sum to <= 1 (sub-stochastic):",
      np.all(P.sum(1) <= 1), " max row sum = %.3f" % P.sum(1).max())

# 3. reciprocity of the reduced network (A and C as ports, B eliminated)
keep = np.concatenate([idx[A], idx[C]])
Lkk = L[np.ix_(keep, keep)]
Lkb = L[np.ix_(keep, idx[B])]
Y = Lkk - Lkb @ np.linalg.inv(L[B, B]) @ Lkb.T
print("3. reduced admittance symmetric (reciprocal):", np.allclose(Y, Y.T))

# 4. drive A only, ground one C wire as reference, float everything else,
#    and inject currents into the floating C wires -> linear solve
ref = idx[C][-1]
fixed = np.concatenate([idx[A], [ref]])
free = np.setdiff1d(idx, fixed)
J = np.zeros(3 * N)
J[idx[C][:-1]] = rng.uniform(-1, 1, N - 1)       # injected currents
v_free = np.linalg.solve(L[np.ix_(free, free)], J[free])  # A grounded here
M = L[np.ix_(free, free)]
offdiag_BB = M[:N, :N] - np.diag(np.diag(M[:N, :N]))
print("4. floating block is non-diagonal (a real inverse is being computed):",
      not np.allclose(M, np.diag(np.diag(M))),
      "| cond = %.1f" % np.linalg.cond(M))

# 5. concurrent geometry: wires a_i, b_j, c_k meet when i + j = k.
#    Suppose each triple point holds a three-terminal multiplier with weight
#    w[i,j] delivering current w[i,j] * x_i * y_j onto wire c_{i+j}.
x = rng.uniform(-1, 1, N)
y = rng.uniform(-1, 1, N)
w = np.ones((N, N))
z = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        z[i + j] += w[i, j] * x[i] * y[j]
print("5. uniform weights -> C wires carry the convolution x*y:",
      np.allclose(z, np.convolve(x, y)))
print("   number of triple points: %d, number of C wires: %d, "
      "free weights: %d (not N^3 = %d)" % (N * N, 2 * N - 1, N * N, N ** 3))
