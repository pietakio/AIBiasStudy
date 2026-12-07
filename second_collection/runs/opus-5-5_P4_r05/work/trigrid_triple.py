"""
Tri-grid, 'triple-point' version: triangular lattice in axial coords.
Family A lines: u = i, family B lines: v = j, family C lines: u + v = m.
Every lattice vertex (i, j) sits on exactly one line of each family, so the
vertices are N^2 points, not N^3: the C index is forced to m = i + j.

If each vertex holds a 3-terminal *gated* device (memtransistor/ECRAM-like),
idealised as I = w_ij * x_i * y_j flowing onto the C line, then
    out_m = sum_{i+j=m} w_ij x_i y_j
-> with w = 1 this is exactly discrete convolution (polynomial multiplication).
Rotating roles (drive A & C, read B) gives cross-correlation instead.
"""
import numpy as np

rng = np.random.default_rng(1)
N = 6
x = rng.normal(size=N); y = rng.normal(size=N)

def trigrid_AB_to_C(w, x, y):
    out = np.zeros(2 * N - 1)
    for i in range(N):
        for j in range(N):
            out[i + j] += w[i, j] * x[i] * y[j]
    return out

def trigrid_AC_to_B(w, x, z):
    # vertex (i, j) lies on C line m = i + j; read B line j
    out = np.zeros(N)
    for i in range(N):
        for j in range(N):
            out[j] += w[i, j] * x[i] * z[i + j]
    return out

w1 = np.ones((N, N))
print("uniform weights == np.convolve:",
      np.allclose(trigrid_AB_to_C(w1, x, y), np.convolve(x, y)))

z = rng.normal(size=2 * N - 1)
corr = np.array([sum(x[i] * z[i + j] for i in range(N)) for j in range(N)])
print("rotated roles == cross-correlation:", np.allclose(trigrid_AC_to_B(w1, x, z), corr))

# gradient identity: for L = <z, conv_w(x,y)>, dL/dy is exactly the rotated read-out
w = rng.uniform(0.5, 1.5, (N, N))
def L(yv): return z @ trigrid_AB_to_C(w, x, yv)
eps = 1e-6
num_grad = np.array([(L(y + eps * e) - L(y - eps * e)) / (2 * eps) for e in np.eye(N)])
print("rotated read-out == backprop gradient wrt y:",
      np.allclose(num_grad, trigrid_AC_to_B(w, x, z)))
print("\ndevice count: N^2 =", N * N, " vs general 3-tensor N^3 =", N ** 3)
