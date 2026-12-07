"""Sanity checks for the tri-grid (three wire families at 60 degrees) idea.

Wire families a_i, b_j, c_k with i, j, k in {-h..h}.  On a triangular lattice
an a-line, b-line and c-line pass through one common point iff i + j + k = 0.
"""
import itertools
import numpy as np

rng = np.random.default_rng(0)
h = 2                       # 5 wires per family, as in the sketch
idx = range(-h, h + 1)
N = 2 * h + 1
o = h                       # offset: wire index -> array index

# ---- 1. geometry: how many junctions of each kind? -------------------------
triple = [(i, j, -i - j) for i, j in itertools.product(idx, idx) if abs(i + j) <= h]
print(f"N = {N} wires per family")
print(f"  triple points (a,b,c all meet): {len(triple)}   (N^2 = {N*N}, N^3 = {N**3})")
print(f"  pair-only crossings per pair of families: {N*N - len(triple)}")

# ---- 2. linear two-terminal memristors between every pair of layers --------
Gab, Gbc, Gca = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))  # [a,b], [b,c], [c,a]
Gac, Gcb, Gba = Gca.T, Gbc.T, Gab.T

# full 3N x 3N nodal conductance (graph Laplacian of the tripartite network)
Z = np.zeros((N, N))
W = np.block([[Z, Gab, Gac], [Gba, Z, Gbc], [Gca, Gcb, Z]])
L = np.diag(W.sum(1)) - W

Va = rng.normal(size=N)
Vb = np.zeros(N)            # b held at virtual ground, currents read there

# mode A: c also grounded -> two independent matrix-vector products
I = L @ np.concatenate([Va, Vb, np.zeros(N)])
print("\nmode A (drive a, ground b and c):")
print("  I_b == -Gab^T Va :", np.allclose(I[N:2*N], -Gba @ Va))
print("  I_c == -Gac^T Va :", np.allclose(I[2*N:], -Gca @ Va))

# mode B: c floating (I_c = 0) -> Kirchhoff solves for Vc
Dc = np.diag(Gca.sum(1) + Gcb.sum(1))
Vc = np.linalg.solve(Dc, Gca @ Va + Gcb @ Vb)
I = L @ np.concatenate([Va, Vb, Vc])
Geff = Gab + Gac @ np.linalg.inv(Dc) @ Gcb          # [a,b]
print("mode B (drive a, ground b, float c):")
print("  I_c == 0                         :", np.allclose(I[2*N:], 0))
print("  I_b == -(Gab + Gac Dc^-1 Gcb)^T Va:", np.allclose(I[N:2*N], -Geff.T @ Va))
print("  Vc rows are convex weights (sum to 1 over a and b inputs):",
      np.allclose((np.linalg.inv(Dc) @ np.hstack([Gca, Gcb])).sum(1), 1))

# ---- 3. three-terminal (gated) device at every triple point ---------------
# channel a_i -> b_j with conductance  w_ij * Vc_k,  k = -i-j  (linear gating)
a = rng.normal(size=N)
c = rng.normal(size=N)
Ib = np.zeros(N)
for i, j, k in triple:
    Ib[j + o] += a[i + o] * c[k + o]                 # uniform weights w_ij = 1
conv = np.convolve(a, c, mode="same")               # (a*c)[m], m = -h..h
print("\nmode C (gated devices, uniform weights):")
print("  I_b[j] == (a * c)[-j]  (discrete convolution):", np.allclose(Ib, conv[::-1]))

# with programmable weights it is a bilinear map with an N^2-parameter tensor
w = rng.uniform(0.1, 1.0, (N, N))
T = np.zeros((N, N, N))
for i, j, k in triple:
    T[i + o, j + o, k + o] = w[i + o, j + o]
print(f"  weighted case: tensor T_ijk has {np.count_nonzero(T)} nonzeros out of {T.size}")
for name, M in [("a|bc", T.reshape(N, -1)), ("b|ac", T.transpose(1, 0, 2).reshape(N, -1)),
                ("c|ab", T.transpose(2, 0, 1).reshape(N, -1))]:
    print(f"  matrix rank of flattening {name}: {np.linalg.matrix_rank(M)}")
