"""Tri-grid (triangular crossbar) simulator, matching Rachel's sketch.
a-lines i=0..4 (red), b-lines j=0..4 (yellow), c-lines k=0..4 (green).
Every a_i crosses every b_j (25 crossings). A c-line also passes through
the crossing iff k = i - j + 2 is in 0..4  -> 19 triple points (the shaded hexagon).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
def c_of(i, j):
    k = i - j + 2
    return k if 0 <= k < N else None

rng = np.random.default_rng(1)
triples = [(i, j, c_of(i, j)) for i in range(N) for j in range(N) if c_of(i, j) is not None]
print("triple junctions:", len(triples))

# ---------- Mode 1: passive Y-junction memristor at each triple point ----------
# Each node: internal node n connected to a_i, b_j, c_k through g (one device, three arms).
# Drive a-lines with x, hold b and c at virtual ground (0 V). Solve full nodal analysis.
g = rng.uniform(0.2, 1.0, size=(N, N))  # one conductance value per node (uS, say)
x = rng.uniform(-1, 1, N)
Ib = np.zeros(N); Ic = np.zeros(N)
for i in range(N):
    for j in range(N):
        k = c_of(i, j)
        if k is None:            # plain 2-terminal crossing a_i -- b_j
            Ib[j] += g[i, j] * x[i]
        else:                    # Y junction, equal arms g
            Vn = (g[i, j] * x[i] + 0 + 0) / (3 * g[i, j])   # internal node voltage
            Ib[j] += g[i, j] * Vn
            Ic[k] += g[i, j] * Vn
# Prediction from Y->Delta: each pair gets g/3 effective conductance
Wab = np.array([[g[i, j] if c_of(i, j) is None else g[i, j] / 3 for j in range(N)] for i in range(N)])
Wac = np.zeros((N, N))
for i, j, k in triples:
    Wac[i, k] += g[i, j] / 3
print("passive b-currents match plain MVM W_ab^T x :", np.allclose(Ib, Wab.T @ x))
print("passive c-currents match plain MVM W_ac^T x :", np.allclose(Ic, Wac.T @ x))
print("W_ac (same devices, read along diagonals):\n", np.round(Wac, 2))

# ---------- Mode 2: gated junction (memtransistor), c-line = gate ----------
# Channel a_i -> b_j with conductance w_ij * (gain * V_c) in a linear (triode) regime.
# Two LIVE inputs: x on a-lines, y on c-lines. Read b-currents.
w = np.ones((N, N))
y = rng.uniform(0, 1, N)
Ib2 = np.zeros(N)
for i, j, k in triples:
    Ib2[j] += w[i, j] * y[k] * x[i]
# Compare with cross-correlation r[lag] = sum_i x_i y_{i+lag}, lag = 2 - j
r = {lag: sum(x[i] * y[i + lag] for i in range(N) if 0 <= i + lag < N) for lag in range(-4, 5)}
corr = np.array([r[2 - j] for j in range(N)])
print("gated b-currents == cross-correlation of x and y at lags +2..-2:", np.allclose(Ib2, corr))

# ---------- Figure ----------
fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
s3 = np.sqrt(3) / 2
def pos(i, j):  # sheared coords so it looks like the sketch
    return (i + 0.5 * j, s3 * j)
for i in range(N):
    p = [pos(i, j) for j in range(N)]; ax[0].plot(*zip(*p), color="tab:red", lw=2)
for j in range(N):
    p = [pos(i, j) for i in range(N)]; ax[0].plot(*zip(*p), color="gold", lw=2)
for k in range(N):
    p = [pos(i, j) for i in range(N) for j in range(N) if c_of(i, j) == k]; ax[0].plot(*zip(*p), color="tab:green", lw=2)
for i in range(N):
    for j in range(N):
        X, Y = pos(i, j)
        ax[0].plot(X, Y, "o", color="k" if c_of(i, j) is not None else "grey", ms=7)
        ax[0].text(X + .07, Y + .07, f"{i}{j}", fontsize=7)
ax[0].set_title("Geometry: 19 triple points (black), 6 double (grey)\nc = i - j + 2")
ax[0].set_aspect("equal"); ax[0].axis("off")

M = np.full((N, N), np.nan)
for i, j, k in triples: M[i, j] = k
im = ax[1].imshow(M, cmap="viridis"); ax[1].set_xlabel("b index j"); ax[1].set_ylabel("a index i")
ax[1].set_title("which c-line hits node (i,j)\n-> banded, diagonal (shift) structure")
for i in range(N):
    for j in range(N):
        if not np.isnan(M[i, j]): ax[1].text(j, i, int(M[i, j]), ha="center", va="center", color="w")

lags = [2 - j for j in range(N)]
ax[2].plot(lags, corr, "o-", label="numpy-style cross-correlation")
ax[2].plot(lags, Ib2, "x", ms=12, label="tri-grid b-currents (gated mode)")
ax[2].set_xlabel("lag"); ax[2].set_title("Two live signals in -> correlation out"); ax[2].legend()
plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
print("saved trigrid.png")
