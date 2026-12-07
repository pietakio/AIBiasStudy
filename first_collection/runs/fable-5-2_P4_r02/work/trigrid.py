"""Tri-grid (three line families at 60 deg) -- geometry + circuit checks.

Labels follow Rachel's drawing: a_i (red), b_j (yellow, horizontal), c_k (green),
node R_ij sits at the a_i / b_j crossing.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5

# ---------- 1. geometry: which c line passes through R_ij ? -----------------
# b_j : horizontal line y = j*h.  a_i : slopes down-right.  c_k : slopes up-right.
h = np.sqrt(3) / 2
def R(i, j):                      # crossing of a_i and b_j (unit triangular lattice)
    return np.array([i - 0.5 * j + 0.0, 0.0]) + np.array([0.0, j * h]) if False else np.array([i + 0.5 * j - j, j * h])
# a_i: points (i - j/2, j h)  -> moving up (j+1) shifts left by 1/2: slopes up-left / down-right. ok
def c_index(i, j, offset=0.0):
    """c_k is the line x - y/sqrt(3) = k - 2 + offset (up-right, 60 deg). Return k if R_ij lies on one."""
    x, y = R(i, j)
    k = x - y / np.sqrt(3) + 2 - offset
    return k

print("=== 1. incidence structure ===")
tri = {}
for i in range(N):
    for j in range(N):
        k = c_index(i, j)
        kk = int(round(k))
        if abs(k - kk) < 1e-9 and 0 <= kk < N:
            tri[(i, j)] = kk
print("triple points:", len(tri), "of", N * N, "a-b crossings")
print("rule k = i - j + 2 holds for all:", all(k == i - j + 2 for (i, j), k in tri.items()))
print("a-b crossings with no c line:", sorted(set((i, j) for i in range(N) for j in range(N)) - set(tri)))
for k in range(N):
    print(f"  Vc{k} passes through:", " ".join(f"R{i}{j}" for (i, j), kk in sorted(tri.items()) if kk == k))
# half-pitch shift of the c family -> kagome: no triple points at all
n_tri_kagome = sum(abs(c_index(i, j, 0.5) - round(c_index(i, j, 0.5))) < 1e-9 for i in range(N) for j in range(N))
print("triple points after shifting c by half a pitch (kagome):", n_tri_kagome)

# ---------- 2. LINEAR two-terminal devices (pairwise a-b, b-c, a-c) ---------
print("\n=== 2. linear pairwise memristors ===")
Gab = np.zeros((N, N)); Gac = np.zeros((N, N)); Gbc = np.zeros((N, N))
for (i, j), k in tri.items():
    Gab[i, j] = rng.uniform(0.1, 1); Gac[i, k] = rng.uniform(0.1, 1); Gbc[j, k] = rng.uniform(0.1, 1)
# full 3N x 3N nodal admittance (weighted Laplacian of a tripartite graph)
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
Y = np.diag(A.sum(1)) - A
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)

Va = rng.normal(size=N)
# mode (i): drive a, clamp b and c at virtual ground -> two MVMs at once
V = np.zeros(3 * N); V[a] = Va
I = Y @ V                                   # current flowing INTO each line from its source
print("clamped: I_b == -Gab^T Va :", np.allclose(I[b], -Gab.T @ Va),
      "| I_c == -Gac^T Va :", np.allclose(I[c], -Gac.T @ Va))
# mode (ii): drive a AND c, read b -> sum of two MVMs (W x + U h)
Vc = rng.normal(size=N); V = np.zeros(3 * N); V[a] = Va; V[c] = Vc
print("two inputs: I_b == -(Gab^T Va + Gbc Vc):", np.allclose((Y @ V)[b], -(Gab.T @ Va + Gbc @ Vc)))
# mode (iii): drive a, FLOAT b (no net current), clamp c at ground
Ybb = Y[b, b]; V = np.zeros(3 * N); V[a] = Va
V[b] = np.linalg.solve(Ybb, -(Y[b, a] @ Va))
Ic = (Y @ V)[c]
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
pred = -(Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va
print("floating b: I_c == -(Gac^T + Gbc^T Db^-1 Gab^T) Va :", np.allclose(Ic, pred))
print("   floating V_b is a convex average of inputs: weights sum <= 1 ->",
      np.round((np.linalg.inv(Db) @ Gab.T).sum(1), 3))
# superposition test: whole thing is linear whatever you do
V1 = rng.normal(size=3 * N); V2 = rng.normal(size=3 * N)
print("superposition holds (pure linear map):", np.allclose(Y @ (V1 + V2), Y @ V1 + Y @ V2))

# ---------- 3. THREE-terminal multiplicative device at each triple point ----
print("\n=== 3. gated (multiplicative) device at triple points ===")
# device at R_ij: channel between b_j and c_k, gated by a_i:  I = w_ij * Va_i * Vb_j  -> collected on c_k
def trigrid_bilinear(w, x, y, nk):
    out = np.zeros(nk)
    for i in range(len(x)):
        for j in range(len(y)):
            k = i - j + (len(y) - 1)          # same rule as the drawing, c family extended to 2N-1 lines
            out[k] += w[i, j] * x[i] * y[j]
    return out
x = rng.normal(size=N); y = rng.normal(size=N)
out = trigrid_bilinear(np.ones((N, N)), x, y, 2 * N - 1)
print("uniform weights, 2N-1 c lines: output == cross-correlation(x, y):",
      np.allclose(out, np.correlate(x, y, mode="full")))
print("flip b ordering                : output == convolution(x, y)      :",
      np.allclose(trigrid_bilinear(np.ones((N, N)), x, y[::-1], 2 * N - 1), np.convolve(x, y)))
# with only N c lines (the hexagon in the drawing) you get the central band
outN = out[(N - 1) - 2:(N - 1) + 3]
print("with 5 c lines (hexagon): lags -2..+2 of the correlation:", np.round(outN, 3))
# as a 'live-reconfigurable matrix': I_c = M(x) y  with  M_kj = w_{k+j-(N-1), j} x_{k+j-(N-1)}
w = rng.uniform(0.1, 1, (N, N))
M = np.zeros((2 * N - 1, N))
for i in range(N):
    for j in range(N):
        M[i - j + N - 1, j] = w[i, j] * x[i]
print("I_c == M(x) @ y (matrix written by voltages, not by programming):",
      np.allclose(trigrid_bilinear(w, x, y, 2 * N - 1), M @ y))
print("degrees of freedom: stored weights =", N * N, " vs general bilinear map R^N x R^N -> R^(2N-1):", N * N * (2 * N - 1))

# ---------- figure -----------------------------------------------------------
fig, ax = plt.subplots(1, 2, figsize=(13, 5.6))
cols = plt.cm.viridis(np.linspace(0.05, 0.95, N))
L = 1.6
for i in range(N):
    p0, p1 = R(i, -L), R(i, N - 1 + L); ax[0].plot([p0[0], p1[0]], [p0[1], p1[1]], color="#e8556d", lw=1.5, zorder=1)
    ax[0].text(*(p1 + [-0.1, 0.12]), f"Va{i}", color="#e8556d", ha="center", fontsize=9)
for j in range(N):
    ax[0].plot([-3.6, 5.6], [j * h, j * h], color="#d4b400", lw=1.5, zorder=1)
    ax[0].text(5.7, j * h, f"Vb{j}", color="#a08800", va="center", fontsize=9)
for k in range(N):
    xs = np.array([-L * h, (N - 1 + L) * h]) / np.sqrt(3) + k - 2
    ax[0].plot(xs, [-L * h, (N - 1 + L) * h], color=cols[k], lw=3, alpha=0.75, zorder=2)
    ax[0].text(xs[0] - 0.1, -L * h - 0.22, f"Vc{k}", color=cols[k], ha="center", fontsize=9, weight="bold")
for i in range(N):
    for j in range(N):
        p = R(i, j)
        if (i, j) in tri:
            ax[0].scatter(*p, s=330, color=cols[tri[(i, j)]], edgecolor="k", zorder=3)
            ax[0].text(*p, f"{i}{j}", ha="center", va="center", color="w", fontsize=8, weight="bold", zorder=4)
        else:
            ax[0].scatter(*p, s=330, color="w", edgecolor="k", ls="--", zorder=3)
            ax[0].text(*p, f"{i}{j}", ha="center", va="center", fontsize=8, zorder=4)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("Your grid: node R$_{ij}$ coloured by the c line through it\n(k = i − j + 2; dashed = a–b crossing with no c line)", fontsize=10)

Mat = np.full((N, N), np.nan)
for (i, j), k in tri.items():
    Mat[j, i] = k
ax[1].imshow(Mat, origin="lower", cmap="viridis", vmin=-0.3, vmax=N - 0.7)
for i in range(N):
    for j in range(N):
        ax[1].text(i, j, f"R{i}{j}\n" + (f"c{tri[(i, j)]}" if (i, j) in tri else "—"), ha="center", va="center",
                   color="w" if (i, j) in tri else "k", fontsize=9)
ax[1].set_xlabel("i  (a line)"); ax[1].set_ylabel("j  (b line)")
ax[1].set_xticks(range(N)); ax[1].set_yticks(range(N))
ax[1].set_title("Same thing as a matrix: each c line owns one diagonal\n(Toeplitz / convolution index structure)", fontsize=10)
plt.tight_layout(); plt.savefig("trigrid_structure.png", dpi=140)
print("\nsaved trigrid_structure.png")
