"""
Tri-grid (three line families on a triangular lattice) -- nodal analysis.

Geometry read from the sketch:
  a-lines ("\"), b-lines (horizontal), c-lines ("/"), n = 5 each.
  A triple intersection exists at (i, j, k) with k = i - j + 2  (0 <= i,j,k <= 4)
  -> 19 nodes forming a hexagon. The 6 corner a-b crossings (R30,R40,R41,R03,R04,R14)
  have no c-line through them unless 2n-1 = 9 c-lines are used.

Checks:
  1. Passive three-terminal node (Y of conductances) == Delta of pairwise conductances
     -> network is a tripartite conductance graph; coupling blocks are banded.
  2. Drive a, virtual-ground b and c: I_b = G_ab^T Va, I_c = G_ac^T Va (pure linear MVM).
  3. Drive a, ground b, leave c floating: effective map = G_ab + G_ac D_c^-1 G_cb.
  4. Line-count bookkeeping vs a plain crossbar.
  5. Multiplicative (gated) node: I_b[j] = sum_i w_ij Va[i] Vc[i-j+2] -> correlation.
"""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
n = 5
off = (n - 1) // 2
nodes = [(i, j, i - j + off) for i in range(n) for j in range(n) if 0 <= i - j + off < n]
N = len(nodes)
print(f"triple-intersection nodes: {N}  (formula (3n^2+1)/4 = {(3*n*n+1)//4})")

# ---------- 1. Y-network at each node, eliminate internal nodes ----------
ga, gb, gc = (rng.uniform(1, 10, N) for _ in range(3))  # uS, arbitrary
M = 3 * n + N                       # line nodes + internal star nodes
L = np.zeros((M, M))
A = lambda i: i; B = lambda j: n + j; C = lambda k: 2 * n + k
for m, (i, j, k) in enumerate(nodes):
    s = 3 * n + m
    for line, g in ((A(i), ga[m]), (B(j), gb[m]), (C(k), gc[m])):
        L[line, line] += g; L[s, s] += g; L[line, s] -= g; L[s, line] -= g
ext, intn = np.arange(3 * n), np.arange(3 * n, M)
Lred = L[np.ix_(ext, ext)] - L[np.ix_(ext, intn)] @ np.linalg.solve(L[np.ix_(intn, intn)], L[np.ix_(intn, ext)])

G = -Lred.copy(); np.fill_diagonal(G, 0)          # pairwise conductances
Gab, Gac, Gbc = G[:n, n:2*n], G[:n, 2*n:], G[n:2*n, 2*n:]
intra = max(abs(G[:n, :n]).max(), abs(G[n:2*n, n:2*n]).max(), abs(G[2*n:, 2*n:]).max())
print(f"max intra-family coupling after Y elimination: {intra:.2e}  (tripartite)")
# analytic Delta from Y: g_ab = ga*gb/(ga+gb+gc)
Gab_delta = np.zeros((n, n))
for m, (i, j, k) in enumerate(nodes):
    Gab_delta[i, j] = ga[m] * gb[m] / (ga[m] + gb[m] + gc[m])
print(f"Y->Delta check |Gab - analytic|: {abs(Gab - Gab_delta).max():.2e}")
print("support of G_ab (banded |i-j|<=2):\n", (abs(Gab) > 1e-12).astype(int))

# ---------- 2. drive a, virtual-ground b, c ----------
Va = rng.uniform(-0.2, 0.2, n)
V = np.concatenate([Va, np.zeros(2 * n)])
I = Lred @ V                         # current injected by sources into each line
Ib, Ic = -I[n:2*n], -I[2*n:]         # current collected by virtual grounds
print(f"mode a->(b,c): |Ib - Gab^T Va| = {abs(Ib - Gab.T @ Va).max():.1e}, "
      f"|Ic - Gac^T Va| = {abs(Ic - Gac.T @ Va).max():.1e}")

# ---------- 3. drive a, ground b, float c ----------
drv = np.arange(2 * n); flt = np.arange(2 * n, 3 * n)
Lff = Lred[np.ix_(flt, flt)]
Lschur = Lred[np.ix_(drv, drv)] - Lred[np.ix_(drv, flt)] @ np.linalg.solve(Lff, Lred[np.ix_(flt, drv)])
Ib_float = -(Lschur @ np.concatenate([Va, np.zeros(n)]))[n:]
Dc = np.diag(Gac.sum(0) + Gbc.sum(0))
Teff = Gab + Gac @ np.linalg.solve(Dc, Gbc.T)
print(f"mode a->b, c floating: |Ib - (Gab + Gac Dc^-1 Gcb)^T Va| = {abs(Ib_float - Teff.T @ Va).max():.1e}")
print("  support of effective a->b map with c floating:\n", (abs(Teff) > 1e-12).astype(int))

# ---------- 4. bookkeeping ----------
lines = 3 * n
stored = 3 * N
print(f"\n{lines} lines, {stored} pairwise conductances stored "
      f"(plain {lines//2}x{lines - lines//2} crossbar: {(lines//2)*(lines - lines//2)})")
