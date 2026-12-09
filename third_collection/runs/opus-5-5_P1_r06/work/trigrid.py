"""Tri-grid (triangular-lattice) crossbar: enumerate the triple points and test what
a bilinear cell array computes. Indexing follows the sketch: R_ij = a_i x b_j,
and the green c-line through that point is k = i - j + 2 (c0 hits R02, c4 hits R20)."""
import numpy as np
N = 5
verts = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print(f"{len(verts)} triple points (of {N*N} a-b crossings)")
print("a-b crossings with NO c-line:", [(i, j) for i in range(N) for j in range(N)
                                        if not 0 <= i - j + 2 < N])

rng = np.random.default_rng(0)
x, y = rng.normal(size=N), rng.normal(size=N)

# Bilinear cell (e.g. transistor in triode: I ~ W * V_gate * V_drain), uniform weights W=1.
# Orientation 1: inputs on b and c, output summed on a-lines  (j + k = i + 2)
out_a = np.zeros(N)
for i, j, k in verts: out_a[i] += x[j] * y[k]
print("\nout on a  :", out_a.round(4))
print("np.convolve(x,y,'same'):", np.convolve(x, y, 'same').round(4))

# Orientation 2: inputs on a and b, output on c-lines  (i - j = k - 2)
out_c = np.zeros(N)
for i, j, k in verts: out_c[k] += x[i] * y[j]
print("\nout on c  :", out_c.round(4))
print("np.correlate(x,y,'same'):", np.correlate(x, y, 'same').round(4))

# Orientation 3: inputs on a and c, output on b-lines  (j = i - k + 2)
out_b = np.zeros(N)
for i, j, k in verts: out_b[j] += x[i] * y[k]
print("\nout on b  :", out_b.round(4))
print("np.correlate(x,y,'same'):", np.correlate(x, y, 'same').round(4))
