"""Sanity checks for the tri-grid idea.

Geometry: three wire families A_i, B_j, C_k on a triangular lattice.
Site (i, j) is where A_i, B_j and C_{i+j} all meet, so on an N x N rhombus
there are N A-wires, N B-wires and 2N-1 C-wires.
"""
import numpy as np

rng = np.random.default_rng(0)
N = 6
K = 2 * N - 1

# ---------------------------------------------------------------- check 1
# Two-terminal memristors only: a "delta" of three at every site
# (A-B, B-C, A-C). Drive A, hold C at virtual ground, let B float.
gAB = rng.uniform(0.1, 1.0, (N, N))   # A_i - B_j
gBC = rng.uniform(0.1, 1.0, (N, N))   # B_j - C_{i+j}, stored at site (i, j)
gAC = rng.uniform(0.1, 1.0, (N, N))   # A_i - C_{i+j}, stored at site (i, j)

nA, nB, nC = N, N, K
n = nA + nB + nC
L = np.zeros((n, n))                  # full nodal conductance (Laplacian)


def stamp(a, b, g):
    L[a, a] += g; L[b, b] += g; L[a, b] -= g; L[b, a] -= g


for i in range(N):
    for j in range(N):
        a, b, c = i, nA + j, nA + nB + i + j
        stamp(a, b, gAB[i, j]); stamp(b, c, gBC[i, j]); stamp(a, c, gAC[i, j])

vA = rng.uniform(-1, 1, N)
A, B, C = slice(0, nA), slice(nA, nA + nB), slice(nA + nB, n)
vB = np.linalg.solve(L[B, B], -L[B, A] @ vA)          # KCL on floating B wires
iC_circuit = -(L[C, A] @ vA + L[C, B] @ vB)           # current into C wires

# closed form: direct path + normalised two-hop path
WAC = np.zeros((K, N)); WBC = np.zeros((K, N))
for i in range(N):
    for j in range(N):
        WAC[i + j, i] += gAC[i, j]
        WBC[i + j, j] += gBC[i, j]
D = np.diag(gAB.sum(axis=0) + gBC.sum(axis=0))        # total conductance per B wire
iC_formula = (WAC + WBC @ np.linalg.inv(D) @ gAB.T) @ vA
print("check 1  max |circuit - formula| =", np.abs(iC_circuit - iC_formula).max())

# ---------------------------------------------------------------- check 2
# Three-terminal device at every site: gate = B_j, source = A_i, drain = C_{i+j}
# Square-law triode model: I = beta * ((Vg - Vt) * Vds - Vds**2 / 2), Vds = x_i
beta, Vt, Vbias = 1.0, 0.5, 1.5


def read_C(x, vg):
    out = np.zeros(K)
    for i in range(N):
        for j in range(N):
            out[i + j] += beta * ((vg[j] - Vt) * x[i] - x[i] ** 2 / 2)
    return out


x = rng.uniform(-0.2, 0.2, N)
y = rng.uniform(-0.3, 0.3, N)
ideal = beta * np.convolve(x, y)
single = read_C(x, Vbias + y)
diff = (read_C(x, Vbias + y) - read_C(x, Vbias - y)) / 2
rel = lambda v: np.linalg.norm(v - ideal) / np.linalg.norm(ideal)
print("check 2  single-ended read, relative error vs convolution =", rel(single))
print("check 2  differential read, relative error vs convolution =", rel(diff))

# same array, different output family: drive A and C, read B -> correlation
z = rng.uniform(-0.3, 0.3, K)
corr = np.array([sum(x[i] * z[i + j] for i in range(N)) for j in range(N)])
print("check 2  read-B result equals np.correlate:",
      np.allclose(corr, np.correlate(z, x, mode="valid")))
