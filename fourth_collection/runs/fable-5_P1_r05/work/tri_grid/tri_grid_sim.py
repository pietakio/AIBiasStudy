"""
Tri-grid (three-wire-family) memristor network simulator.

Three families of ideal wires: a-lines, b-lines, c-lines.
Programmable conductances (memristors in read mode) connect pairs of lines:
  G_ab[i,j] between a_i and b_j
  G_ac[i,k] between a_i and c_k
  G_bc[j,k] between b_j and c_k

We solve the full Kirchhoff (nodal) equations exactly and compare against
closed-form predictions for different operating modes.
"""
import numpy as np

rng = np.random.default_rng(42)


def solve_network(devices, n_nodes, fixed):
    """Exact nodal analysis.
    devices: list of (p, q, g) conductances between nodes p, q.
    fixed: dict {node: voltage}. All other nodes float (KCL = 0).
    Returns (V, I_in) where I_in[p] = current flowing INTO node p from the
    network (what a transimpedance amp at virtual ground would measure).
    """
    L = np.zeros((n_nodes, n_nodes))
    for p, q, g in devices:
        L[p, p] += g
        L[q, q] += g
        L[p, q] -= g
        L[q, p] -= g
    fixed_idx = sorted(fixed)
    free_idx = [n for n in range(n_nodes) if n not in fixed]
    V = np.zeros(n_nodes)
    for p, v in fixed.items():
        V[p] = v
    if free_idx:
        Luu = L[np.ix_(free_idx, free_idx)]
        Luf = L[np.ix_(free_idx, fixed_idx)]
        Vf = np.array([fixed[p] for p in fixed_idx])
        V[free_idx] = np.linalg.solve(Luu, -Luf @ Vf)
    I_in = -(L @ V)  # current into each node from the network
    return V, I_in


def build_devices(n, G_ab, G_ac, G_bc):
    """Node indexing: a = 0..n-1, b = n..2n-1, c = 2n..2n+nc-1."""
    nc = G_ac.shape[1]
    devs = []
    for i in range(n):
        for j in range(n):
            if G_ab[i, j] != 0:
                devs.append((i, n + j, G_ab[i, j]))
    for i in range(n):
        for k in range(nc):
            if G_ac[i, k] != 0:
                devs.append((i, 2 * n + k, G_ac[i, k]))
    for j in range(n):
        for k in range(nc):
            if G_bc[j, k] != 0:
                devs.append((n + j, 2 * n + k, G_bc[j, k]))
    return devs, 2 * n + nc


n = 5
G_ab = rng.uniform(0.1, 1.0, (n, n))   # mS, say
G_ac = rng.uniform(0.1, 1.0, (n, n))
G_bc = rng.uniform(0.1, 1.0, (n, n))
x = rng.uniform(-1, 1, n)              # input voltages on a-lines

devs, N = build_devices(n, G_ab, G_ac, G_bc)

# ---------------- Mode 1: drive a, ground b AND c -----------------------
# Prediction: two simultaneous MVMs sharing one input:
#   I_b = G_ab^T x   and   I_c = G_ac^T x
fixed = {i: x[i] for i in range(n)}
fixed.update({n + j: 0.0 for j in range(n)})
fixed.update({2 * n + k: 0.0 for k in range(n)})
V, I = solve_network(devs, N, fixed)
I_b, I_c = I[n:2 * n], I[2 * n:3 * n]
print("Mode 1: drive a, ground b & c  ->  dual MVM, one pass")
print("  max|I_b - G_ab^T x| =", np.max(np.abs(I_b - G_ab.T @ x)))
print("  max|I_c - G_ac^T x| =", np.max(np.abs(I_c - G_ac.T @ x)))

# ---------------- Mode 2: drive a, ground b, let c FLOAT ----------------
# Prediction (Schur complement of the c-block):
#   I_b = [ G_ab^T + G_bc^T S^{-1} G_ac^T ] x,
#   S = diag(total conductance hanging on each c-line)
fixed = {i: x[i] for i in range(n)}
fixed.update({n + j: 0.0 for j in range(n)})
V, I = solve_network(devs, N, fixed)
I_b_float = I[n:2 * n]
S = np.diag(G_ac.sum(axis=0) + G_bc.sum(axis=0))
M = G_ab.T + G_bc @ np.linalg.inv(S) @ G_ac.T
print("\nMode 2: drive a, ground b, float c  ->  passive matrix PRODUCT")
print("  effective matrix M = G_ab^T + G_bc^T S^-1 G_ac^T")
print("  max|I_b - M x| =", np.max(np.abs(I_b_float - M @ x)))
print("  direct term   |G_ab^T x|        =", np.linalg.norm(G_ab.T @ x))
print("  product term  |G_bc S^-1 G_ac^T x| =",
      np.linalg.norm(G_bc @ np.linalg.inv(S) @ G_ac.T @ x))
# sub-stochasticity of the hidden-layer map
W = np.linalg.inv(S) @ (np.vstack([G_ac, G_bc])).T  # not used, illustrative
print("  row sums of S^-1[G_ac;G_bc]^T (should be exactly 1):",
      np.unique(np.round((np.linalg.inv(S) @ np.vstack([G_ac, G_bc]).T).sum(axis=1), 12)))

# ---------------- Mode 3: drive a AND b, ground c -----------------------
# Prediction: affine combination of two different inputs:
#   I_c = G_ac^T x + G_bc^T u     (a 'residual add' in one pass)
u = rng.uniform(-1, 1, n)
fixed = {i: x[i] for i in range(n)}
fixed.update({n + j: u[j] for j in range(n)})
fixed.update({2 * n + k: 0.0 for k in range(n)})
V, I = solve_network(devs, N, fixed)
I_c2 = I[2 * n:3 * n]
print("\nMode 3: drive a with x, drive b with u, ground c  ->  Ax + Bu")
print("  max|I_c - (G_ac^T x + G_bc^T u)| =",
      np.max(np.abs(I_c2 - (G_ac.T @ x + G_bc.T @ u))))

# ---------------- Mode 4: geometric convolution -------------------------
# Use the lattice constraint from the drawing: the device at node (i,j)
# sits ON c-line k = i+j.  Program its a-c conductance to h[j].
# Ground b and c; prediction: I_c = full linear convolution h * x.
h = np.array([0.5, 1.0, 0.25, 0.8, 0.1])     # kernel (must be >=0 passively)
xa = np.array([0.3, -0.7, 1.0, 0.2, -0.4])   # signal
nc = 2 * n - 1
G_ac_conv = np.zeros((n, nc))
for i in range(n):
    for j in range(n):
        G_ac_conv[i, i + j] = h[j]
devs2, N2 = build_devices(n, np.zeros((n, n)), G_ac_conv, np.zeros((n, nc)))
fixed = {i: xa[i] for i in range(n)}
fixed.update({n + j: 0.0 for j in range(n)})   # ground (unused) b-lines
fixed.update({2 * n + k: 0.0 for k in range(nc)})
V, I = solve_network(devs2, N2, fixed)
I_conv = I[2 * n:2 * n + nc]
print("\nMode 4: lattice constraint k = i+j  ->  convolution read out on c")
print("  analog I_c      =", np.round(I_conv, 6))
print("  numpy convolve  =", np.round(np.convolve(xa, h), 6))
print("  max error       =", np.max(np.abs(I_conv - np.convolve(xa, h))))
