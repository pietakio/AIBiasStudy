"""Tri-grid crossbar sanity checks + a picture of the geometry I'm assuming.

Geometry: three wire families A, B, C at 0/60/120 degrees on a rhombus patch.
A_i and B_j cross at site (i, j); the C wire through that site is k = i + j.
So n A-wires, n B-wires, 2n-1 C-wires, n^2 triple points.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
n = 5
nc = 2 * n - 1

# ---- 1. incidence structure of the patch ---------------------------------
sites = [(i, j, i + j) for i in range(n) for j in range(n)]
AB = np.zeros((n, n), int); BC = np.zeros((n, nc), int); AC = np.zeros((n, nc), int)
for i, j, k in sites:
    AB[i, j] += 1; BC[j, k] += 1; AC[i, k] += 1
print("sites:", len(sites), " (n^2 =", n * n, ", a full 3-tensor would need", n * n * nc, ")")
print("every A-B pair crosses exactly once:", (AB == 1).all())
print("B-C pairs that cross: %d of %d" % (BC.sum(), BC.size), "| max multiplicity", BC.max())
print("A-C pairs that cross: %d of %d" % (AC.sum(), AC.size), "| max multiplicity", AC.max())

# ---- 2. passive two-terminal devices: full nodal solve vs closed form ----
G_AB = rng.uniform(0.1, 1, (n, n)) * AB
G_BC = rng.uniform(0.1, 1, (n, nc)) * BC
G_AC = rng.uniform(0.1, 1, (n, nc)) * AC
N = n + n + nc
W = np.zeros((N, N))
a, b, c = slice(0, n), slice(n, 2 * n), slice(2 * n, N)
W[a, b] = G_AB; W[b, c] = G_BC; W[a, c] = G_AC
W = W + W.T
L = np.diag(W.sum(1)) - W                      # weighted graph Laplacian

V_A = rng.normal(size=n)
# A driven, C at virtual ground, B floating  ->  solve KCL on the B nodes
V_B = np.linalg.solve(L[b, b], -L[b, a] @ V_A)
V = np.concatenate([V_A, V_B, np.zeros(nc)])
I_C = -(L @ V)[c]                              # current collected by each C wire

D_B = G_AB.sum(0) + G_BC.sum(1)                # total conductance hanging on each B wire
W_eff = G_AC.T + G_BC.T @ np.diag(1 / D_B) @ G_AB.T
print("\nfloating-B mode: I_C == (G_AC^T + G_BC^T D_B^-1 G_AB^T) V_A :",
      np.allclose(I_C, W_eff @ V_A))
print("V_B is a convex-style average (weights sum to <= 1):",
      np.allclose(V_B, (G_AB.T @ V_A) / D_B))

# ---- 3. three-terminal (gated / multiplying) device at each triple point ---
x, y = rng.normal(size=n), rng.normal(size=n)
# gate on A_i, drain on B_j, source on C_k (virtual ground): I ~ x_i * y_j into wire k
I_conv = np.zeros(nc)
for i, j, k in sites:
    I_conv[k] += x[i] * y[j]
print("\nmultiplier at each site, read out on C: equals np.convolve(x, y):",
      np.allclose(I_conv, np.convolve(x, y)))

# gate on C_k, signal in on A_i, read out on B_j: I_j = sum_i x_i * g_{i+j}
g = rng.normal(size=nc)
I_corr = np.zeros(n)
for i, j, k in sites:
    I_corr[j] += x[i] * g[k]
H = np.array([[g[i + j] for j in range(n)] for i in range(n)])   # Hankel matrix
print("gate on C, read out on B: equals Hankel(g)^T x :", np.allclose(I_corr, H.T @ x))
print("                          equals correlate(g, x):",
      np.allclose(I_corr, np.correlate(g, x, mode="valid")))

# ---- 4. figure -------------------------------------------------------------
e1 = np.array([1.0, 0.0]); e2 = np.array([0.5, np.sqrt(3) / 2])
P = lambda i, j: i * e2 + j * e1               # A wires run along e1, B wires along e2
fig, ax = plt.subplots(figsize=(8, 5.2))
ext = 0.6
for i in range(n):                             # A family (horizontal)
    p, q = P(i, -ext), P(i, n - 1 + ext)
    ax.plot(*zip(p, q), color="#c0392b", lw=2.2, zorder=1)
    ax.text(*(p - [0.25, 0]), f"A{i}", color="#c0392b", ha="right", va="center", fontsize=9)
for j in range(n):                             # B family (60 deg)
    p, q = P(-ext, j), P(n - 1 + ext, j)
    ax.plot(*zip(p, q), color="#2471a3", lw=2.2, zorder=2)
    ax.text(*(p - [0.05, 0.22]), f"B{j}", color="#2471a3", ha="center", va="top", fontsize=9)
d = e1 - e2                                    # C family (120 deg), k = i + j
for k in range(nc):
    pts = [P(i, k - i) for i in range(n) if 0 <= k - i < n]
    p, q = pts[0] + ext * d, pts[-1] - ext * d
    ax.plot(*zip(p, q), color="#1e8449", lw=2.2, zorder=3)
    ax.text(*(p + 0.22 * d), f"C{k}", color="#1e8449", ha="center", va="center", fontsize=9)
xy = np.array([P(i, j) for i in range(n) for j in range(n)])
ax.scatter(xy[:, 0], xy[:, 1], s=70, color="#f4d03f", edgecolor="k", zorder=5)
ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Assumed tri-grid: wires A$_i$, B$_j$, C$_k$ meet where k = i + j\n"
             f"{n}+{n}+{nc} wires, {n*n} triple points (yellow)", fontsize=11)
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid_assumed_geometry.png", dpi=160)
print("\nsaved trigrid_assumed_geometry.png")
