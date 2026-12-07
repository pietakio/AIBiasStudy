"""Quick checks for the tri-grid (three line families at 60 deg) idea.

1. Geometry: which (a, b, c) line triples actually meet at a common point?
2. Passive case: solve the full Kirchhoff network (A driven, C grounded,
   B floating) and compare to the closed-form Schur-complement prediction.
3. Active (gated, bilinear) case: show triple-junction cells compute a
   (weighted) convolution of two input vectors.
"""
import numpy as np

rng = np.random.default_rng(0)

# ---------- 1. Geometry ----------
# Family k has normal n_k at angle k*60deg + 90deg; line index m sits at n_k . p = m*h
h = 1.0
angles = np.deg2rad([90, 210, 330])            # normals of the three families
normals = np.stack([np.cos(angles), np.sin(angles)], 1)
# Note n_A + n_B + n_C = 0, so for any point p: a + b + c = 0 at triple points.
print("sum of normals:", normals.sum(0).round(12))
N = 6
triples = []
for a in range(-N, N + 1):
    for b in range(-N, N + 1):
        # intersect line a of family A with line b of family B
        p = np.linalg.solve(normals[:2], np.array([a, b]) * h)
        c = normals[2] @ p / h
        if abs(c - round(c)) < 1e-9 and abs(round(c)) <= N:
            triples.append((a, b, int(round(c))))
print(f"{len(triples)} triple points for {2*N+1} lines/family "
      f"(vs {(2*N+1)**3} possible triples); all satisfy a+b+c=0:",
      all(sum(t) == 0 for t in triples))

# ---------- 2. Passive two-terminal devices on the three pairwise crossbars ----------
n = 5
GAB, GBC, GCA = (rng.uniform(0.1, 1.0, (n, n)) for _ in range(3))
# node order: A(0..n-1), B(n..2n-1), C(2n..3n-1)
L = np.zeros((3 * n, 3 * n))
def couple(I, J, G):
    for i in range(n):
        for j in range(n):
            g = G[i, j]; p, q = I[i], J[j]
            L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
A, B, C = range(n), range(n, 2 * n), range(2 * n, 3 * n)
couple(list(A), list(B), GAB); couple(list(B), list(C), GBC); couple(list(C), list(A), GCA)
VA = rng.uniform(-1, 1, n)
# B floating: KCL on B nodes gives V_B; C held at virtual ground (0 V)
VB = np.linalg.solve(L[np.ix_(B, B)], -L[np.ix_(B, A)] @ VA)
IC = -(L[np.ix_(C, A)] @ VA + L[np.ix_(C, B)] @ VB)  # current into virtual ground
DB = np.diag(GAB.sum(0) + GBC.sum(1))
pred = (GCA + GBC.T @ np.linalg.inv(DB) @ GAB.T) @ VA
print("passive: Kirchhoff solve matches G_CA + G_CB D_B^-1 G_BA :",
      np.allclose(IC, pred))

# ---------- 3. Gated (bilinear) triple-junction cells ----------
# Cell at (a,b,c=-a-b): current into line c ~ W_ab * x_a * y_b  (linear-regime FET:
# I_D ~ k (V_G - V_T) V_DS, i.e. bilinear in gate and drain voltages)
M = 8
x, y = rng.normal(size=M), rng.normal(size=M)
W = np.ones((M, M))
z = np.zeros(2 * M - 1)
for a in range(M):
    for b in range(M):
        z[a + b] += W[a, b] * x[a] * y[b]        # output line index ~ -(a+b)
print("uniform weights -> z == np.convolve(x, y):", np.allclose(z, np.convolve(x, y)))
