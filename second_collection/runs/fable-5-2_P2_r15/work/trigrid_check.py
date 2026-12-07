"""Numerical checks for the tri-grid discussion (ideal wires, ideal sources).

Geometry assumed: N x N rhombus of triple points (i, j); wire families
  A_i (i = 0..N-1), B_j (j = 0..N-1), C_k with k = i + j (k = 0..2N-2).
"""
import numpy as np

rng = np.random.default_rng(0)
N = 8
K = 2 * N - 1

# ---------------------------------------------------------------- 1. linear
# Three two-terminal conductances per triple point (a "delta" between wires).
gAB, gBC, gAC = (rng.uniform(1e-6, 1e-4, (N, N)) for _ in range(3))

# Incidence of points onto C lines: S[k, i, j] = 1 if i + j == k
S = np.zeros((K, N, N))
for i in range(N):
    for j in range(N):
        S[i + j, i, j] = 1

G_AB = gAB                                   # (A_i, B_j)
G_CA = np.einsum('kij,ij->ki', S, gAC)       # (C_k, A_i), banded
G_CB = np.einsum('kij,ij->kj', S, gBC)       # (C_k, B_j), banded

# Full Laplacian on the 4N-1 wire nodes, ordered [A, B, C]
n = 2 * N + K
L = np.zeros((n, n))
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, n)
L[a, b] = -G_AB;   L[b, a] = -G_AB.T
L[c, a] = -G_CA;   L[a, c] = -G_CA.T
L[c, b] = -G_CB;   L[b, c] = -G_CB.T
L[np.diag_indices(n)] = -L.sum(axis=1)

x = rng.uniform(-0.2, 0.2, N)

# Mode 1: drive A, drive B, C at virtual ground -> fused affine read
y = rng.uniform(-0.2, 0.2, N)
V = np.concatenate([x, y, np.zeros(K)])
I_C = -(L @ V)[c]                            # current collected by C TIAs
print("mode 1 (A,B driven; C read): max |I_C - (G_CA x + G_CB y)| =",
      np.abs(I_C - (G_CA @ x + G_CB @ y)).max())

# Mode 2: drive A, FLOAT B, C at virtual ground -> Schur complement
LBB = L[b, b]
V_B = np.linalg.solve(LBB, -L[b, a] @ x)     # KCL on floating B wires
V = np.concatenate([x, V_B, np.zeros(K)])
I_C = -(L @ V)[c]
D_B = np.diag(G_AB.sum(axis=0) + G_CB.sum(axis=0))
G_eff = G_CA + G_CB @ np.linalg.inv(D_B) @ G_AB.T
print("mode 2 (B floating): max rel err vs  G_CA + G_CB D_B^-1 G_BA  =",
      np.abs(I_C - G_eff @ x).max() / np.abs(I_C).max())
print("   V_B is a convex average of neighbours: min/max V_B =",
      V_B.min().round(4), V_B.max().round(4), " (x range +-0.2)")

# Structure: the A->C matrix is banded (parallelogram support), N^2 dof
print("G_CA shape", G_CA.shape, " nonzeros", int((G_CA > 0).sum()),
      "of", G_CA.size, "(= N^2 =", N * N, ")")

# ---------------------------------------------------------- 2. bilinear
# Three-terminal element per triple point: FET, gate on A_i, drain on B_j,
# source on C_{i+j} (virtual ground). Square-law triode model.
def fet_triode(Vg, Vd, beta, VT):
    return beta * ((Vg - VT) * Vd - 0.5 * Vd**2)

def read_C(Vg_lines, Vd_lines, beta, VT):
    Ipt = fet_triode(Vg_lines[:, None], Vd_lines[None, :], beta, VT)
    return np.einsum('kij,ij->k', S, Ipt)

beta0, VT0, Vbias = 1e-4, 0.5, 1.2
xs = rng.uniform(-0.2, 0.2, N)       # signed, on gates around a bias
ys = rng.uniform(0.0, 0.2, N)        # drain voltages, kept in triode
ref = np.convolve(xs, ys)            # length 2N-1

def run(sig_beta, sig_VT):
    beta = beta0 * (1 + sig_beta * rng.standard_normal((N, N)))
    VT = VT0 + sig_VT * rng.standard_normal((N, N))
    Ip = read_C(Vbias + xs, ys, beta, VT)
    Im = read_C(Vbias - xs, ys, beta, VT)
    out = (Ip - Im) / (2 * beta0)
    return np.linalg.norm(out - ref) / np.linalg.norm(ref)

print("\nFET tri-grid, differential read vs numpy.convolve (rel. L2 error):")
print("  ideal devices                  :", run(0, 0))
print("  sigma_VT = 30 mV, no beta var. :", run(0, 0.03))
errs = [run(0.05, 0.03) for _ in range(200)]
print("  sigma_beta = 5%%, sigma_VT=30mV : mean %.3f  (200 trials)" % np.mean(errs))

# Weighted version: per-point programmable gain w_ij -> sum_{i+j=k} w_ij x_i y_j
W = rng.uniform(0.2, 1.0, (N, N))
Ip = read_C(Vbias + xs, ys, beta0 * W, VT0)
Im = read_C(Vbias - xs, ys, beta0 * W, VT0)
out = (Ip - Im) / (2 * beta0)
ref_w = np.array([sum(W[i, k - i] * xs[i] * ys[k - i]
                      for i in range(N) if 0 <= k - i < N) for k in range(K)])
print("  weighted bilinear map, max abs err:", np.abs(out - ref_w).max())
print("  sum over k equals x^T W y:", np.isclose(out.sum(), xs @ W @ ys))
