"""Tri-grid (three wire families, triangular lattice) crossbar: numerical checks.

Index convention read off the sketch:
  vertex R_ij sits on wire a_i and wire b_j, i, j in 0..N-1
  wire c_k passes through the vertices with  i - j = k - (N-1)/2
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5
H = (N - 1) // 2
c_of = lambda i, j: i - j + H                      # c index at vertex (i, j)
triple = [(i, j) for i in range(N) for j in range(N) if 0 <= c_of(i, j) < N]
print(f"a-b crossings: {N*N}, of which triple points: {len(triple)}")

# ---------------------------------------------------------------- 1. linear, pairwise
# Three independent N x N conductance matrices (every pair of non-parallel wires
# crosses exactly once), i.e. the complete tripartite graph K_{N,N,N}.
Gab, Gac, Gbc = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(A.sum(1)) - A                           # 3N x 3N nodal matrix
ia, ib, ic = (np.arange(N) + s * N for s in range(3))

x = rng.uniform(-1, 1, N)
# (i) all lines clamped: a = x, b = c = 0 (virtual grounds)
V = np.zeros(3 * N); V[ia] = x
I = L @ V
print("clamped: I_b == -Gab^T x :", np.allclose(I[ib], -Gab.T @ x),
      "| I_c == -Gac^T x :", np.allclose(I[ic], -Gac.T @ x))

# (ii) c family floating: solve nodal equations, compare with Schur complement
Vc = np.linalg.solve(L[np.ix_(ic, ic)], -L[np.ix_(ic, ia)] @ x)
V[ic] = Vc
I = L @ V
Dc = Gac.sum(0) + Gbc.sum(0)
Geff = Gab + Gac @ np.diag(1 / Dc) @ Gbc.T
print("c floating: I_b == -(Gab + Gac Dc^-1 Gbc^T)^T x :", np.allclose(I[ib], -Geff.T @ x))
print("            V_c is a convex average of a-voltages :",
      np.allclose(Vc, (Gac.T @ x) / Dc))

# rank bottleneck: K < N floating c lines, no direct a-b devices
for K in (1, 2, 3):
    Ga, Gb = rng.uniform(0.1, 1, (N, K)), rng.uniform(0.1, 1, (N, K))
    Ge = Ga @ np.diag(1 / (Ga.sum(0) + Gb.sum(0))) @ Gb.T
    print(f"  K={K} floating c lines -> rank of effective a-b matrix = {np.linalg.matrix_rank(Ge)}")

# ---------------------------------------------------------------- 2. one state per vertex (Y)
# A single programmable element g_ij touching all three wires = equal-arm star.
g = {v: rng.uniform(0.1, 1.0) for v in triple}
M = len(triple)
Ly = np.zeros((3 * N + M, 3 * N + M))
for m, (i, j) in enumerate(triple):
    for t in (i, N + j, 2 * N + c_of(i, j)):
        p = 3 * N + m
        Ly[t, t] += g[(i, j)]; Ly[p, p] += g[(i, j)]
        Ly[t, p] -= g[(i, j)]; Ly[p, t] -= g[(i, j)]
T, P = np.arange(3 * N), np.arange(3 * N, 3 * N + M)
Lk = Ly[np.ix_(T, T)] - Ly[np.ix_(T, P)] @ np.linalg.solve(Ly[np.ix_(P, P)], Ly[np.ix_(P, T)])
Gm = np.zeros((N, N))
for (i, j), val in g.items():
    Gm[i, j] = val
diag_sums = np.array([sum(Gm[i, j] for (i, j) in triple if c_of(i, j) == k) for k in range(N)])
V = np.zeros(3 * N); V[ia] = 1.0
I = Lk @ V
print("Y vertex: a-b block == g/3 :", np.allclose(-Lk[np.ix_(ia, ib)], Gm / 3),
      "| c lines read diagonal sums of g :", np.allclose(-I[ic], diag_sums / 3))

# ---------------------------------------------------------------- 3. gated (bilinear) vertex
# I_ij = g_ij * y_j * x_i delivered to c_k, k = i - j + H   (c at virtual ground)
x, y = rng.uniform(-1, 1, N), rng.uniform(-1, 1, N)
Ic = np.zeros(N)
for (i, j) in triple:
    Ic[c_of(i, j)] += x[i] * y[j]
print("gated, uniform g: I_c == cross-correlation(x, y), lags -2..2 :",
      np.allclose(Ic, np.correlate(x, y, "same")))
Ic = np.zeros(N)
for (i, j) in triple:
    Ic[c_of(i, j)] += x[i] * y[::-1][j]
print("gated, y reversed: I_c == convolution(x, y), central 5 terms :",
      np.allclose(Ic, np.convolve(x, y, "same")))

# triode-law realism: I = beta*[(Vg-Vt)*Vds - Vds^2/2]; y = Vg-Vt in [0.5,1.5], x = Vds
yov = rng.uniform(0.5, 1.5, N)
print("triode-law deviation from ideal bilinear (max over c lines, relative to max |I_c|):")
for amp in (0.01, 0.05, 0.2):
    xs = amp * rng.uniform(-1, 1, N)
    ideal, real = np.zeros(N), np.zeros(N)
    for (i, j) in triple:
        ideal[c_of(i, j)] += yov[j] * xs[i]
        real[c_of(i, j)] += yov[j] * xs[i] - xs[i] ** 2 / 2
    print(f"  |Vds| <= {amp:4.2f} x overdrive scale: {np.abs(real-ideal).max()/np.abs(ideal).max():.3%}")

# ---------------------------------------------------------------- 4. sneak paths
def sneak(n, tri):
    """Conductance seen between a_0 and b_0 when the target device is OFF (0),
    every other device is ON (1), and all unselected lines float."""
    Gab = np.ones((n, n)); Gab[0, 0] = 0
    Z = np.zeros((n, n))
    if tri:
        A = np.block([[Z, Gab, np.ones((n, n))], [Gab.T, Z, np.ones((n, n))],
                      [np.ones((n, n)), np.ones((n, n)), Z]])
    else:
        A = np.block([[Z, Gab], [Gab.T, Z]])
    L = np.diag(A.sum(1)) - A
    keep = [0, n]
    rest = [q for q in range(L.shape[0]) if q not in keep]
    S = L[np.ix_(keep, keep)] - L[np.ix_(keep, rest)] @ np.linalg.solve(L[np.ix_(rest, rest)], L[np.ix_(rest, keep)])
    return -S[0, 1]
print("sneak conductance (units of G_on), target OFF, unselected lines floating:")
for n in (5, 16, 64):
    print(f"  N={n:3d}: two-family {sneak(n, False):7.2f}   three-family {sneak(n, True):7.2f}")

# ---------------------------------------------------------------- figure
e1, e2 = np.array([1.0, 0.0]), np.array([-0.5, np.sqrt(3) / 2])
pos = lambda i, j: i * e1 + j * e2
fig, ax = plt.subplots(figsize=(8, 7.5))
ext = 1.6
for i in range(N):
    p, q = pos(i, -ext), pos(i, N - 1 + ext)
    ax.plot(*zip(p, q), color="crimson", lw=2); ax.text(*q, f" a{i}", color="crimson", va="bottom")
for j in range(N):
    p, q = pos(-ext, j), pos(N - 1 + ext, j)
    ax.plot(*zip(p, q), color="goldenrod", lw=2); ax.text(*q, f" b{j}", color="goldenrod", va="center")
for k in range(N):
    d = k - H                                        # i - j = d
    p, q = pos(d - ext, -ext), pos(N - 1 + ext, N - 1 + ext - d)
    ax.plot(*zip(p, q), color="seagreen", lw=2); ax.text(*p, f"c{k} ", color="seagreen", ha="right", va="top")
for i in range(N):
    for j in range(N):
        t = (i, j) in triple
        ax.plot(*pos(i, j), "o", ms=9 if t else 6, color="k" if t else "white", mec="k", zorder=3)
        ax.text(*(pos(i, j) + [0.08, 0.1]), f"{i}{j}", fontsize=8, zorder=4)
ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Tri-grid, N = 5: filled = triple point (19), open = a-b only (6)\n"
             "wire c_k collects the diagonal  i - j = k - 2  of the a-b index grid")
fig.savefig("trigrid_indexing.png", dpi=150, bbox_inches="tight")
