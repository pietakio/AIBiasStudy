"""Tri-grid crossbar sandbox: three wire families (a, b, c) on a triangular lattice.

Labelling follows Rachel's sketch: R_ij sits where a-line i crosses b-line j.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
rng = np.random.default_rng(0)

# ---------------------------------------------------------------- geometry
# b-lines horizontal, a-lines slope -sqrt3, c-lines slope +sqrt3.
def pos(i, j):
    return np.array([i - j / 2, j * np.sqrt(3) / 2])

def k_of(i, j):
    """Which c-line passes through the a_i / b_j crossing (may be off-chip)."""
    return i - j + (N - 1) // 2

triples = [(i, j, k_of(i, j)) for i in range(N) for j in range(N) if 0 <= k_of(i, j) < N]
ab_only = [(i, j) for i in range(N) for j in range(N) if not 0 <= k_of(i, j) < N]
print(f"a-b crossings: {N*N},  triple points: {len(triples)},  a-b-only: {len(ab_only)}")
print("a-b-only crossings:", ["R%d%d" % p for p in ab_only])

# check the c-line really is straight & at +60 degrees through its points
for k in range(N):
    pts = np.array([pos(i, j) for i, j, kk in triples if kk == k])
    d = pts[1:] - pts[0]
    assert np.allclose(d[:, 1] / d[:, 0], np.sqrt(3)), "c-line not at +60deg"
print("geometry check passed: triple points obey  k = i - j + %d" % ((N - 1) // 2))

# ------------------------------------------- mode 1: three-terminal (gated)
# Device at each triple point: conductance between a_i and b_j = W_ij * Vc_k.
W = np.zeros((N, N))
for i, j, k in triples:
    W[i, j] = 1.0

def forward(a, c, W):      # drive a, read currents on b (b at virtual ground)
    return np.array([sum(W[i, j] * c[k] * a[i] for i, jj, k in triples if jj == j) for j in range(N)])

def backward(b, c, W):     # drive b, read currents on a (same devices, reversed)
    return np.array([sum(W[i, j] * c[k] * b[j] for ii, j, k in triples if ii == i) for i in range(N)])

a, b, c = rng.normal(size=(3, N))
print("\n--- gated devices, all weights = 1 ---")
print("forward  (a -> b):", np.round(forward(a, c, W), 4))
print("np.correlate(a,c):", np.round(np.correlate(a, c, "same"), 4))
print("backward (b -> a):", np.round(backward(b, c, W), 4))
print("np.convolve(b,c): ", np.round(np.convolve(b, c, "same"), 4))
assert np.allclose(forward(a, c, W), np.correlate(a, c, "same"))
assert np.allclose(backward(b, c, W), np.convolve(b, c, "same"))

# one-hot c selects a single diagonal -> weighted shift operator
for k in range(N):
    e = np.zeros(N); e[k] = 1
    M = np.array([forward(np.eye(N)[i], e, W) for i in range(N)]).T
    assert np.allclose(M, np.eye(N, k=k - (N - 1) // 2))
print("one-hot c_k  ->  effective matrix is the shift operator by (k-2): verified")

# --------------------------------- mode 2: two-terminal devices, linear net
# Independent memristors a-b, b-c, a-c. Solve the full resistor network.
Gab, Gbc, Gac = rng.uniform(0.1, 1.0, size=(3, N, N))
L = np.zeros((3 * N, 3 * N))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i in range(N):
    for j in range(N):
        add(i, N + j, Gab[i, j])          # a_i - b_j
        add(N + i, 2 * N + j, Gbc[i, j])  # b_i - c_j
        add(i, 2 * N + j, Gac[i, j])      # a_i - c_j
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
Va = rng.normal(size=N)
# a driven, c grounded, b floating (zero net current)
Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)
Ic = -(L[C, A] @ Va + L[C, B] @ Vb)        # current delivered into c terminals
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
pred = (Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va
print("\n--- two-terminal devices, b floating ---")
print("network solve:            ", np.round(Ic, 4))
print("(Gac + Gab Db^-1 Gbc)^T Va:", np.round(pred, 4))
assert np.allclose(Ic, pred)

# ------------------------------------------------------------------ figure
fig, ax = plt.subplots(figsize=(8, 7.5))
col = dict(a="#e8506a", b="#d9b300", c="#4caf50")
ext = 1.6
for i in range(N):
    p0, p1 = pos(i, -ext), pos(i, N - 1 + ext)
    ax.plot(*zip(p0, p1), color=col["a"], lw=2.5, zorder=1)
    ax.text(*(p1 + [-0.1, 0.12]), f"$V_{{a{i}}}$", color=col["a"], ha="center", fontsize=12)
for j in range(N):
    y = pos(0, j)[1]
    x0, x1 = pos(0, j)[0] - 0.6, pos(N - 1, j)[0] + 0.6
    x0, x1 = min(x0, -1.9), max(x1, 3.9)
    ax.plot([x0, x1], [y, y], color=col["b"], lw=2.5, zorder=1)
    ax.text(x1 + 0.1, y, f"$V_{{b{j}}}$", color="#a08400", va="center", fontsize=12)
for k in range(N):
    x0 = k - (N - 1) // 2
    ys = np.array([-ext, N - 1 + ext]) * np.sqrt(3) / 2
    ax.plot(x0 + ys / np.sqrt(3), ys, color=col["c"], lw=2.5, zorder=1)
    ax.text(x0 + ys[0] / np.sqrt(3) - 0.1, ys[0] - 0.2, f"$V_{{c{k}}}$", color=col["c"], ha="center", fontsize=12)
for i, j, k in triples:
    ax.scatter(*pos(i, j), s=520, color="white", edgecolor="k", zorder=3)
    ax.text(*pos(i, j), f"R{i}{j}\nk={k}", ha="center", va="center", fontsize=7.5, zorder=4)
for i, j in ab_only:
    ax.scatter(*pos(i, j), s=380, color="#eeeeee", edgecolor="gray", ls="--", zorder=3)
    ax.text(*pos(i, j), f"R{i}{j}", ha="center", va="center", fontsize=7.5, color="gray", zorder=4)
ax.set_title("Tri-grid: 19 triple points obey  k = i − j + 2\n(grey = a–b crossings with no c-line)")
ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout(); fig.savefig("/home/rachel/AIWork/work/trigrid_map.png", dpi=140)
print("\nsaved trigrid_map.png")
