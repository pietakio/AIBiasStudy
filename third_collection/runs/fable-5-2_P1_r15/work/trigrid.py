"""Tri-grid (three wire families on a triangular lattice) -- sanity checks.

Labelling follows the sketch: node R_ij sits on wire a_i and wire b_j,
and the c wire through it is k = i - j + n   (n = 2 for 5 wires per family).
"""
import numpy as np

rng = np.random.default_rng(0)
N = 5
n = (N - 1) // 2
nodes = [(i, j, i - j + n) for i in range(N) for j in range(N) if abs(i - j) <= n]
print(f"{len(nodes)} triple points for {N} wires per family (3N^2+1)/4 = {(3*N*N+1)//4}")

# ---------- 1. linear, three independent two-terminal devices per node (delta)
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gca = np.zeros((N, N))
for i, j, k in nodes:
    Gab[i, j], Gbc[j, k], Gca[k, i] = rng.uniform(0.1, 1.0, 3)

# full 3N-terminal nodal matrix, wire order [a | b | c]
A = np.zeros((3 * N, 3 * N))
A[:N, N:2*N] = Gab;      A[N:2*N, :N] = Gab.T
A[N:2*N, 2*N:] = Gbc;    A[2*N:, N:2*N] = Gbc.T
A[2*N:, :N] = Gca;       A[:N, 2*N:] = Gca.T
Y = np.diag(A.sum(1)) - A            # I = Y V  (current into each wire)

Va = rng.normal(size=N); Vc = rng.normal(size=N)

# (a) all wires driven, b at virtual ground: two crossbars superposed
V = np.concatenate([Va, np.zeros(N), Vc])
Ib = -(Y @ V)[N:2*N]                 # current collected at b
print("driven, b grounded:  I_b = Gab^T Va + Gbc Vc ?",
      np.allclose(Ib, Gab.T @ Va + Gbc @ Vc))

# (b) float the b family, ground c, drive a: Kirchhoff solves for V_b
Ybb = Y[N:2*N, N:2*N]
Vb = np.linalg.solve(Ybb, -(Y[N:2*N, :N] @ Va))
Ic = -(Y[2*N:, :N] @ Va + Y[2*N:, N:2*N] @ Vb)
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
pred = (Gca + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va
print("b floating:          I_c = (Gca + Gbc^T D^-1 Gab^T) Va ?", np.allclose(Ic, pred))
print("   V_b is a weighted average of its neighbours, range",
      f"[{Vb.min():.2f}, {Vb.max():.2f}] within [{min(Va.min(),0):.2f}, {max(Va.max(),0):.2f}]")

# ---------- 2. one device per node touching all three wires (star, one state g)
# star of three equal legs g -> delta with g/3 on each pair: ONE weight, three matrices
W = np.zeros((N, N))
for i, j, k in nodes:
    W[i, j] = rng.uniform(0.1, 1.0)
Gab2 = W / 3
Gbc2 = np.zeros((N, N)); Gca2 = np.zeros((N, N))
for i, j, k in nodes:
    Gbc2[j, k] = W[i, j] / 3
    Gca2[k, i] = W[i, j] / 3
print("star device: free parameters =", len(nodes),
      "| pairwise matrices are the same W re-indexed along the third wire")

# ---------- 3. bilinear device: current into c_k  ~  W_ij * Va_i * Vb_j
def bilinear(W, a, b):
    out = np.zeros(N)
    for i, j, k in nodes:
        out[k] += W[i, j] * a[i] * b[j]
    return out

a = rng.normal(size=N); b = rng.normal(size=N)
ones = np.zeros((N, N))
for i, j, k in nodes:
    ones[i, j] = 1
out = bilinear(ones, a, b)
# c_k = sum_{i-j = k-n} a_i b_j  -> cross-correlation, lags -n..n
ref = np.correlate(a, b, mode="full")[(N - 1) - n:(N - 1) + n + 1]
print("bilinear, W=1:       c_k = cross-correlation of a and b ?", np.allclose(out, ref))
out_conv = bilinear(ones, a, b[::-1])
ref_conv = np.convolve(a, b)[(N - 1) - n:(N - 1) + n + 1]
print("reverse b ordering:  c_k = convolution (polynomial product) ?",
      np.allclose(out_conv, ref_conv))

# how many independent numbers does a general N x N x N tensor need vs. what exists
print(f"general 3-tensor needs {N**3} weights; planar tri-grid has {len(nodes)} "
      f"(full rhombus: {N*N} with {2*N-1} c wires)")
