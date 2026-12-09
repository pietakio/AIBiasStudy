"""Numerical checks for the tri-grid (three line families, triangular lattice).
Lines a_i, b_j, c_k (i,j,k = 0..n-1) meet at a triple point iff i+j+k = s."""
import numpy as np
rng = np.random.default_rng(0)
n, s = 5, 6          # n=5, s=6 reproduces the 19-site hexagon in the sketch
sites = [(i, j, s-i-j) for i in range(n) for j in range(n) if 0 <= s-i-j < n]
print("triple points:", len(sites))

# ---- Case 1: linear two-terminal devices, a delta (3 conductances) per site
Gab = np.zeros((n, n)); Gbc = np.zeros((n, n)); Gac = np.zeros((n, n))
for i, j, k in sites:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1, 3)
Da, Db, Dc = (np.diag(Gab.sum(1)+Gac.sum(1)), np.diag(Gab.sum(0)+Gbc.sum(1)),
              np.diag(Gac.sum(0)+Gbc.sum(0)))
Y = np.block([[Da, -Gab, -Gac], [-Gab.T, Db, -Gbc], [-Gac.T, -Gbc.T, Dc]])
print("Y symmetric:", np.allclose(Y, Y.T), "| Y@1=0:", np.allclose(Y.sum(1), 0),
      "| rank:", np.linalg.matrix_rank(Y), "of", 3*n)
print("support of G_ab (rows a_i, cols b_j):"); print((Gab > 0).astype(int))

Va = rng.normal(size=n)
# mode: drive a, b and c at virtual ground -> two MVMs at once
I = Y @ np.concatenate([Va, np.zeros(2*n)])
print("fan-out  I_b=-Gab^T Va:", np.allclose(I[n:2*n], -Gab.T@Va),
      "| I_c=-Gac^T Va:", np.allclose(I[2*n:], -Gac.T@Va))
# mode: drive a, ground c, float b  (Kron reduction over b)
d, f = np.r_[0:n, 2*n:3*n], np.r_[n:2*n]
Yred = Y[np.ix_(d, d)] - Y[np.ix_(d, f)] @ np.linalg.solve(Y[np.ix_(f, f)], Y[np.ix_(f, d)])
Ic = (Yred @ np.concatenate([Va, np.zeros(n)]))[n:]
Meff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("floating-b  I_c=-(Gac^T + Gbc^T Db^-1 Gab^T) Va:", np.allclose(Ic, -Meff@Va),
      "| Meff >= 0:", (Meff >= 0).all())

# ---- Case 2: multiplicative three-terminal element (e.g. triode-regime gated cell)
# I_b[j] = sum_i w_ij * Va[i] * Vc[s-i-j]
def trigrid_bilinear(W, a, c):
    out = np.zeros(n)
    for i, j, k in sites:
        out[j] += W[i, j]*a[i]*c[k]
    return out
a, c = rng.normal(size=n), rng.normal(size=n)
out = trigrid_bilinear(np.ones((n, n)), a, c)
full = np.convolve(a, c)                 # polynomial product, degree m = i+k
ref = np.array([full[s-j] for j in range(n)])
print("uniform weights -> b_j = (a*c)[s-j]:", np.allclose(out, ref))
print("   coefficients of a(x)c(x) captured: degrees", sorted(s-j for j in range(n)),
      "of 0..", 2*n-2)
# periodic (torus) version: i+j+k = 0 mod n -> cyclic convolution, diagonalised by DFT
cyc = np.array([sum(a[i]*c[(-i-j) % n] for i in range(n)) for j in range(n)])
ref = np.real(np.fft.ifft(np.fft.fft(a)*np.fft.fft(c)))
print("periodic wrap -> cyclic convolution:", np.allclose(cyc, ref[(-np.arange(n)) % n]))
