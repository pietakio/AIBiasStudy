"""Tri-grid (three wire families at 60 deg) -- index structure and circuit checks.
Indexing follows the sketch: R_ij = crossing of a_i and b_j; c_k runs up-right."""
import numpy as np, itertools
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5; S = (N - 1) // 2            # c_k passes through (i,j) with k = i - j + S
rng = np.random.default_rng(0)
kof = lambda i, j: i - j + S
hexv = [(i, j) for i in range(N) for j in range(N) if 0 <= kof(i, j) < N]
print("a-b crossings:", N * N, "| triple points (hexagon):", len(hexv))

# ---------- 1. linear two-terminal devices, pairwise at each triple point ----------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j in hexv:
    k = kof(i, j)
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1, 3)

def laplacian(Gab, Gbc, Gac):
    n = Gab.shape[0]; W = np.zeros((3 * n, 3 * n))
    W[:n, n:2*n] = Gab; W[n:2*n, 2*n:] = Gbc; W[:n, 2*n:] = Gac
    W = W + W.T
    return np.diag(W.sum(1)) - W
Y = laplacian(Gab, Gbc, Gac)
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
Va = rng.normal(size=N)

# Mode 1: drive a, hold b and c at virtual ground -> two MVMs at once
V = np.zeros(3 * N); V[A] = Va; I = Y @ V
print("Mode 1  I_b = -Gab^T Va :", np.allclose(I[B], -Gab.T @ Va),
      "| I_c = -Gac^T Va :", np.allclose(I[C], -Gac.T @ Va))

# Mode 2: drive a, ground c, float b (zero net current) -> Schur complement
Vb = np.linalg.solve(Y[B, B], -Y[B, A] @ Va)
V = np.zeros(3 * N); V[A] = Va; V[B] = Vb; I = Y @ V
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
pred = -(Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va
print("Mode 2  I_c = -(Gac^T + Gbc^T Db^-1 Gab^T) Va :", np.allclose(I[C], pred),
      "| b floating:", np.allclose(I[B], 0))

# Mode 3: b forced to zero current AND zero volts by feedback on a; c is input
Vc = rng.normal(size=N)                      # needs Gab invertible (it is banded here)
Va_fb = np.linalg.solve(Gab.T, -Gbc @ Vc)
V = np.zeros(3 * N); V[A] = Va_fb; V[C] = Vc
print("Mode 3  Va = -(Gab^T)^-1 Gbc Vc gives I_b = 0 :", np.allclose((Y @ V)[B], 0))

# ---------- 2. gated three-terminal device: channel a-b, gate c ----------
w = np.zeros((N, N))
for i, j in hexv: w[i, j] = 1.0
a = rng.normal(size=N); c = rng.normal(size=N)
Ib = np.array([sum(w[i, j] * a[i] * c[kof(i, j)] for i in range(N) if (i, j) in hexv)
               for j in range(N)])
print("Gated, uniform w: I_b == correlate(a, c, 'same') :",
      np.allclose(Ib, np.correlate(a, c, "same")))
# full (untruncated) version: parallelogram of N^2 crossings, 2N-1 gate lines
c2 = rng.normal(size=2 * N - 1)
Ib2 = np.array([sum(a[i] * c2[i - j + N - 1] for i in range(N)) for j in range(N)])
T = np.array([[c2[i - j + N - 1] for j in range(N)] for i in range(N)])
print("Full version: I_b == T(c)^T a with T Toeplitz :", np.allclose(Ib2, T.T @ a))

# ---------- 3. sneak paths: read one device, all other lines floating ----------
def reff(L, p, q):
    Li = np.linalg.pinv(L); return Li[p, p] + Li[q, q] - 2 * Li[p, q]
g = 1.0
ones = np.zeros((N, N)); 
for i, j in hexv: ones[i, j] = g
Lbi = laplacian(ones, np.zeros((N, N)), np.zeros((N, N)))[:2*N, :2*N]
o_bc = np.zeros((N, N)); o_ac = np.zeros((N, N))
for i, j in hexv: o_bc[j, kof(i, j)] = g; o_ac[i, kof(i, j)] = g
Ltri = laplacian(ones, o_bc, o_ac)
i0 = j0 = S
print("Apparent G of centre device (true = 1): two-family, same mask: %.3f | tri-grid: %.3f"
      % (1 / reff(Lbi, i0, N + j0), 1 / reff(Ltri, i0, N + j0)))

# ---------- figure ----------
P = lambda i, j: np.array([i - j / 2, j * np.sqrt(3) / 2])
fig, ax = plt.subplots(figsize=(7, 6.2))
e = 1.2
for i in range(N):
    p, q = P(i, 0), P(i, N - 1); d = (q - p) / np.linalg.norm(q - p)
    ax.plot(*zip(p - e * d, q + e * d), color="crimson", lw=1.6)
    ax.text(*(q + (e + .25) * d), f"$a_{i}$", color="crimson", ha="center")
for j in range(N):
    p, q = P(0, j), P(N - 1, j); d = np.array([1, 0])
    ax.plot(*zip(p - e * d, q + e * d), color="goldenrod", lw=1.6)
    ax.text(*(q + (e + .3) * d), f"$b_{j}$", color="darkgoldenrod", va="center")
for k in range(N):
    pts = [P(i, j) for i, j in hexv if kof(i, j) == k]
    p, q = min(pts, key=lambda t: t[1]), max(pts, key=lambda t: t[1])
    d = (q - p) / np.linalg.norm(q - p)
    ax.plot(*zip(p - e * d, q + e * d), color="seagreen", lw=1.6)
    ax.text(*(p - (e + .3) * d), f"$c_{k}$", color="seagreen", ha="center")
for i in range(N):
    for j in range(N):
        x, y = P(i, j); inh = (i, j) in hexv
        ax.plot(x, y, "o", color="k" if inh else "0.6", ms=6 if inh else 4)
        ax.text(x + .08, y + .1, f"{i}{j}", fontsize=8, color="k" if inh else "0.5")
ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Tri-grid index map: $c_k$ passes through $R_{ij}$ with $k=i-j+2$\n"
             "black: 19 triple points; grey: a-b crossings with no c line")
fig.tight_layout(); fig.savefig("trigrid_index_map.png", dpi=150)