# usable in one read: edges between driven set and read set; brute force over all partitions
Gfull = np.abs(G) > 1e-12
best = 0
for mask in range(1, 2 ** lines - 1):
    d = np.array([(mask >> t) & 1 for t in range(lines)], bool)
    best = max(best, Gfull[np.ix_(d, ~d)].sum())
print(f"max conductances active in a single drive/read operation: {best}")
print(f"  (a->bc mode uses {Gfull[:n, n:].sum()}; idle b-c edges {Gfull[n:2*n, 2*n:].sum()})")

# ---------- 5. gated / multiplicative node ----------
# Node current into b_j: w_ij * Va_i * f(Vc_k); f linear in small-signal gating.
Vc = rng.uniform(-1, 1, n)
w = np.ones(N)                                     # uniform weights
Ib_g = np.zeros(n)
for m, (i, j, k) in enumerate(nodes):
    Ib_g[j] += w[m] * Va[i] * Vc[k]
# sum_i a_i c_{i-j+2}: lag (j-2) cross-correlation, central n lags
full = np.correlate(Vc, Va, mode="full")           # lags -(n-1)..(n-1)
central = full[n - 1 - off: n + off][::-1]
print(f"\ngated mode vs np.correlate central lags: |diff| = {abs(Ib_g - central).max():.1e}")

# Full parallelogram with 2n-1 c-lines: every a-b crossing gated, outputs on c
Va2, Vb2 = rng.uniform(-1, 1, n), rng.uniform(-1, 1, n)
Ic_full = np.zeros(2 * n - 1)
for i in range(n):
    for j in range(n):
        Ic_full[i - j + n - 1] += Va2[i] * Vb2[j]
print(f"2n-1 c-lines, read on c: |Ic - correlate(a,b)| = "
      f"{abs(Ic_full - np.correlate(Va2, Vb2, mode='full')).max():.1e}")

# ---------- figure ----------
fig, ax = plt.subplots(1, 3, figsize=(15, 5))
e1, e2 = np.array([1.0, 0.0]), np.array([0.5, np.sqrt(3) / 2])
pos = lambda i, j: (i - j) * e1 * 0 + i * e1 + j * e2 - j * e1 * 0  # a index along x, b index up
def P(i, j):  # place node so b-lines are horizontal and a-lines run "\"
    return i * e1 + j * (e2 - e1) * 1.0 + j * np.array([0, 0]) + np.array([0.0, 0.0])
for i in range(n):
    p0, p1 = P(i, -0.6), P(i, n - 0.4)
    ax[0].plot([p0[0], p1[0]], [p0[1], p1[1]], color="tab:red", lw=1.5)
    ax[0].text(*P(i, n - 0.2), f"a{i}", color="tab:red", ha="center")
for j in range(n):
    p0, p1 = P(-0.6, j), P(n - 0.4, j)
    ax[0].plot([p0[0], p1[0]], [p0[1], p1[1]], color="goldenrod", lw=1.5)
    ax[0].text(*(P(n - 0.2, j) + [0.1, 0]), f"b{j}", color="goldenrod", va="center")
for k in range(-off, n + off):
    pts = [P(i, i - k + off) for i in range(n) if 0 <= i - k + off < n]
    real = 0 <= k < n
    d = (pts[-1] - pts[0]) if len(pts) > 1 else (P(1, 1) - P(0, 0))
    d = d / np.linalg.norm(d)
    p0, p1 = pts[0] - 0.5 * d, pts[-1] + 0.5 * d
    ax[0].plot([p0[0], p1[0]], [p0[1], p1[1]], color="tab:green",
               lw=1.5 if real else 0.8, ls="-" if real else "--")
    ax[0].text(*(p0 - 0.25 * d), f"c{k}", color="tab:green", ha="center", fontsize=8)
for i in range(n):
    for j in range(n):
        p = P(i, j); trip = (i, j, i - j + off) in nodes
        ax[0].plot(*p, "o", color="k" if trip else "0.6", ms=6 if trip else 4)
        ax[0].text(p[0] + 0.07, p[1] - 0.2, f"{i}{j}", fontsize=7)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("Sketch geometry: 19 triple nodes (black), k = i - j + 2\n"
                "dashed: extra c-lines needed to reach all 25 a-b crossings", fontsize=9)
ax[1].imshow(abs(Gab) > 0, cmap="Greys"); ax[1].set_title("support of $G_{ab}$ (banded)")
ax[1].set_xlabel("b index j"); ax[1].set_ylabel("a index i")
ax[2].stem(range(-off, off + 1), Ib_g, basefmt=" ", label="gated tri-grid $I_b$")
ax[2].plot(range(-off, off + 1), central, "rx", ms=10, label="np.correlate (central lags)")
ax[2].set_xlabel("lag j-2"); ax[2].set_title("Multiplicative nodes: output = correlation of Va, Vc")
ax[2].legend()
plt.tight_layout(); plt.savefig("trigrid_analysis.png", dpi=130)
print("saved trigrid_analysis.png")
