"""Tri-grid (triangular 3-rail) analog array — numerical checks.

Part A: insulated tri-crossbar. Devices at triple points (i, j, k=i+j).
  - A1: third-rail readout with G^{ac}_{ij} = h_j  ==  linear convolution h*x
  - A2: gated bilinear device  z_k = sum_{i+j=k} x_i y_j  ==  poly product
Part B: triangular resistive mesh. Dirichlet-to-Neumann map via Schur
  complement; checks structural constraints and one-shot harmonic solve.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)

# ---------------- Part A: tri-crossbar ----------------
N = 5
x = rng.normal(size=N)
h = rng.normal(size=N)
y = rng.normal(size=N)

# A1: devices a_i -- c_{i+j} with conductance h_j; b,c at virtual ground.
I_c = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        I_c[i + j] += h[j] * x[i]          # KCL at virtual-ground c-rail k=i+j
conv_ref = np.convolve(x, h)
print("A1  third-rail current == convolution :",
      np.allclose(I_c, conv_ref), " max err", np.abs(I_c - conv_ref).max())

# A2: three-terminal gated device, w=1: z_k = sum_{i+j=k} x_i y_j
z = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        z[i + j] += x[i] * y[j]
print("A2  bilinear tri-grid == poly product  :",
      np.allclose(z, np.convolve(x, y)))

# ---------------- Part B: triangular mesh DtN ----------------
M = 9                                     # M x M rhombus of nodes
idx = {(i, j): i * M + j for i in range(M) for j in range(M)}
n = M * M
L = np.zeros((n, n))
for (i, j), u in idx.items():
    for di, dj in [(1, 0), (0, 1), (1, -1)]:          # triangular lattice
        if (i + di, j + dj) in idx:
            v = idx[(i + di, j + dj)]
            g = rng.uniform(0.2, 2.0)                  # memristor conductance
            L[u, u] += g; L[v, v] += g
            L[u, v] -= g; L[v, u] -= g

boundary = [u for (i, j), u in idx.items()
            if i in (0, M - 1) or j in (0, M - 1)]
interior = [u for u in range(n) if u not in boundary]
B, I = np.ix_(boundary, boundary), np.ix_(interior, interior)
BI = np.ix_(boundary, interior)

Lam = L[B] - L[BI] @ np.linalg.solve(L[I], L[BI].T)    # DtN response map
print("B   DtN symmetric                      :",
      np.allclose(Lam, Lam.T))
print("B   DtN row sums ~ 0                   :",
      np.allclose(Lam.sum(1), 0, atol=1e-10))
offdiag = Lam - np.diag(np.diag(Lam))
print("B   DtN off-diagonals <= 0             :", (offdiag <= 1e-12).all())

# One-shot solve: boundary data -> interior harmonic potential
vB = np.array([np.sin(2 * np.pi * t / len(boundary))
               for t in range(len(boundary))])
vI = -np.linalg.solve(L[I], L[BI].T @ vB)              # physics does this
v = np.zeros(n); v[boundary] = vB; v[interior] = vI
resid = (L @ v)[interior]                              # KCL at interior nodes
print("B   interior residual (harmonicity)    :", np.abs(resid).max())

# ---------------- figure ----------------
fig, ax = plt.subplots(1, 3, figsize=(13, 3.6))
k = np.arange(2 * N - 1)
ax[0].stem(k, I_c, basefmt=" ", label=r"$I_{c_k}$ (tri-grid)")
ax[0].plot(k, conv_ref, "o", mfc="none", ms=10, c="crimson",
           label="np.convolve(x,h)")
ax[0].set_title("A1: third-rail current = conv(h, x)")
ax[0].set_xlabel("c-line index k"); ax[0].legend(fontsize=8)

ax[1].stem(k, z, basefmt=" ", label="gated tri-grid")
ax[1].plot(k, np.convolve(x, y), "o", mfc="none", ms=10, c="crimson",
           label="poly product x*y")
ax[1].set_title(r"A2: $z_k=\sum_{i+j=k}x_i y_j$")
ax[1].set_xlabel("c-line index k"); ax[1].legend(fontsize=8)

V = v.reshape(M, M)
im = ax[2].imshow(V, cmap="RdBu_r", origin="lower")
fig.colorbar(im, ax=ax[2], shrink=0.85)
ax[2].set_title("B: one-shot harmonic solve on mesh\n(interior settles to "
                r"$\nabla\!\cdot(\sigma\nabla u)=0$)")
fig.tight_layout()
fig.savefig("tri_grid_demo.png", dpi=150)
print("figure saved: tri_grid_demo.png")
