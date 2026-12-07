"""Tri-grid crossbar sanity checks: geometry, passive network, gated (3-terminal) version."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
OFF = (N - 1) // 2          # c-wire index k = i - j + OFF
rng = np.random.default_rng(0)

# ---------- 1. geometry: which a-b crossings also sit on a c wire? ----------
triple = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
pair_only = [(i, j) for i in range(N) for j in range(N) if not 0 <= i - j + OFF < N]
print(f"a-b crossings: {N*N}, triple points: {len(triple)}, a-b only: {pair_only}")

# ---------- 2. passive version: 2-terminal memristors a-b, b-c, a-c at each site ----------
Gab = rng.uniform(0.1, 1, (N, N))
Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in triple:
    Gbc[j, k] = rng.uniform(0.1, 1)
    Gac[i, k] = rng.uniform(0.1, 1)
A = np.block([[np.zeros((N, N)), Gab, Gac],
              [Gab.T, np.zeros((N, N)), Gbc],
              [Gac.T, Gbc.T, np.zeros((N, N))]])
L = np.diag(A.sum(1)) - A                      # I = L V for all 15 terminals
print("passive net: symmetric:", np.allclose(L, L.T), "| rows sum to 0:", np.allclose(L.sum(1), 0))

# float the b wires (drive a, ground c): Kron reduction / Schur complement
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
Va = rng.normal(size=N)
Vb = np.linalg.solve(L[b, b], -L[b, a] @ Va)   # KCL on floating b wires
Ic = L[c, a] @ Va + L[c, b] @ Vb               # current flowing out of the c wires into ground
Db = Gab.sum(0) + Gbc.sum(1)
Ic_formula = -(Gac.T + Gbc.T @ np.diag(1 / Db) @ Gab.T) @ Va
print("floating-b output = -(Gac + Gab D^-1 Gbc)^T Va :", np.allclose(Ic, Ic_formula))

# ---------- 3. gated version: c wire multiplies the a-b conductance at its sites ----------
def gated(W, x, z):
    """I_b[j] = sum_i W[i,j] * z[i-j+OFF] * x[i]   (device current ~ W * Vgate * Vdrain)"""
    y = np.zeros(N)
    for i, j, k in triple:
        y[j] += W[i, j] * z[k] * x[i]
    return y

x, z = rng.normal(size=N), rng.normal(size=N)
y = gated(np.ones((N, N)), x, z)
print("uniform W -> correlation of x with kernel z:", np.allclose(y, np.correlate(x, z, "same")))

# bilinearity check with random stored weights
W = rng.uniform(0.1, 1, (N, N)); x2, z2 = rng.normal(size=N), rng.normal(size=N)
print("bilinear in (x, z):",
      np.allclose(gated(W, x + x2, z), gated(W, x, z) + gated(W, x2, z)) and
      np.allclose(gated(W, x, z + z2), gated(W, x, z) + gated(W, x, z2)))

# read on the c wires instead, a and b both inputs: I_c[k] = sum_{i-j=k} x_i * u_j
u = rng.normal(size=N)
Ick = np.zeros(N)
for i, j, k in triple:
    Ick[k] += x[i] * u[j]
full = np.correlate(x, u, "full")              # lags -(N-1)..(N-1)
print("c-wire readout = central lags of cross-correlation:",
      np.allclose(Ick, full[N - 1 - OFF: N - 1 - OFF + N]))

# polynomial product: number b backwards -> i + j = const on each c wire.
# Needs 2N-1 c wires to catch every diagonal.
p, q = rng.integers(1, 9, N), rng.integers(1, 9, N)
prod = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        prod[i + j] += p[i] * q[j]
print("with 2N-1 c wires: column sums = polynomial product:", np.allclose(prod, np.polymul(p[::-1], q[::-1])[::-1]))

# ---------- figure ----------
e1, e2 = np.array([1.0, 0.0]), np.array([-0.5, np.sqrt(3) / 2])
P = lambda i, j: i * e1 + j * e2
fig, ax = plt.subplots(figsize=(7, 6.5))
ext = 1.6
for i in range(N):
    p0, p1 = P(i, -ext), P(i, N - 1 + ext)
    ax.plot(*zip(p0, p1), color="crimson", lw=2); ax.text(*p1, f"  a{i}", color="crimson", va="bottom")
for j in range(N):
    p0, p1 = P(-ext, j), P(N - 1 + ext, j)
    ax.plot(*zip(p0, p1), color="goldenrod", lw=2); ax.text(*p1, f"  b{j}", color="goldenrod", va="center")
cm = plt.cm.viridis
for k in range(N):
    d = k - OFF                                  # i - j = d
    ii = [i for i in range(N) if 0 <= i - d < N]
    p0 = P(ii[0] - ext, ii[0] - d - ext); p1 = P(ii[-1] + ext, ii[-1] - d + ext)
    ax.plot(*zip(p0, p1), color=cm(k / (N - 1)), lw=2)
    ax.text(*p0, f"c{k}  ", color=cm(k / (N - 1)), ha="right", va="top")
for i, j, k in triple:
    ax.scatter(*P(i, j), s=330, color=cm(k / (N - 1)), zorder=3, edgecolor="k")
    ax.text(*P(i, j), f"{i}{j}", ha="center", va="center", color="w", fontsize=8, zorder=4, weight="bold")
for i, j in pair_only:
    ax.scatter(*P(i, j), s=330, color="white", zorder=3, edgecolor="k")
    ax.text(*P(i, j), f"{i}{j}", ha="center", va="center", fontsize=8, zorder=4)
ax.set_title("Tri-grid, N=5: site (i,j) sits on c-wire k = i - j + 2\n(colour = c wire; white = a-b crossing with no c wire)")
ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout(); fig.savefig("trigrid_index_map.png", dpi=140)
print("saved trigrid_index_map.png")
