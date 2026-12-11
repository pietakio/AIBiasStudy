"""Tri-grid crossbar: index structure + two operating modes, checked numerically."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
rng = np.random.default_rng(0)
N = 5; off = (N - 1) // 2

# --- 1. Geometry: which (a_i, b_j) crossings also sit on a c-wire? -------------
triple = [(i, j, i - j + off) for i in range(N) for j in range(N) if 0 <= i - j + off < N]
orphan = [(i, j) for i in range(N) for j in range(N) if not 0 <= i - j + off < N]
print(f"triple points: {len(triple)}   a-b crossings with no c-wire: {orphan}")

# --- 2. Linear two-terminal devices on every pairwise crossing (K_{N,N,N}) -----
Gab, Gbc, Gac = (rng.uniform(0.1, 1, (N, N)) for _ in range(3))
Z = np.zeros((N, N))
W = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(W.sum(1)) - W                      # 15x15 network Laplacian, I = L V
A, B, C = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)
Va = rng.normal(size=N)

# 2a. all wires clamped, c driven with -Va, b at virtual ground -> signed weights
V = np.concatenate([Va, np.zeros(N), -Va])
print("signed-weight MVM  ok:", np.allclose(-(L @ V)[B], (Gab - Gbc.T).T @ Va))

# 2b. b floating (no net current), a driven, c grounded -> Schur complement
Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)
Ic = -(L @ np.concatenate([Va, Vb, np.zeros(N)]))[C]
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Geff = Gac + Gab @ np.linalg.inv(Db) @ Gbc      # direct path + path through hidden layer
print("floating-layer Schur ok:", np.allclose(Ic, Geff.T @ Va),
      "| Vb inside [min,max] of drives:", Vb.min() >= min(Va.min(), 0), Vb.max() <= max(Va.max(), 0))

# --- 3. Multiplying 3-terminal device at each triple point ---------------------
a, b = rng.normal(size=N), rng.normal(size=N)
Ic = np.zeros(N)
for i, j, k in triple: Ic[k] += a[i] * b[j]     # uniform weights
full = np.correlate(a, b, "full")               # lags -(N-1)..(N-1)
print("c-currents == cross-correlation, lags -2..2:", np.allclose(Ic, full[N-1-off:N+off]))

c = rng.normal(size=N)                          # c as *kernel*: a -> b map
M = np.zeros((N, N))
for i, j, k in triple: M[j, i] += c[k]
print("a->b matrix set by c voltages (Toeplitz):\n", np.round(M, 2))

# --- figure --------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.5, 6))
P = lambda i, j: (i - j / 2, j * np.sqrt(3) / 2)
ext = 1.3
for i in range(N):
    (x0, y0), (x1, y1) = P(i, -ext), P(i, N - 1 + ext); ax.plot([x0, x1], [y0, y1], color="#e4572e", lw=2, zorder=1)
    ax.text(x1 - .1, y1 + .12, f"a{i}", color="#e4572e", ha="center")
for j in range(N):
    ax.plot([P(0, j)[0] - ext, P(N - 1, j)[0] + ext], [P(0, j)[1]] * 2, color="#d4a017", lw=2, zorder=1)
    ax.text(P(N - 1, j)[0] + ext + .1, P(0, j)[1], f"b{j}", color="#d4a017", va="center")
cm = plt.cm.viridis
for k in range(N):
    pts = [P(i, j) for i, j, kk in triple if kk == k]
    d = np.array([.5, np.sqrt(3) / 2]) * ext
    p0, p1 = np.array(pts[0]) - d, np.array(pts[-1]) + d
    ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color="#3a9d5d", lw=2, zorder=1)
    ax.text(p0[0] - .1, p0[1] - .2, f"c{k}\nlag {k-off:+d}", color="#3a9d5d", ha="center", va="top", fontsize=8)
for i, j, k in triple:
    ax.scatter(*P(i, j), s=330, color=cm(k / (N - 1)), edgecolor="k", zorder=3)
    ax.text(*P(i, j), f"{i}{j}", ha="center", va="center", fontsize=8, color="w" if k < 3 else "k", zorder=4)
for i, j in orphan:
    ax.scatter(*P(i, j), s=330, color="white", edgecolor="grey", ls="--", zorder=3)
    ax.text(*P(i, j), f"{i}{j}", ha="center", va="center", fontsize=8, color="grey", zorder=4)
ax.set_title("Tri-grid: node (i,j) sits on c-wire k = i − j + 2\n(colour = which diagonal of R the c-wire collects)")
ax.set_aspect("equal"); ax.axis("off"); fig.tight_layout(); fig.savefig("trigrid_index_structure.png", dpi=150)
