"""
Numerical checks for a three-family ("tri-grid") crosspoint array.

Wires are equipotential nodes; devices at crossings are edges.
Family A index i, family B index j, family C index k.
Concurrent triangular lattice (A,B spanning a parallelogram): C wire k passes
through every (i,j) with i+j=k  -> C wires are the anti-diagonals of the A-B array.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
K = 2 * N - 1  # number of C wires in a parallelogram patch

# ---------------------------------------------------------------
# Check 1: passive linear devices -> output is linear in inputs.
# Each vertex (i,j) holds a star (Y) junction: conductances ga,gb,gc
# from wires a_i, b_j, c_{i+j} to an internal floating node.
# Drive A with x, B with z, hold C at virtual ground; read C currents.
# ---------------------------------------------------------------
ga, gb, gc = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))

def passive_output(x, z):
    y = np.zeros(K)
    for i in range(N):
        for j in range(N):
            s = ga[i, j] + gb[i, j] + gc[i, j]
            v_node = (ga[i, j] * x[i] + gb[i, j] * z[j]) / s  # C at 0 V
            y[i + j] += gc[i, j] * v_node
    return y

x1, z1, x2, z2 = (rng.normal(size=N) for _ in range(4))
a, b = 1.7, -0.4
lhs = passive_output(a * x1 + b * x2, a * z1 + b * z2)
rhs = a * passive_output(x1, z1) + b * passive_output(x2, z2)
print("Check 1  passive tri-grid superposition error:", np.max(np.abs(lhs - rhs)))

# Equivalent delta (Y->Delta): G_xy = gx*gy/sum  -> same as two crossbars A->C, B->C
GAC = np.zeros((K, N)); GBC = np.zeros((K, N))
for i in range(N):
    for j in range(N):
        s = ga[i, j] + gb[i, j] + gc[i, j]
        GAC[i + j, i] += ga[i, j] * gc[i, j] / s
        GBC[i + j, j] += gb[i, j] * gc[i, j] / s
print("         equals  y = G_AC x + G_BC z  (error):",
      np.max(np.abs(passive_output(x1, z1) - (GAC @ x1 + GBC @ z1))))

# ---------------------------------------------------------------
# Check 2: multiplicative junction (e.g. gated / memtransistor-like cell)
# current into c_{i+j} = w_ij * x_i * z_j  (w_ij stored, x,z both runtime).
# With w = 1 this is exactly linear convolution of the two runtime vectors.
# ---------------------------------------------------------------
def multiplicative_output(x, z, w):
    y = np.zeros(K)
    for i in range(N):
        for j in range(N):
            y[i + j] += w[i, j] * x[i] * z[j]
    return y

w1 = np.ones((N, N))
print("Check 2  multiplicative tri-grid vs np.convolve error:",
      np.max(np.abs(multiplicative_output(x1, z1, w1) - np.convolve(x1, z1))))

# Superposition fails (bilinear, not linear):
lhs = multiplicative_output(x1 + x2, z1 + z2, w1)
rhs = multiplicative_output(x1, z1, w1) + multiplicative_output(x2, z2, w1)
print("         superposition violated (expected, bilinear):",
      np.max(np.abs(lhs - rhs)) > 1e-9)

# Stored-tensor content: T[k,i,j] = w_ij * delta(k, i+j): N^2 free entries of K*N*N
print(f"         stored tensor: {N*N} free entries vs {K*N*N} for a dense K x N x N tensor")
