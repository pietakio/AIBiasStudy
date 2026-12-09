"""Tri-grid crossbar exploration.

Lines: a_i (red), b_j (yellow, horizontal), c_k (green).
Triple intersections at (i, j) with k = i - j + 2 (5 lines per family -> hexagon).
"""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N, OFF = 5, 2
nodes = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
M = len(nodes)
print(f"triple-junction nodes: {M}  (a 5x5 two-layer crossbar has 25)")

# ---------------------------------------------------------------- 1. passive star junctions
# Each node: floating island connected to a_i, b_j, c_k by conductances alpha, beta, gamma.
al, be, ga = (rng.uniform(0.1, 1.0, M) for _ in range(3))

def line_index(fam, idx):
    return {"a": 0, "b": N, "c": 2 * N}[fam] + idx

# Full nodal conductance matrix: 15 line terminals + M islands
T = 3 * N
Y = np.zeros((T + M, T + M))
for n, (i, j, k) in enumerate(nodes):
    for fam, idx, g in (("a", i, al[n]), ("b", j, be[n]), ("c", k, ga[n])):
        p, q = line_index(fam, idx), T + n
        Y[p, p] += g; Y[q, q] += g; Y[p, q] -= g; Y[q, p] -= g

# Kron reduction (eliminate islands) -> effective 15x15 terminal Laplacian
Ytt, Yti, Yii = Y[:T, :T], Y[:T, T:], Y[T:, T:]
L = Ytt - Yti @ np.linalg.solve(Yii, Yti.T)
print("terminal Laplacian symmetric:", np.allclose(L, L.T),
      "| rows sum to 0:", np.allclose(L.sum(1), 0))

# Drive a-lines with x, hold b and c at virtual ground -> currents into b and c
x = rng.uniform(-1, 1, N)
V = np.zeros(T); V[:N] = x
I = -(L @ V)  # current flowing INTO the grounded lines from the array
Ib, Ic = I[N:2 * N], I[2 * N:]

# Closed form: one input vector -> TWO matrix-vector products at once
A = np.zeros((N, N)); C = np.zeros((N, N))
for n, (i, j, k) in enumerate(nodes):
    S = al[n] + be[n] + ga[n]
    A[j, i] += al[n] * be[n] / S     # star->delta equivalent conductance a-b
    C[k, i] += al[n] * ga[n] / S     # star->delta equivalent conductance a-c
print("I_b == A x:", np.allclose(Ib, A @ x), "| I_c == C x:", np.allclose(Ic, C @ x))
x2 = rng.uniform(-1, 1, N); V2 = np.zeros(T); V2[:N] = x2
print("superposition holds (purely linear):",
      np.allclose(L @ (V + V2), L @ V + L @ V2))
print("A (a->b map) sparsity pattern -- banded, |i-j|<=2:\n", (np.abs(A) > 0).astype(int))

# ---------------------------------------------------------------- 2. active 3-terminal cell
# 1T1R-like cell: b_j = gate, a_i = drain, c_k = source at virtual ground.
# Triode region: I ~ G_n * (Vg - Vt) * Vds  -> product of two line signals.
VT = 0.3
G = rng.uniform(0.2, 1.0, M)
x = rng.uniform(0.0, 0.1, N)            # small drain voltages (keeps triode linear)
y = rng.uniform(0.0, 1.0, N)            # gate overdrive (Vg - Vt)
z = np.zeros(N); z_exact = np.zeros(N)
for n, (i, j, k) in enumerate(nodes):
    z[k] += G[n] * (y[j] * x[i] - 0.5 * x[i] ** 2)  # with triode square-law correction
    z_exact[k] += G[n] * y[j] * x[i]
print("\nbilinear readout z_k = sum_{i-j=k-2} G_ij x_i y_j")
print("  relative error from triode non-ideality:",
      np.linalg.norm(z - z_exact) / np.linalg.norm(z_exact))

# Uniform G -> c-lines compute the cross-correlation of x and y (lags -2..2)
zc = np.zeros(N)
for (i, j, k) in nodes:
    zc[k] += x[i] * y[j]
ref = np.correlate(x, y, mode="full")[N - 1 - OFF: N + OFF]  # lags i-j = -2..2
print("uniform-G c-line output == np.correlate(x, y) at lags -2..2:", np.allclose(zc, ref))

# ---------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 3, figsize=(15, 5))
P = lambda i, j: np.array([i - 0.5 * j, j * np.sqrt(3) / 2])  # lattice embedding
for i in range(N):
    p = np.array([P(i, j) for j in range(N)]); ax[0].plot(*p.T, "r-", lw=1)
for j in range(N):
    p = np.array([P(i, j) for i in range(N)]); ax[0].plot(*p.T, color="gold", lw=1)
for k in range(N):
    p = np.array([P(i, j) for (i, j, kk) in nodes if kk == k]); ax[0].plot(*p.T, "g-", lw=2)
pts = np.array([P(i, j) for (i, j, _) in nodes])
ax[0].plot(*pts.T, "ko")
ax[0].set_title(f"{M} triple junctions (hexagon)\nred=a, yellow=b, green=c")
ax[0].set_aspect("equal"); ax[0].axis("off")
for a_, M_, t in ((ax[1], A, "a→b equivalent matrix"), (ax[2], C, "a→c equivalent matrix")):
    im = a_.imshow(M_, cmap="viridis"); a_.set_title(t + " (banded)")
    a_.set_xlabel("input line i"); fig.colorbar(im, ax=a_)
plt.tight_layout(); plt.savefig("trigrid.png", dpi=120)
print("saved trigrid.png")
