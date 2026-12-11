"""Sanity checks for the tri-grid (three wire families at 60 deg) analysis.
Indexing follows the sketch: a_i (red), b_j (yellow, horizontal), c_k (green)."""
import numpy as np
from itertools import product
rng = np.random.default_rng(0)
N = 5; s3 = np.sqrt(3)

# --- 1. Geometry: which a-b crossings are also on a c line? -----------------
# b_j: y = j ; a_i: slope -sqrt3 ; c_k: slope +sqrt3 ; unit pitch.
pts = {}
for i, j in product(range(N), repeat=2):
    # lattice vectors: step in i along b-line = (2/s3, 0); step in j along a-line = (-1/s3, 1)
    # a_i slopes down-right, so going up one b-line moves left by 1/s3 ... but the sketch
    # has R_{i,j+1} up-LEFT of R_{i,j}: consistent.
    p = np.array([i*2/s3 - j/s3, j])
    pts[(i, j)] = p
triple = {}
for (i, j), p in pts.items():
    # c lines: slope +sqrt3 through R_{i,i} family; c_k passes through R_{k-2+j, j}
    k = (p[0] - p[1]/s3) * s3/2 + 2          # continuous c coordinate
    if abs(k - round(k)) < 1e-9 and 0 <= round(k) < N:
        triple[(i, j)] = int(round(k))
print("a-b crossings:", len(pts), " triple points:", len(triple))
print("k == i-j+2 at every triple point:", all(k == i-j+2 for (i, j), k in triple.items()))
print("a-b only (no c line):", sorted(set(pts) - set(triple)))
for n in (5, 9, 33, 129):
    cnt = sum(1 for i, j in product(range(n), repeat=2) if abs(i-j) <= (n-1)//2)
    print(f"  N={n}: triple points {cnt}, (3N^2+1)/4 = {(3*n*n+1)//4}, 2-layer crossbar N^2 = {n*n}")

# --- 2. Linear two-terminal devices: tripartite Laplacian, Kron reduction ---
def lap(Gab, Gbc, Gca):
    Z = np.zeros((N, N))
    A = np.block([[Z, Gab, Gca.T], [Gab.T, Z, Gbc], [Gca, Gbc.T, Z]])
    return np.diag(A.sum(1)) - A
mask = np.array([[abs(i-j) <= 2 for j in range(N)] for i in range(N)], float)
Gab, Gbc, Gca = (rng.uniform(.1, 1, (N, N)) for _ in range(3))
Gab *= mask                                     # hexagonal support for a-b
L = lap(Gab, Gbc*0+Gbc, Gca)
V1, V2 = rng.normal(size=3*N), rng.normal(size=3*N)
print("\nlinear case: I(V1+V2) == I(V1)+I(V2):", np.allclose(L@(V1+V2), L@V1 + L@V2),
      "| L symmetric:", np.allclose(L, L.T), "| KCL (sum I = 0):", np.isclose((L@V1).sum(), 0))
# float the b layer, drive a, ground c, read c currents (a-c devices absent)
L2 = lap(Gab, Gbc, Gca*0)
a, b, c = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)
Va = rng.normal(size=N)
Vb = np.linalg.solve(L2[b, b], -L2[b, a]@Va)
Ic = -(L2[c, b]@Vb)                              # current flowing into grounded c lines
D = np.diag(Gab.sum(0) + Gbc.sum(1))
print("floating-b layer gives G_bc^T D^-1 G_ab^T Va:", np.allclose(Ic, Gbc.T@np.linalg.inv(D)@Gab.T@Va))

# --- 3. Three-terminal multiplicative node: diagonal read-out ---------------
x, y = rng.normal(size=N), rng.normal(size=N)
W = np.ones((N, N))
z = np.zeros(N)
for (i, j), k in triple.items():
    z[k] += W[i, j]*x[i]*y[j]
print("\nunit-weight tri-grid, c-line currents == cross-correlation of x and y (lags -2..2):",
      np.allclose(z, np.correlate(x, y, 'full')[N-1-2:N-1+3]))
# periodic wiring (c lines wrapped): every a-b crossing becomes a triple point
zc = np.zeros(N)
for i, j in product(range(N), repeat=2):
    zc[(i-j) % N] += x[i]*y[j]
print("wrapped tri-grid == circular correlation (FFT):",
      np.allclose(zc, np.fft.ifft(np.fft.fft(x)*np.conj(np.fft.fft(y))).real))
# gate on one c line only -> conducting a-b subgraph is a matching (no sneak paths)
for k in range(N):
    M = np.array([[1.0 if triple.get((i, j)) == k else 0 for j in range(N)] for i in range(N)])
    assert M.sum(0).max() <= 1 and M.sum(1).max() <= 1
print("single active c line -> a-b conduction graph is a partial permutation (matching): True")
# two distinct nodes share at most one line
ok = all(sum([p[0] == q[0], p[1] == q[1], triple[p] == triple[q]]) <= 1
         for p in triple for q in triple if p != q)
print("any two distinct nodes share at most one wire:", ok)

# --- 4. Degrees of freedom of a linear 3-terminal node ----------------------
# conductance matrices with zero row and column sums: dim (n-1)^2; symmetric: n(n-1)/2
for n in (2, 3):
    rows = []
    for r in range(n):
        m = np.zeros((n, n)); m[r, :] = 1; rows.append(m.ravel())
        m = np.zeros((n, n)); m[:, r] = 1; rows.append(m.ravel())
    dim = n*n - np.linalg.matrix_rank(np.array(rows))
    print(f"n={n}-terminal linear element: {dim} parameters, {n*(n-1)//2} reciprocal, {dim - n*(n-1)//2} non-reciprocal")
