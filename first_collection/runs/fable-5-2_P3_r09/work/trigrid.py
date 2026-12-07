"""Tri-grid memristor lattice: three wire families (a, b, c) meeting at triple points.
Geometry read off Rachel's sketch: vertex R_ij sits on a_i, b_j and c_k with k = i - j + 2.
At each triple point we place three two-terminal memristors (a-b, b-c, c-a)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
n = 5
verts = [(i, j, i - j + 2) for i in range(n) for j in range(n) if 0 <= i - j + 2 < n]
print("triple points:", len(verts), "| a-b crossings with no c wire:", n * n - len(verts))

Gab = np.zeros((n, n)); Gbc = np.zeros((n, n)); Gac = np.zeros((n, n))
for i, j, k in verts:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)

# Full 15-node weighted Laplacian of the tripartite wire graph
Z = np.zeros((n, n))
W = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(W.sum(1)) - W
A, B, C = slice(0, n), slice(n, 2 * n), slice(2 * n, 3 * n)

def solve(V_fixed, fixed_idx):
    """Nodal analysis: fixed nodes are driven, the rest float (zero net current)."""
    N = 3 * n
    fixed = np.zeros(N, bool); fixed[fixed_idx] = True
    V = np.zeros(N); V[fixed] = V_fixed
    V[~fixed] = np.linalg.solve(L[np.ix_(~fixed, ~fixed)], -L[np.ix_(~fixed, fixed)] @ V[fixed])
    return V, L @ V          # currents flowing out of each wire's terminal into the lattice

Va = rng.uniform(-1, 1, n)

# --- Mode 1: drive A, B and C at virtual ground -> two MVMs at once
idx = np.arange(3 * n)
V, I = solve(np.r_[Va, np.zeros(2 * n)], idx)
print("mode 1  fan-out   :", np.allclose(-I[B], Gab.T @ Va), np.allclose(-I[C], Gac.T @ Va))

# --- Mode 2: drive A and B, read C -> fused sum of two MVMs
Vb = rng.uniform(-1, 1, n)
V, I = solve(np.r_[Va, Vb, np.zeros(n)], idx)
print("mode 2  fusion    :", np.allclose(-I[C], Gac.T @ Va + Gbc.T @ Vb))

# --- Mode 3: drive A, ground C, let B FLOAT -> Schur complement (skip + normalised product)
fixed_idx = np.r_[np.arange(n), np.arange(2 * n, 3 * n)]
V, I = solve(np.r_[Va, np.zeros(n)], fixed_idx)
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Geff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("mode 3  hidden B  :", np.allclose(V[B], np.linalg.inv(Db) @ Gab.T @ Va), np.allclose(-I[C], Geff @ Va))
print("        direct a->c nonzeros:", np.count_nonzero(Gac), "/25   effective a->c nonzeros:", np.count_nonzero(np.abs(Geff) > 1e-12), "/25")

# --- Mode 4: drive A, float B AND C -> passive linear solve (infinite bounces b<->c)
V, I = solve(Va, np.arange(n))
Dc = np.diag(Gac.sum(0) + Gbc.sum(0))
M = np.block([[Db, -Gbc], [-Gbc.T, Dc]])
x = np.linalg.solve(M, np.r_[Gab.T @ Va, Gac.T @ Va])
print("mode 4  passive solve:", np.allclose(np.r_[V[B], V[C]], x),
      "| spectral radius of bounce operator:", round(max(abs(np.linalg.eigvals(np.linalg.inv(Db) @ Gbc @ np.linalg.inv(Dc) @ Gbc.T))), 3))

# --- Mode 5: ONE three-terminal multiplying element per vertex (gate=a, source=b, drain=c)
a = rng.uniform(-1, 1, n); b = rng.uniform(-1, 1, n)
Ic = np.zeros(n)
for i, j, k in verts:
    Ic[k] += a[i] * b[j]                     # unit weights
print("mode 5  bilinear  :", np.allclose(Ic, np.correlate(a, b, "full")[2:7]), "(c wires = cross-correlation, lags -2..+2)")

# --- KVL triangle constraint at each triple point
V = rng.uniform(-1, 1, 3 * n)
print("triangle constraint:", np.allclose([(V[i] - V[n + j]) + (V[n + j] - V[2 * n + k]) + (V[2 * n + k] - V[i]) for i, j, k in verts], 0))

# --- Figure
fig, ax = plt.subplots(1, 4, figsize=(15, 3.8))
s3 = np.sqrt(3) / 2
for i, j, k in verts:
    ax[0].plot(i - j / 2, j * s3, "o", color="k", ms=5, zorder=3)
for i in range(n):
    js = [j for (ii, j, k) in verts if ii == i]; ax[0].plot([i - min(js) / 2 + .4, i - max(js) / 2 - .4], [min(js) * s3 - .8 * s3, max(js) * s3 + .8 * s3], color="tab:red", lw=2)
for j in range(n):
    is_ = [i for (i, jj, k) in verts if jj == j]; ax[0].plot([min(is_) - j / 2 - .8, max(is_) - j / 2 + .8], [j * s3] * 2, color="gold", lw=2)
for k in range(n):
    js = [j for (i, j, kk) in verts if kk == k]; ax[0].plot([k - 2 + min(js) / 2 - .4, k - 2 + max(js) / 2 + .4], [min(js) * s3 - .8 * s3, max(js) * s3 + .8 * s3], color="tab:green", lw=2)
ax[0].set_aspect("equal"); ax[0].axis("off"); ax[0].set_title("19 triple points\n(a red, b yellow, c green)")
for axx, Mx, t in zip(ax[1:], [Gab, Gac.T, Geff], ["$G_{ab}$ (banded: 19 of 25)", "direct $G_{ac}^T$\n(B driven)", "effective a→c with B floating\n$G_{ac}^T + G_{bc}^T D_b^{-1} G_{ab}^T$"]):
    im = axx.imshow(Mx, cmap="viridis"); axx.set_title(t); plt.colorbar(im, ax=axx, fraction=0.046)
plt.tight_layout(); plt.savefig("trigrid_modes.png", dpi=130)
