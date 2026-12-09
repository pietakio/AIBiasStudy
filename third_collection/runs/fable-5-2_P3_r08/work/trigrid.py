"""Tri-grid (three wire families on a triangular lattice) -- quick property checks.
Families: a_i (red), b_j (yellow), c_k (green), 5 wires each, as in Rachel's sketch."""
import numpy as np, itertools
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
rng = np.random.default_rng(0)
N = 5; n = N // 2

# ---- 1. geometry: which a-b crossings are also on a c wire, and which one?
u = np.array([1.0, 0.0]); v = np.array([-0.5, np.sqrt(3) / 2])
P = lambda i, j: i * u + j * v
verts = [(i, j, i - j + n) for i in range(N) for j in range(N) if abs(i - j) <= n]
print("a-b crossings:", N * N, "| triple points:", len(verts))
# check: points on the same c wire are collinear along direction u+v
for k in range(N):
    pts = np.array([P(i, j) for i, j, kk in verts if kk == k])
    d = pts - pts[0]
    assert np.allclose(d[:, 0] * (u + v)[1] - d[:, 1] * (u + v)[0], 0)
print("c index k = i - j + %d confirmed (c wires are the diagonals of R_ij)" % n)

# ---- 2. linear two-terminal devices (three pairwise memristors per vertex)
A = np.zeros((N, N)); B = np.zeros((N, N)); C = np.zeros((N, N))  # a-b, b-c, a-c
for i, j, k in verts:
    A[i, j], B[j, k], C[i, k] = rng.uniform(0.1, 1, 3)
L = np.zeros((3 * N, 3 * N))
def stamp(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i, j, k in verts:
    stamp(i, N + j, A[i, j]); stamp(N + j, 2 * N + k, B[j, k]); stamp(i, 2 * N + k, C[i, k])
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
x = rng.normal(size=N)
# (i) b, c both virtual ground: two mat-vecs at once
V = np.zeros(3 * N); V[a] = x; I = L @ V
print("grounded b,c : I_b = A^T x ?", np.allclose(-I[b], A.T @ x), "| I_c = C^T x ?", np.allclose(-I[c], C.T @ x))
# (ii) b floating (KCL: I_b = 0), c virtual ground
Vb = np.linalg.solve(L[b, b], -L[b, a] @ x)
V[b] = Vb; I = L @ V
Db = np.diag(A.sum(0) + B.sum(1))
print("floating b   : I_c = (C^T + B^T Db^-1 A^T) x ?", np.allclose(-I[c], (C.T + B.T @ np.linalg.inv(Db) @ A.T) @ x))
print("               V_b is a convex average of V_a (rows of Db^-1 A^T sum to <=1):",
      np.round((np.linalg.inv(Db) @ A.T).sum(1), 2))

# ---- 3. three-terminal multiplying device (c acts as a gate on the a-b conductance)
m = rng.normal(size=N); G = np.ones((N, N))
Ib = np.array([sum(G[i, j] * m[k] * x[i] for i, jj, k in verts if jj == j) for j in range(N)])
print("gated, G=1   : I_b = correlate(x, m) ?", np.allclose(Ib, np.correlate(x, m, mode="same")))
T = np.zeros((N, N))
for i, j, k in verts: T[i, j] = m[k]
print("effective matrix is Toeplitz (constant along diagonals):",
      all(np.allclose(np.diag(T, d), np.diag(T, d)[0]) for d in range(-n, n + 1)))

# ---- 4. coincidence selection: how many selected wires touch each vertex?
worst = 0
for (i0, j0, k0) in verts:
    for (i, j, k) in verts:
        if (i, j) != (i0, j0):
            worst = max(worst, (i == i0) + (j == j0) + (k == k0))
print("selecting one vertex by its 3 wires: target sees 3, any other vertex sees at most", worst)

# ---- figure
fig, ax = plt.subplots(figsize=(7, 6.5))
col = dict(a="#e4572e", b="#e0b400", c="#4caf50"); ext = 1.6
for i in range(N):
    js = [j for ii, j, _ in verts if ii == i]; p0, p1 = P(i, max(js)) + ext * v, P(i, min(js)) - ext * v
    ax.plot(*zip(p0, p1), color=col["a"], lw=3, alpha=.7); ax.text(*(p0 + 0.25 * v), f"$a_{i}$", ha="center", color=col["a"], fontsize=13)
for j in range(N):
    is_ = [i for i, jj, _ in verts if jj == j]; p0, p1 = P(min(is_), j) - 0.4 * u, P(max(is_), j) + ext * u
    ax.plot(*zip(p0, p1), color=col["b"], lw=3, alpha=.7); ax.text(*(p1 + 0.3 * u), f"$b_{j}$", va="center", color="#a88400", fontsize=13)
for k in range(N):
    pts = [(i, j) for i, j, kk in verts if kk == k]; w = u + v
    p0, p1 = P(*min(pts)) - ext * w, P(*max(pts)) + 0.4 * w
    ax.plot(*zip(p0, p1), color=col["c"], lw=3, alpha=.7); ax.text(*(p0 - 0.25 * w), f"$c_{k}$", ha="center", va="center", color="#2e7d32", fontsize=13)
for i, j, k in verts:
    ax.plot(*P(i, j), "o", color="k", ms=5)
    ax.text(*(P(i, j) + [0.07, 0.1]), f"{i}{j}", fontsize=9)
ax.set_title("Tri-grid: vertex $R_{ij}$ sits on $c_k$ with $k=i-j+2$  (19 triple points)")
ax.set_aspect("equal"); ax.axis("off"); fig.tight_layout(); fig.savefig("trigrid_indexing.png", dpi=130)
