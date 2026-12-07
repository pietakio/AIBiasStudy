"""Tri-grid crossbar: geometry check + two operating modes.

Labelling follows Rachel's sketch: R_ij sits where a-line i crosses b-line j.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
h = np.sqrt(3) / 2
rng = np.random.default_rng(0)

# ---------- 1. geometry: which c-line passes through each a/b crossing? ----------
# b_j : y = j*h (horizontal).  a_i : runs down-right, hits b_0 at x = i.
# c_k : runs up-right, hits b_0 at x = k - 2  (so c_2 passes through R_00).
def R(i, j):
    return np.array([i - j / 2, j * h])

def dist_to_c(p, k):
    p0 = np.array([k - 2.0, 0.0])
    d = np.array([0.5, h])                      # unit vector along c
    r = p - p0
    return abs(r[0] * d[1] - r[1] * d[0])

K = -np.ones((N, N), dtype=int)                 # K[i,j] = c index at R_ij, -1 if none
for i in range(N):
    for j in range(N):
        hits = [k for k in range(N) if dist_to_c(R(i, j), k) < 1e-9]
        assert len(hits) <= 1
        if hits:
            K[i, j] = hits[0]

triple = [(i, j, K[i, j]) for i in range(N) for j in range(N) if K[i, j] >= 0]
print("a/b crossings:", N * N, "| triple points:", len(triple),
      "| a/b-only corners:", N * N - len(triple))
print("index rule k = i - j + 2 holds at every triple point:",
      all(k == i - j + 2 for i, j, k in triple))
print("K[i,j] (rows i, cols j; -1 = no c-line):\n", K)

# ---------- 2. mode A: two-terminal memristors between each pair of layers ----------
# one a-b, one b-c and one a-c device per triple point (a-b only at the corners)
Gab = rng.uniform(0.1, 1, (N, N))
Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in triple:
    Gbc[j, k] = rng.uniform(0.1, 1)
    Gac[i, k] = rng.uniform(0.1, 1)
print("\nMode A devices:", N * N + 2 * len(triple),
      "| a-c pairs covered:", int((Gac > 0).sum()), "of", N * N,
      "| b-c pairs covered:", int((Gbc > 0).sum()), "of", N * N)

# full nodal analysis: drive a, ground c, leave b floating
n = 3 * N
L = np.zeros((n, n))
def stamp(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i in range(N):
    for j in range(N):
        stamp(i, N + j, Gab[i, j])
        if Gbc[i, j]: stamp(N + i, 2 * N + j, Gbc[i, j])
        if Gac[i, j]: stamp(i, 2 * N + j, Gac[i, j])
Va = rng.uniform(-1, 1, N)
ib = slice(N, 2 * N)
Vb = np.linalg.solve(L[ib, ib], -L[ib, :N] @ Va)      # KCL on floating b-lines
V = np.concatenate([Va, Vb, np.zeros(N)])
Ic_net = -(L @ V)[2 * N:]                             # current flowing into c-lines
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Ic_formula = (Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va
print("floating-b network == (Gac + Gab Db^-1 Gbc)^T Va :",
      np.allclose(Ic_net, Ic_formula))

# ---------- 3. mode B: three-terminal device, c-line is the gate ----------
# linear-regime transistor-like element: I = w * Vgate * (Va - Vb), b at virtual ground
def gated(a, c, W=None):
    W = np.ones((N, N)) if W is None else W
    Ib = np.zeros(N)
    for i, j, k in triple:
        Ib[j] += W[i, j] * c[k] * a[i]
    return Ib

a = rng.uniform(-1, 1, N); c = rng.uniform(-1, 1, N)
print("\nMode B, unit weights: I_b == np.correlate(a, c, 'same') :",
      np.allclose(gated(a, c), np.correlate(a, c, "same")))
T = np.array([[c[K[i, j]] if K[i, j] >= 0 else 0 for j in range(N)] for i in range(N)])
print("equivalently I_b = T(c)^T a with T a banded Toeplitz matrix:",
      np.allclose(gated(a, c), T.T @ a))
# reverse the numbering of the c-lines -> true convolution (polynomial product, middle terms)
print("c-lines renumbered backwards -> np.convolve(a, c)[2:7]      :",
      np.allclose(gated(a, c[::-1]), np.convolve(a, c)[2:7]))
W = rng.uniform(0.1, 1, (N, N))
print("with stored weights: I_b = (W o T(c))^T a                   :",
      np.allclose(gated(a, c, W), (W * T).T @ a))

# ---------- figure ----------
cols = plt.cm.viridis(np.linspace(0.05, 0.95, N))
fig, ax = plt.subplots(1, 2, figsize=(11, 5))
for j in range(N):
    ax[0].plot([-3.2, 4.8], [j * h] * 2, color="goldenrod", lw=1.5, zorder=1)
    ax[0].text(4.9, j * h, f"b{j}", va="center")
for i in range(N):
    p, q = R(i, -1.2), R(i, 5.2)
    ax[0].plot([p[0], q[0]], [p[1], q[1]], color="crimson", lw=1.5, zorder=1)
    ax[0].text(q[0] - 0.1, q[1] + 0.08, f"a{i}", ha="center")
for k in range(N):
    p0 = np.array([k - 2.0, 0.0]); d = np.array([0.5, h])
    p, q = p0 - 1.3 * d, p0 + 5.3 * d
    ax[0].plot([p[0], q[0]], [p[1], q[1]], color=cols[k], lw=3, zorder=2)
    ax[0].text(p[0] - 0.05, p[1] - 0.22, f"c{k}", ha="center", color=cols[k])
for i in range(N):
    for j in range(N):
        x, y = R(i, j)
        ax[0].scatter(x, y, s=260, zorder=3, edgecolor="k",
                      color=cols[K[i, j]] if K[i, j] >= 0 else "white")
        ax[0].text(x, y, f"{i}{j}", ha="center", va="center", fontsize=7, zorder=4,
                   color="w" if 0 <= K[i, j] < 3 else "k")
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("Tri-grid: node R_ij coloured by the c-line through it")

for i in range(N):
    for j in range(N):
        k = K[i, j]
        ax[1].add_patch(plt.Rectangle((j, N - 1 - i), 1, 1, ec="k",
                                      fc=cols[k] if k >= 0 else "white"))
        ax[1].text(j + .5, N - .5 - i, f"c{k}" if k >= 0 else "–", ha="center",
                   va="center", color="w" if 0 <= k < 3 else "k")
ax[1].set_xlim(0, N); ax[1].set_ylim(0, N); ax[1].set_aspect("equal")
ax[1].set_xticks(np.arange(N) + .5); ax[1].set_xticklabels([f"b{j}" for j in range(N)])
ax[1].set_yticks(np.arange(N) + .5); ax[1].set_yticklabels([f"a{i}" for i in range(N)][::-1])
ax[1].set_title("Same thing as a matrix: each c-line owns one diagonal\n(k = i − j + 2, banded Toeplitz)")
plt.tight_layout(); plt.savefig("trigrid_structure.png", dpi=150)
print("\nsaved trigrid_structure.png")
