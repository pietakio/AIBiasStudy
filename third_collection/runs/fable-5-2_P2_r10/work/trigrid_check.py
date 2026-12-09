"""Numerical checks for a three-family (a, b, c) triangular crossbar.

Index convention read off the sketch: node R_ij (a_i crossing b_j) lies on c_k
with k = i - j + m, m = (N-1)/2.  N = 5 lines per family.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5
m = (N - 1) // 2

# ---------- 1. incidence structure ----------
triple = [(i, j, i - j + m) for i in range(N) for j in range(N) if 0 <= i - j + m < N]
pair_only = [(i, j) for i in range(N) for j in range(N) if not 0 <= i - j + m < N]
print(f"1. triple points: {len(triple)}  (3m^2+3m+1 = {3*m*m+3*m+1});"
      f" a-b crossings with no c line: {len(pair_only)} -> {pair_only}")

# ---------- 2. linear two-terminal devices, delta at each triple point ----------
Gab = np.zeros((N, N)); Gac = np.zeros((N, N)); Gbc = np.zeros((N, N))
for i, j, k in triple:
    Gab[i, j], Gac[i, k], Gbc[j, k] = rng.uniform(0.1, 1.0, 3)
print("2. support of each pair matrix (hexagon only):\n", (Gab > 0).astype(int))

# full 3N-terminal conductance (Laplacian) matrix
Z = np.zeros((N, N))
W = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(W.sum(1)) - W
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)

# 2a. c at virtual ground, a and b driven: current collected on c
x, y = rng.normal(size=N), rng.normal(size=N)
V = np.concatenate([x, y, np.zeros(N)])
Ic = -(L @ V)[c]                      # current flowing into the c-line amplifiers
print("2a. I_c = Gac^T Va + Gbc^T Vb :", np.allclose(Ic, Gac.T @ x + Gbc.T @ y))

# 2b. differential drive Vb = -Va gives signed weights from one array
V = np.concatenate([x, -x, np.zeros(N)])
print("2b. Vb=-Va -> I_c = (Gac-Gbc)^T x :", np.allclose(-(L @ V)[c], (Gac - Gbc).T @ x))

# 2c. b floating: Kron reduction / Schur complement
Db = np.diag(L[b, b].diagonal())
Vc = rng.normal(size=N)
Vb = np.linalg.solve(L[b, b], -(L[b, a] @ x + L[b, c] @ Vc))
P = np.linalg.solve(Db, np.hstack([Gab.T, Gbc]))
print("2c. floating b: V_b = row-stochastic average of (Va,Vc):",
      np.allclose(Vb, P @ np.concatenate([x, Vc])), "| row sums", P.sum(1).round(12))
Leff = L[np.r_[a, c]][:, np.r_[a, c]] - L[np.r_[a, c]][:, b] @ np.linalg.solve(L[b, b], L[b][:, np.r_[a, c]])
print("    effective a->c transfer = Gac + Gab Db^-1 Gbc :",
      np.allclose(-Leff[:N, N:], Gac + Gab @ np.linalg.solve(Db, Gbc)))
print("    induced a-a coupling (absent in bare array) = Gab Db^-1 Gab^T, max offdiag:",
      np.abs(Leff[:N, :N] - np.diag(np.diag(Leff[:N, :N]))).max().round(3))

# 2d. op-amps null the c-line currents by driving b: one-step B^-1 A x
Vb_fb = -np.linalg.solve(Gbc.T, Gac.T @ x)
V = np.concatenate([x, Vb_fb, np.zeros(N)])
print("2d. feedback solution nulls I_c:", np.allclose((L @ V)[c], 0),
      "| cond(Gbc) =", np.linalg.cond(Gbc).round(1))

# 2e. star node (one internal node, three devices) == delta node
ga, gb, gc = rng.uniform(0.1, 1, 3)
Ls = np.array([[ga, 0, 0, -ga], [0, gb, 0, -gb], [0, 0, gc, -gc], [-ga, -gb, -gc, ga + gb + gc]])
Lred = Ls[:3, :3] - np.outer(Ls[:3, 3], Ls[3, :3]) / Ls[3, 3]
s = ga + gb + gc
print("2e. star->delta: G_ab = ga*gb/(ga+gb+gc):", np.isclose(-Lred[0, 1], ga * gb / s))

# ---------- 3. multiplicative (three-terminal / mixing) node ----------
Ik = np.zeros(N)
for i, j, k in triple:
    Ik[k] += x[i] * y[j]
full = np.correlate(x, y, "full")          # lags -(N-1)..(N-1)
print("3. uniform bilinear nodes: I_c = central lags of cross-correlation(x,y):",
      np.allclose(Ik, full[N - 1 - m:N + m]))
# reversing the b index turns it into a convolution = polynomial product coefficients
Ik2 = np.zeros(N)
for i, j, k in triple:
    Ik2[k] += x[i] * y[N - 1 - j]
print("   relabel j -> N-1-j: I_c = middle coefficients of polynomial product:",
      np.allclose(Ik2, np.convolve(x, y)[m:m + N]))

# ---------- figure ----------
ea = np.array([1.0, 0.0]); eb = np.array([0.5, np.sqrt(3) / 2])   # lattice basis
pos = lambda i, j: i * ea + (j - 0) * (eb - ea) + j * 0 * ea     # b rows go up, a index along the row
fig, ax = plt.subplots(figsize=(7, 6.5))
def P2(i, j):                       # node position: row j (b line), a index i
    return np.array([i - 0.5 * j, j * np.sqrt(3) / 2])
ext = 1.2
for j in range(N):                  # b lines (horizontal)
    p, q = P2(-1.5 + 0.5 * j * 0, j), P2(N + 0.5, j)
    ax.plot([-3.2, 5.2], [p[1], p[1]], color="goldenrod", lw=2, zorder=1)
    ax.text(5.3, p[1], f"b{j}", va="center")
for i in range(N):                  # a lines: fixed i, varying j
    p, q = P2(i, -ext), P2(i, N - 1 + ext)
    ax.plot([p[0], q[0]], [p[1], q[1]], color="crimson", lw=2, zorder=1)
    ax.text(q[0] - 0.1, q[1] + 0.1, f"a{i}", ha="right")
for k in range(N):                  # c lines: i - j = k - m
    pts = [P2(k - m + j, j) for j in (-ext, N - 1 + ext)]
    ax.plot([pts[0][0], pts[1][0]], [pts[0][1], pts[1][1]], color="seagreen", lw=2, zorder=1)
    ax.text(pts[0][0] - 0.1, pts[0][1] - 0.25, f"c{k}", ha="right")
for i, j, k in triple:
    ax.plot(*P2(i, j), "ko", ms=9, zorder=3)
    ax.text(*(P2(i, j) + [0.08, 0.12]), f"{i}{j}{k}", fontsize=8, zorder=4)
for i, j in pair_only:
    ax.plot(*P2(i, j), "o", mfc="white", mec="k", ms=9, zorder=3)
    ax.text(*(P2(i, j) + [0.08, 0.12]), f"{i}{j}", fontsize=8)
ax.set_title("Tri-grid incidence, N=5: filled = triple point (i j k), k = i - j + 2;\n"
             "open = a-b crossing with no c line")
ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout(); fig.savefig("/home/rachel/AIWork/work/trigrid_incidence.png", dpi=150)
