"""Tri-grid (triangular 3-family crossbar) toy simulations.
Geometry from Richard's sketch: N=5 lines per family; a-line i, b-line j and
c-line k meet at one point iff k = i - j + 2  -> 19 triple junctions (hexagon)."""
import numpy as np
rng = np.random.default_rng(0)
N, OFF = 5, 2
J = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
print(f"triple junctions: {len(J)}  (hexagon of side 3)")

# ---------- 1. Linear passive: each junction = star of 3 memristors ----------
nL = 3 * N
idx = lambda fam, n: fam * N + n           # a=0, b=1, c=2
L = np.zeros((nL + len(J),) * 2)
g = {}
for m, (i, j, k) in enumerate(J):
    center = nL + m
    for fam, n in ((0, i), (1, j), (2, k)):
        gv = rng.uniform(0.1, 1.0); g[(m, fam)] = gv
        p = idx(fam, n)
        L[p, p] += gv; L[center, center] += gv; L[p, center] -= gv; L[center, p] -= gv
# Kron-reduce the star centers -> equivalent network between lines only
ext, intr = np.arange(nL), np.arange(nL, L.shape[0])
Lred = L[np.ix_(ext, ext)] - L[np.ix_(ext, intr)] @ np.linalg.solve(L[np.ix_(intr, intr)], L[np.ix_(intr, ext)])
Gab, Gac, Gbc = -Lred[:N, N:2*N], -Lred[:N, 2*N:], -Lred[N:2*N, 2*N:]
print("\n[1] Star junctions == three superimposed (masked) 2-layer crossbars (Y-Delta).")
print("    G_ab sparsity (1 = coupled):\n", (np.abs(Gab) > 1e-12).astype(int))

# Drive a, clamp b and c at virtual ground: just two ordinary MVMs
x = rng.uniform(-1, 1, N)
V = np.concatenate([x, np.zeros(2 * N)])
I = -(Lred @ V)                          # current flowing INTO the clamped lines
print("    I_b == G_ab^T x ?", np.allclose(I[N:2*N], Gab.T @ x),
      "| I_c == G_ac^T x ?", np.allclose(I[2*N:], Gac.T @ x))

# Float the c-lines: they become a hidden layer -> a 'normalized matrix product'
keep, flo = np.arange(2 * N), np.arange(2 * N, 3 * N)
Lab = Lred[np.ix_(keep, keep)] - Lred[np.ix_(keep, flo)] @ np.linalg.solve(Lred[np.ix_(flo, flo)], Lred[np.ix_(flo, keep)])
Gab_eff = -Lab[:N, N:]
# prediction: G_ab + G_ac D^-1 G_bc^T  (+ small correction via c-c coupling through stars)
pred = Gab + Gac @ np.diag(1 / np.diag(Lred[np.ix_(flo, flo)])) @ Gbc.T
print("    floating c: effective a-b coupling now dense-ish:\n", (np.abs(Gab_eff) > 1e-12).astype(int))
print("    |G_eff - (G_ab + G_ac D^-1 G_bc^T)| max =", np.abs(Gab_eff - pred).max().round(4),
      "(exact: c-lines never touch each other directly, so D is diagonal)")

# ---------- 2. Multiplicative junctions: c-lines read out a correlation ----------
# Ideal junction: current into c-line k = W_ij * x_i * y_j  (memtransistor / quarter-square)
x, y = rng.uniform(-1, 1, N), rng.uniform(-1, 1, N)
def trigrid_bilinear(x, y, W):
    z = np.zeros(N)
    for (i, j, k) in J: z[k] += W[i, j] * x[i] * y[j]
    return z
z = trigrid_bilinear(x, y, np.ones((N, N)))
full = np.correlate(x, y, mode="full")        # lags -(N-1)..(N-1); lag = i - j
ref = full[N - 1 - OFF: N + OFF]               # lags -2..2
print("\n[2] Multiplicative junctions, W=1: c-line currents vs numpy cross-correlation")
print("    tri-grid :", z.round(4)); print("    np.corr  :", ref.round(4), "match:", np.allclose(z, ref))

# Quarter-square version: only square-law two-terminal elements, differential pair
qs = np.zeros(N)
for (i, j, k) in J: qs[k] += ((x[i] + y[j])**2 - (x[i] - y[j])**2) / 4
print("    quarter-square ((x+y)^2-(x-y)^2)/4 version match:", np.allclose(qs, ref))
