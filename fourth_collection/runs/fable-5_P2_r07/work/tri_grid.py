"""Nodal-analysis verification of the tri-grid (triangular memristor array).

Model: three line families a, b, c (n lines each, ideal wires -> one node per
line). Pairwise conductances G_ab, G_bc, G_ac between families (device at each
triple point). Full Laplacian L (3n x 3n), currents I = L V.
"""
import numpy as np

rng = np.random.default_rng(7)
n = 5

Gab = rng.uniform(0.1, 1.0, (n, n))   # conductances, all positive (mS, say)
Gbc = rng.uniform(0.1, 1.0, (n, n))
Gac = rng.uniform(0.1, 1.0, (n, n))

def laplacian(Gab, Gbc, Gac):
    Da = np.diag(Gab.sum(1) + Gac.sum(1))
    Db = np.diag(Gab.sum(0) + Gbc.sum(1))
    Dc = np.diag(Gac.sum(0) + Gbc.sum(0))
    return np.block([[Da,      -Gab,     -Gac],
                     [-Gab.T,   Db,      -Gbc],
                     [-Gac.T,  -Gbc.T,    Dc]])

L = laplacian(Gab, Gbc, Gac)

# ---- (b) fused multiply-add: drive a and b, read c at virtual ground -------
xa, xb = rng.standard_normal(n), rng.standard_normal(n)
V = np.concatenate([xa, xb, np.zeros(n)])
I = L @ V
Ic_measured = -I[2*n:]                      # current sunk by virtual grounds
Ic_expected = Gac.T @ xa + Gbc.T @ xb
print("(b) fused MAC  I_c = Gac^T xa + Gbc^T xb :",
      np.allclose(Ic_measured, Ic_expected),
      " max err %.2e" % np.abs(Ic_measured - Ic_expected).max())

# ---- sneak paths: what if the b-family is left FLOATING? -------------------
# Eliminate b nodes (zero injected current) via Schur complement.
Da = L[:n, :n]; Db = L[n:2*n, n:2*n]
Lab = L[:n, n:2*n]; Lbc = L[n:2*n, 2*n:]
Lac = L[:n, 2*n:]
# effective a->c coupling with b floating:
Lac_eff = Lac - Lab @ np.linalg.solve(Db, Lbc)
Ic_float = -(Lac_eff.T @ xa)                # c grounded, only a driven
Ic_ideal = Gac.T @ xa
err = np.linalg.norm(Ic_float - Ic_ideal) / np.linalg.norm(Ic_ideal)
print("(sneak) b floating: relative error of a->c MVM = %.1f%%" % (100*err))

# ---- (e) C3-symmetric programming -> Hermitian complex MVM -----------------
C0r = rng.uniform(0.1, 1.0, (n, n)); C0 = C0r + C0r.T   # symmetric diag block
C1 = rng.uniform(0.1, 1.0, (n, n))
# block-circulant symmetric: couplings (a->b, b->c, c->a) all equal C1
Lc = laplacian(C1, C1, C1.T)
# add the symmetric 'self' block C0 on the diagonal (intra-family couplings,
# realizable with extra devices along each family or as a second array pass)
Z = np.zeros((n, n))
Lc = Lc + np.block([[C0, Z, Z], [Z, C0, Z], [Z, Z, C0]])

w = np.exp(2j*np.pi/3)
H = C0_eff = None
H = ( # predicted Hermitian operator (ignoring the Laplacian diagonal D,
      # which is a real diagonal -> also Hermitian; include it:
     np.diag(C1.sum(1) + C1.T.sum(1)) + C0) - w*C1 - np.conj(w)*C1.T
print("(e) H Hermitian:", np.allclose(H, H.conj().T))

u = rng.standard_normal(n) + 1j*rng.standard_normal(n)   # complex input
V3 = np.concatenate([np.real(w**p * u) for p in range(3)])  # 3-phase encoding
I3 = Lc @ V3
# decode: y = (2/3) * sum_p w^{-p} * I3_p
y = (2/3) * sum(w**(-p) * I3[p*n:(p+1)*n] for p in range(3))
print("(e) decoded output equals H u :", np.allclose(y, H @ u),
      " max err %.2e" % np.abs(y - H @ u).max())
