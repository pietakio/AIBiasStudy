"""Tri-grid (three wire families at 60 degrees) -- quick sanity checks.

Indexing follows Richard's sketch: R_ij sits where wire a_i crosses wire b_j,
and the c wire through that point (if any) is c_k with k = i - j + 2.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

n = 5
rng = np.random.default_rng(0)

# ---------- 1. geometry: which crossings are triple points? ----------
def k_of(i, j):
    return i - j + (n - 1) // 2

triple = [(i, j, k_of(i, j)) for i in range(n) for j in range(n) if 0 <= k_of(i, j) < n]
ab_only = [(i, j) for i in range(n) for j in range(n) if not 0 <= k_of(i, j) < n]
print(f"triple points (a,b,c all meet): {len(triple)}")
print(f"a-b only crossings: {len(ab_only)}  (by symmetry also {len(ab_only)} b-c only, {len(ab_only)} a-c only)")
print(f"pairwise crossings in total: {3 * len(triple) + 3 * len(ab_only)}  (= 3 * n^2 = {3 * n * n})")

# ---------- 2. passive two-terminal devices: floating middle layer ----------
# One conductance at every pairwise crossing -> complete tripartite graph.
Gab, Gbc, Gac = (rng.uniform(0.1, 1.0, (n, n)) for _ in range(3))  # [a,b], [b,c], [a,c]
N = 3 * n
L = np.zeros((N, N))
A, B, C = slice(0, n), slice(n, 2 * n), slice(2 * n, 3 * n)
L[A, B], L[B, A] = -Gab, -Gab.T
L[B, C], L[C, B] = -Gbc, -Gbc.T
L[A, C], L[C, A] = -Gac, -Gac.T
L -= np.diag(L.sum(axis=1))

Va = rng.normal(size=n)
# brute-force nodal solve: a driven, c at virtual ground, b floating (zero net current)
Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)
Ic_brute = -(L[C, A] @ Va + L[C, B] @ Vb)        # current collected by c wires
# closed form: skip path + normalised two-hop path
Db = np.diag(Gab.sum(axis=0) + Gbc.sum(axis=1))
Geff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("\nfloating-b check, max |brute - formula|:", np.abs(Ic_brute - Geff @ Va).max())
w = np.hstack([Gab.T, Gbc]) / np.diag(Db)[:, None]
print("each floating b wire sits at a weighted average of its neighbours:",
      np.allclose(Vb, w @ np.concatenate([Va, np.zeros(n)])), "| weights sum to 1:", np.allclose(w.sum(1), 1))

# ---------- 3. gated devices: the c wire tunes the a-b conductance ----------
h = rng.normal(size=n)          # "kernel" applied on the c wires
x = rng.normal(size=n)          # signal on the a wires
M = np.zeros((n, n))            # effective a->b matrix seen by the signal
for i, j, k in triple:
    M[j, i] = h[k]
y = M @ x
print("\ngated mode: effective matrix is Toeplitz (constant along diagonals):")
print(np.round(M, 2))
print("matches np.correlate(x, h, 'same'):", np.allclose(y, np.correlate(x, h, "same")))

# ---------- figure ----------
e1, e2 = np.array([1.0, 0.0]), np.array([0.5, np.sqrt(3) / 2])
P = lambda i, j: (i - j) * e1 + j * e2          # position of crossing a_i / b_j
fig, ax = plt.subplots(1, 2, figsize=(12, 5.5))
ext = 1.6
for t in range(n):
    for (p, q, col, lab) in [(P(t, 0), P(t, n - 1), "crimson", "a"),
                             (P(0, t) + np.array([-(n - 1 - t) * 0, 0]), P(n - 1, t), "goldenrod", "b"),
                             ((t - 2) * e1, (t - 2) * e1 + (n - 1) * e2, "seagreen", "c")]:
        d = (q - p) / np.linalg.norm(q - p)
        p2, q2 = p - ext * d, q + ext * d
        ax[0].plot(*zip(p2, q2), color=col, lw=2.5, alpha=0.75, zorder=1)
        ax[0].text(*(q2 + 0.2 * d), f"{lab}{t}", color=col, ha="center", va="center", fontsize=10, weight="bold")
for i, j, k in triple:
    ax[0].scatter(*P(i, j), s=90, color="black", zorder=3)
for i, j in ab_only:
    ax[0].scatter(*P(i, j), s=90, facecolor="white", edgecolor="black", zorder=3)
for i in range(n):
    for j in range(n):
        ax[0].text(*(P(i, j) + np.array([0.08, -0.22])), f"{i}{j}", fontsize=7)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("19 triple points (filled) + a-b-only corners (open)\nlabels = R_ij as in the sketch")

K = np.full((n, n), np.nan)
for i, j, k in triple:
    K[j, i] = k
im = ax[1].imshow(K, cmap="viridis", origin="lower")
for i in range(n):
    for j in range(n):
        ax[1].text(i, j, f"c{int(K[j, i])}" if not np.isnan(K[j, i]) else "–", ha="center", va="center",
                   color="white" if not np.isnan(K[j, i]) else "black", weight="bold")
ax[1].set_xlabel("a wire index i"); ax[1].set_ylabel("b wire index j")
ax[1].set_title("Which c wire passes through crossing (a_i, b_j)?\nEach c wire owns one diagonal of the a-b matrix")
plt.tight_layout(); plt.savefig("/home/richard/AIWork/work/trigrid.png", dpi=130)
print("\nsaved trigrid.png")
