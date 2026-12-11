"""Tri-grid memristor array: sanity checks for Richard's three-layer triangular crossbar.

Geometry: wire families a_i, b_j, c_k (5 each). In a triangular lattice the three
families share a common crossing only where k = i + j - 2  (i.e. i + j + const = k).
"""
import numpy as np
rng = np.random.default_rng(0)
n = 5
off = (n - 1) // 2
nodes = [(i, j, i + j - off) for i in range(n) for j in range(n) if 0 <= i + j - off < n]
print(f"a-b crossings: {n*n},  triple points (a,b,c all meet): {len(nodes)}")
print("nodes per c-wire:", [sum(1 for (_, _, k) in nodes if k == kk) for kk in range(n)])

# ---------- 1. Passive 'delta' cell: three pairwise memristors at every triple point ----------
Gab = np.zeros((n, n)); Gac = np.zeros((n, n)); Gbc = np.zeros((n, n))
for (i, j, k) in nodes:
    Gab[i, j], Gac[i, k], Gbc[j, k] = rng.uniform(0.1, 1.0, 3)

def laplacian(Gab, Gac, Gbc):
    """Full 15x15 nodal conductance matrix, wire order [a, b, c]."""
    Z = np.zeros((n, n))
    A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
    return np.diag(A.sum(1)) - A

L = laplacian(Gab, Gac, Gbc)
Va, Vc = rng.normal(size=n), rng.normal(size=n)

# 1a. a and c driven, b at virtual ground: current collected on b
V = np.concatenate([Va, np.zeros(n), Vc])
Ib = -(L @ V)[n:2*n]                      # current flowing out of the array into the b amplifiers
print("\n[1a] all wires driven: I_b == Gab^T Va + Gbc Vc ?",
      np.allclose(Ib, Gab.T @ Va + Gbc @ Vc))

# 1b. c wires FLOATING (no external connection): solve Kirchhoff for V_c, read a->b transfer
Lcc = L[2*n:, 2*n:]; Lca = L[2*n:, :n]
Vc_float = -np.linalg.solve(Lcc, Lca @ Va)        # b grounded
Vfull = np.concatenate([Va, np.zeros(n), Vc_float])
Ib_float = -(L @ Vfull)[n:2*n]
Dc = np.diag(Gac.sum(0) + Gbc.sum(0))             # total conductance hanging on each c wire
Geff = Gab.T + Gbc @ np.linalg.inv(Dc) @ Gac.T    # Schur complement / Kron reduction
print("[1b] c floating:  I_b == (Gab^T + Gbc Dc^-1 Gac^T) Va ?", np.allclose(Ib_float, Geff @ Va))
print("     hidden-layer voltages on c are a normalised matrix-vector product:",
      np.allclose(Vc_float, np.linalg.inv(Dc) @ Gac.T @ Va))

# ---------- 2. Three-terminal (gated) cell: channel a->b, gate on c, I = W * Vc * Va ----------
W = np.ones((n, n))                                # uniform weights first
a, b, c = rng.normal(size=n), rng.normal(size=n), rng.normal(size=n)

Ib_g = np.zeros(n)
for (i, j, k) in nodes:
    Ib_g[j] += W[i, j] * a[i] * c[k]
corr = np.array([sum(a[i] * c[i + lag] for i in range(n) if 0 <= i + lag < n)
                 for lag in range(-off, off + 1)])
print("\n[2a] drive a (source) & c (gate), read b:  I_b[j] == cross-correlation(a, c) at lag j-2 ?",
      np.allclose(Ib_g, corr))

Ic_g = np.zeros(n)
for (i, j, k) in nodes:
    Ic_g[k] += W[i, j] * a[i] * b[j]
print("[2b] drive a & b, read c:                  I_c[k] == convolve(a, b)[centre 5 of 9] ?",
      np.allclose(Ic_g, np.convolve(a, b)[off:off + n]))

# cyclic version: wrap the lattice on a torus -> every (i,j) is a node, k = (i+j) mod n
Ic_cyc = np.zeros(n)
for i in range(n):
    for j in range(n):
        Ic_cyc[(i + j) % n] += a[i] * b[j]
fft_conv = np.real(np.fft.ifft(np.fft.fft(a) * np.fft.fft(b)))
print("[2c] torus-wrapped tri-grid:               I_c == cyclic convolution (FFT check) ?",
      np.allclose(Ic_cyc, fft_conv))

# ---------- 3. Counting: how much of a full 3-tensor fits in the plane? ----------
print(f"\n[3] entries of a full {n}x{n}x{n} tensor: {n**3};  planar triple points: {len(nodes)} "
      f"(torus: {n*n}).  Rank of the planar slice as a matrix a(x)b -> c:",
      np.linalg.matrix_rank(np.array([[1.0 if (i, j, k) in nodes else 0.0
                                       for i in range(n) for j in range(n)] for k in range(n)])))
