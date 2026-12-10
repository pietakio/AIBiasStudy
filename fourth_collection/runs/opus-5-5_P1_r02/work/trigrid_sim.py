"""
Tri-grid (three-family, 60-degree) analog array: quick numerical checks.

Indexing taken from the sketch:
  a-lines (red)    i = 0..4, run top-left -> bottom-right
  b-lines (yellow) j = 0..4, horizontal
  c-lines (green)  k = 0..4, run bottom-left -> top-right
  A node R_ij sits where a_i crosses b_j; the c-line through it is k = i - j + 2.
  Triple-crossing nodes (inside the hexagon) are those with 0 <= k <= 4 -> 19 nodes.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
OFF = 2  # k = i - j + OFF
rng = np.random.default_rng(0)

nodes = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
print(f"triple-crossing nodes: {len(nodes)}  (of {N*N} a-b crossings)")

# ---------------------------------------------------------------- 1. geometry
pattern = np.full((N, N), -1)
for i, j, k in nodes:
    pattern[j, i] = k
print("\nWhich c-line passes through each a-b crossing (rows = b_j, cols = a_i; -1 = none):")
print(pattern[::-1])  # print b4 at top like the sketch
print("-> each c-line addresses one DIAGONAL of the a-b matrix.")

# ------------------------------------------------- 2. linear passive star nodes
# each node: an internal point n connected to a_i, b_j, c_k by conductances (ga, gb, gc)
g = {nd: rng.uniform(0.2, 1.0, 3) for nd in nodes}
L_idx = {("a", i): i for i in range(N)}
L_idx.update({("b", j): N + j for j in range(N)})
L_idx.update({("c", k): 2 * N + k for k in range(N)})
nL = 3 * N
nT = nL + len(nodes)
Lap = np.zeros((nT, nT))
def add(p, q, cond):
    Lap[p, p] += cond; Lap[q, q] += cond; Lap[p, q] -= cond; Lap[q, p] -= cond
for m, nd in enumerate(nodes):
    i, j, k = nd
    ni = nL + m
    for fam, idx, cond in (("a", i, g[nd][0]), ("b", j, g[nd][1]), ("c", k, g[nd][2])):
        add(L_idx[(fam, idx)], ni, cond)

# Kron-reduce internal star nodes -> 15x15 line-to-line Laplacian
E, I_ = slice(0, nL), slice(nL, nT)
Lred = Lap[E, E] - Lap[E, I_] @ np.linalg.solve(Lap[I_, I_], Lap[I_, E])
Gab, Gbc, Gac = -Lred[0:N, N:2*N], -Lred[N:2*N, 2*N:], -Lred[0:N, 2*N:]

# star->delta prediction
Gab_pred = np.zeros((N, N)); Gac_pred = np.zeros((N, N)); Gbc_pred = np.zeros((N, N))
for nd in nodes:
    i, j, k = nd; ga, gb, gc = g[nd]; s = ga + gb + gc
    Gab_pred[i, j] = ga*gb/s; Gac_pred[i, k] = ga*gc/s; Gbc_pred[j, k] = gb*gc/s
print("\nstar->delta check:", np.allclose(Gab, Gab_pred), np.allclose(Gac, Gac_pred), np.allclose(Gbc, Gbc_pred))
print("nonzeros per pairwise matrix:", (np.abs(Gab) > 1e-12).sum(), (np.abs(Gac) > 1e-12).sum(), (np.abs(Gbc) > 1e-12).sum())

# (a) drive a and c, hold b at virtual ground (0 V): I_b = Gab^T Va + Gbc Vc
Va, Vc = rng.uniform(-1, 1, N), rng.uniform(-1, 1, N)
V = np.concatenate([Va, np.zeros(N), Vc])
I_lines = Lred @ V
Ib_meas = -I_lines[N:2*N]            # current flowing INTO the b virtual grounds
Ib_pred = Gab.T @ Va + Gbc @ Vc
print("\n(a) all lines clamped: I_b == Gab^T Va + Gbc Vc ?", np.allclose(Ib_meas, Ib_pred),
      " -> just two MVMs summed (== a 5x10 crossbar)")

# (b) let c-lines FLOAT: effective a-b coupling is a Schur complement
ab = list(range(0, 2*N)); cc = list(range(2*N, 3*N))
Leff = Lred[np.ix_(ab, ab)] - Lred[np.ix_(ab, cc)] @ np.linalg.solve(Lred[np.ix_(cc, cc)], Lred[np.ix_(cc, ab)])
Geff_ab = -Leff[0:N, N:2*N]
Dc = np.diag(Lred[np.ix_(cc, cc)].diagonal())
print("(b) c floating: Geff_ab == Gab + Gac Dc^-1 Gbc^T ?",
      np.allclose(Geff_ab, Gab + Gac @ np.linalg.solve(Dc, Gbc.T)),
      " -> physical matrix-matrix product of two stored arrays")

# ------------------------------------- 3. multiplicative node (gated / 1T1R-like)
# node current a_i -> c_k is  W_ij * x_i * s_j  where s_j is gate drive on b_j (pulse width
# or triode-region gate overdrive). Charge collected on c_k:
#   Q_k = sum_{i - j + 2 = k} W_ij x_i s_j
x, s = rng.uniform(0, 1, N), rng.uniform(0, 1, N)
def trigrid_mult(W, x, s):
    Q = np.zeros(N)
    for i, j, k in nodes:
        Q[k] += W[i, j] * x[i] * s[j]
    return Q
W1 = np.ones((N, N))
Q = trigrid_mult(W1, x, s)
full = np.correlate(x, s, mode="full")          # lags -(N-1)..(N-1)
lags = np.arange(-(N-1), N)
ref = full[(lags >= -OFF) & (lags <= OFF)]       # the 5 lags the hexagon keeps
print("\n(c) uniform W, gated nodes: Q_c == cross-correlation(x, s) at lags -2..2 ?", np.allclose(Q, ref))
# reversing the b-index order turns correlation into convolution (polynomial product)
Qconv = trigrid_mult(W1, x, s[::-1])
conv_full = np.convolve(x, s)                     # length 2N-1, indices 0..8
print("    with b reversed: Q_c == convolution(x, s)[2:7] ?", np.allclose(Qconv, conv_full[2:7]))
print("    (a full parallelogram 5x5 array with 9 c-lines would give all 9 outputs)")

# ------------------------------------------------------------- 4. figure
fig, ax = plt.subplots(1, 2, figsize=(12, 5.5))
h = np.sqrt(3) / 2
# b_j horizontal; going up along a_i moves left by 1/2 (matches sketch)
P = {(i, j): np.array([i - 0.5 * j, j * h]) for i in range(N) for j in range(N)}
cols = {"a": "tab:red", "b": "goldenrod", "c": "tab:green"}
for i in range(N):
    pts = np.array([P[(i, j)] for j in range(N)]); ax[0].plot(*pts.T, color=cols["a"], lw=2, alpha=.7)
for j in range(N):
    pts = np.array([P[(i, j)] for i in range(N)]); ax[0].plot(*pts.T, color=cols["b"], lw=2, alpha=.7)
for k in range(N):
    pts = np.array([P[(i, j)] for i, j, kk in nodes if kk == k]); ax[0].plot(*pts.T, color=cols["c"], lw=2, alpha=.7)
for (i, j), p in P.items():
    tri = 0 <= i - j + OFF < N
    ax[0].plot(*p, "ko" if tri else "o", mfc="k" if tri else "w", mec="k", ms=7)
    ax[0].text(p[0] + .08, p[1] + .08, f"{i}{j}", fontsize=8)
ax[0].set_title("Tri-grid: filled = triple crossing (19), open = a-b only (6)")
ax[0].set_aspect("equal"); ax[0].axis("off")

im = ax[1].imshow(np.ma.masked_less(pattern.T, 0), cmap="viridis", origin="upper")
ax[1].set_xlabel("b-line j"); ax[1].set_ylabel("a-line i")
ax[1].set_title("a-b weight matrix coloured by which c-line touches it\n(each c-line = one diagonal)")
for i in range(N):
    for j in range(N):
        if pattern[j, i] >= 0:
            ax[1].text(j, i, f"c{pattern[j, i]}", ha="center", va="center", color="w", fontsize=9)
plt.tight_layout(); plt.savefig("trigrid_structure.png", dpi=130)
print("\nsaved trigrid_structure.png")
