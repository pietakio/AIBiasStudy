"""Sanity checks for the tri-grid (three wire families a, b, c at 60 degrees).

1. Geometry: which (i, j, k) wire triples meet at a point?
2. Linear two-terminal devices: is the network still 'just a matrix'?
   Floating middle layer -> Schur complement (normalised matrix product).
3. Three-terminal multiplicative devices at triple points -> convolution.
"""
import itertools
import numpy as np

rng = np.random.default_rng(0)
N = 5

# ---------- 1. geometry ----------
# Lines: family a: x.u_a = i - c, family b: x.u_b = j - c, family c: x.u_c = k - c,
# with unit normals at 120 degrees so u_a + u_b + u_c = 0  (c = centre index).
ang = np.deg2rad([0, 120, 240])
U = np.stack([np.cos(ang), np.sin(ang)], axis=1)
ctr = (N - 1) / 2


def crossing(u1, d1, u2, d2):
    return np.linalg.solve(np.stack([u1, u2]), np.array([d1, d2]))


triples = []
for i, j in itertools.product(range(N), repeat=2):
    p = crossing(U[0], i - ctr, U[1], j - ctr)
    kk = p @ U[2] + ctr  # which c-line (if any) passes through this a-b crossing
    if abs(kk - round(kk)) < 1e-9 and 0 <= round(kk) < N:
        triples.append((i, j, int(round(kk))))

sums = {i + j + k for i, j, k in triples}
print("1. GEOMETRY")
print(f"   a-b crossings: {N*N},  of which triple points: {len(triples)}")
print(f"   formula (3N^2+1)/4 = {(3*N*N+1)//4}")
print(f"   i+j+k over all triple points: {sums}  (single value => k = s - i - j)")
print(f"   pairwise-only crossings: {3*(N*N-len(triples))},  total distinct junctions: "
      f"{len(triples) + 3*(N*N-len(triples))}")
s = sums.pop()

# ---------- 2. linear two-terminal devices ----------
Gab, Gbc, Gac = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))


def laplacian(Gab, Gbc, Gac):
    n = 3 * N
    W = np.zeros((n, n))
    W[:N, N:2*N] = Gab
    W[N:2*N, 2*N:] = Gbc
    W[:N, 2*N:] = Gac
    W = W + W.T
    return np.diag(W.sum(1)) - W


L = laplacian(Gab, Gbc, Gac)
print("\n2. LINEAR DEVICES")
# superposition test: currents are exactly linear in the 15 terminal voltages
v1, v2 = rng.normal(size=3*N), rng.normal(size=3*N)
print("   superposition holds:", np.allclose(L @ (v1 + 2*v2), L @ v1 + 2*(L @ v2)))

# (a) drive a, virtual-ground b and c: two independent MVMs read at once
Va = rng.normal(size=N)
I = L @ np.concatenate([Va, np.zeros(2*N)])
print("   one input, two matrices at once:",
      np.allclose(-I[N:2*N], Gab.T @ Va), np.allclose(-I[2*N:], Gac.T @ Va))

# (b) drive a, FLOAT b (no net current), virtual-ground c, no direct a-c devices
L2 = laplacian(Gab, Gbc, np.zeros((N, N)))
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
# solve KCL on b: Db Vb = Gab^T Va + Gbc Vc,  Vc = 0
Vb = np.linalg.solve(Db, Gab.T @ Va)
Ic = -(L2 @ np.concatenate([Va, Vb, np.zeros(N)]))[2*N:]
print("   floating middle layer gives normalised product  Ic = Gbc^T Db^-1 Gab^T Va:",
      np.allclose(Ic, Gbc.T @ np.linalg.inv(Db) @ Gab.T @ Va))
print("   KCL at floating b nodes satisfied:",
      np.allclose((L2 @ np.concatenate([Va, Vb, np.zeros(N)]))[N:2*N], 0))

# ---------- 3. three-terminal multiplicative devices ----------
# device at triple point (i,j,k): current into c_k  =  w_ij * a_i * b_j
print("\n3. THREE-TERMINAL (MULTIPLICATIVE) DEVICES AT TRIPLE POINTS")
a, b = rng.normal(size=N), rng.normal(size=N)
Ic = np.zeros(N)
for i, j, k in triples:
    Ic[k] += a[i] * b[j]
full = np.convolve(a, b)                      # length 2N-1, index m = i + j
# wire c_k collects i + j = s - k
expected = np.array([full[s - k] for k in range(N)])
print("   c-wire currents == central slice of convolve(a, b):", np.allclose(Ic, expected))
print(f"   (c_k carries the coefficient of x^(s-k) = x^{s}..x^{s-N+1} of a(x)*b(x))")

# torus version: indices mod N => every (i,j) has a c-wire => full circular convolution
Ic_t = np.zeros(N)
for i, j in itertools.product(range(N), repeat=2):
    Ic_t[(i + j) % N] += a[i] * b[j]
circ = np.real(np.fft.ifft(np.fft.fft(a) * np.fft.fft(b)))
print("   wrapped on a torus -> exact circular convolution (diagonal in DFT basis):",
      np.allclose(Ic_t, circ))

# degrees of freedom
print("\n   stored weights: bipartite NxN = %d | linear tri (3 pair matrices) = %d | "
      "full rank-3 tensor = %d | tri-grid triple points = %d"
      % (N*N, 3*N*N, N**3, len(triples)))
