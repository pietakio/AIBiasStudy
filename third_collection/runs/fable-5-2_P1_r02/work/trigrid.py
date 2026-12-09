"""Tri-grid (three wire families on a triangular lattice) -- sanity checks.

Indexing follows the sketch: a_i (red), b_j (yellow, horizontal), c_k (green).
Lattice point (m, n) = m*e1 + n*e2 with R00 at the origin:
    a index i = m + n,   b index j = n,   c index k = m + 2
so a triple point exists iff  k = i - j + 2  lies in 0..N-1.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
OFF = (N - 1) // 2
rng = np.random.default_rng(0)

# ---------- 1. geometry ----------
triple = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
double = [(i, j) for i in range(N) for j in range(N) if not 0 <= i - j + OFF < N]
print(f"triple points: {len(triple)}   a-b-only crossings: {len(double)} -> {double}")
for k in range(N):
    print(f"  c{k} passes through", [f"R{i}{j}" for (i, j, kk) in triple if kk == k])

# ---------- 2. ohmic two-terminal devices (a delta of 3 memristors per node) ----------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in triple:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1, 3)
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(A.sum(1)) - A                      # weighted Laplacian, I = L V
x, y = rng.normal(size=N), rng.normal(size=N)
z0 = np.zeros(N)
I = lambda va, vb, vc: L @ np.concatenate([va, vb, vc])
cross = I(x, y, z0) - I(x, z0, z0) - I(z0, y, z0)
print("\n[ohmic] symmetric L:", np.allclose(L, L.T),
      "| cross term between two driven families:", np.abs(cross).max())

# floating middle family b, drive a, read c at virtual ground
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
vb = np.linalg.solve(Db, Gab.T @ x)            # KCL on floating b lines
Ic_direct = -(I(x, vb, z0)[2 * N:])            # current flowing into the c amps
Geff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("[ohmic] floating-b readout equals (Gac + Gab Db^-1 Gbc)^T x:",
      np.allclose(Ic_direct, Geff @ x))

# ---------- 3. multiplying three-terminal node: I = w * g(V_gate) * V_drain ----------
def read_a(w, xb, yc):   # drive b, gate c, sum currents on a
    out = np.zeros(N)
    for i, j, k in triple:
        out[i] += w[j, k] * xb[j] * yc[k]
    return out

def read_b(w, xa, yc):   # drive a, gate c, sum currents on b
    out = np.zeros(N)
    for i, j, k in triple:
        out[j] += w[j, k] * xa[i] * yc[k]
    return out

w1 = np.ones((N, N))
print("\n[gated, uniform w] read a == np.convolve(x, y, 'same'):",
      np.allclose(read_a(w1, x, y), np.convolve(x, y, "same")))
print("[gated, uniform w] read b == np.correlate(x, y, 'same'):",
      np.allclose(read_b(w1, x, y), np.correlate(x, y, "same")))

# gate lines address DIAGONALS of the a-b matrix
M = np.zeros((N, N))
for i, j, k in triple:
    M[i, j] = y[k]
print("[gated] effective a<-b matrix is Toeplitz (each c line = one diagonal):",
      all(np.allclose(np.diag(M, d), y[OFF - d]) for d in range(-OFF, OFF + 1)))

# stencil example: kernel [1,-2,1] on the c lines -> discrete Laplacian of the b vector
kern = np.zeros(N); kern[OFF - 1:OFF + 2] = [1, -2, 1]
f = np.arange(N, dtype=float) ** 2
print("[gated] kernel [1,-2,1] applied to f=j^2 :", read_a(w1, f, kern), "(interior = 2)")

# ---------- figure ----------
e1, e2 = np.array([1, 0]), np.array([0.5, np.sqrt(3) / 2])
P = lambda i, j: (i - j) * e1 + j * e2
fig, ax = plt.subplots(1, 2, figsize=(12, 5.2))
col = dict(a="tab:red", b="goldenrod", c="tab:green")
for i in range(N):
    p, q = P(i, -0.9), P(i, N - 0.1); ax[0].plot(*zip(p, q), color=col["a"], lw=2)
    ax[0].text(*(q + [-0.1, 0.12]), f"a{i}", color=col["a"], ha="center")
for j in range(N):
    p, q = P(j - OFF - 0.9, j), P(j + OFF + 0.9 + (N - 1 - j) * 0.5, j)
    ax[0].plot(*zip(p, q), color=col["b"], lw=2); ax[0].text(*(q + [0.1, 0]), f"b{j}", color=col["b"], va="center")
for k in range(N):
    js = [j for (i, j, kk) in triple if kk == k]
    p, q = P(min(js) + k - OFF - 0.9, min(js) - 0.9), P(max(js) + k - OFF + 0.9, max(js) + 0.9)
    ax[0].plot(*zip(p, q), color=col["c"], lw=2); ax[0].text(*(p + [-0.1, -0.2]), f"c{k}", color=col["c"], ha="center")
for i, j, k in triple:
    ax[0].plot(*P(i, j), "ko", ms=5); ax[0].text(*(P(i, j) + [0.07, 0.1]), f"{i}{j}{k}", fontsize=8)
for i, j in double:
    ax[0].plot(*P(i, j), "o", mfc="w", mec="k", ms=5)
ax[0].set_title("triple points labelled (i j k):  k = i - j + 2"); ax[0].set_aspect("equal"); ax[0].axis("off")
K = np.full((N, N), np.nan)
for i, j, k in triple:
    K[i, j] = k
im = ax[1].imshow(K, cmap="viridis")
for i in range(N):
    for j in range(N):
        ax[1].text(j, i, "–" if np.isnan(K[i, j]) else f"c{int(K[i, j])}", ha="center", va="center", color="w" if not np.isnan(K[i, j]) else "k")
ax[1].set_xlabel("b index j"); ax[1].set_ylabel("a index i")
ax[1].set_title("which c line touches element (i, j) of the a–b matrix")
plt.tight_layout(); plt.savefig("trigrid_structure.png", dpi=130)
print("\nsaved trigrid_structure.png")
