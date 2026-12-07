import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

e1 = np.array([1.0, 0.0]); e2 = np.array([0.5, np.sqrt(3) / 2])
P = lambda i, j: i * e1 + j * e2
N = 4
colA, colB, colC = "#c0392b", "#2471a3", "#1e8449"
fig, axes = plt.subplots(1, 2, figsize=(13, 6))

# --- Left: coincident geometry (three wires meet at every lattice point) ---
ax = axes[0]
ext = 0.6
for i in range(N):   # A_i : i fixed, runs along e2
    p, q = P(i, -ext), P(i, N - 1 + ext); ax.plot(*zip(p, q), color=colA, lw=2.5)
    ax.text(*(p - [0.12, 0.28]), f"A{i}", color=colA, ha="center", fontsize=11)
for j in range(N):   # B_j : j fixed, runs along e1
    p, q = P(-ext, j), P(N - 1 + ext, j); ax.plot(*zip(p, q), color=colB, lw=2.5)
    ax.text(*(p - [0.3, 0.0]), f"B{j}", color=colB, va="center", ha="right", fontsize=11)
d = e1 - e2
for k in range(2 * N - 1):   # C_k : i + j = k
    pts = [P(i, k - i) for i in range(N) if 0 <= k - i < N]
    p, q = pts[0] - ext * d, pts[-1] + ext * d
    ax.plot(*zip(p, q), color=colC, lw=2.5)
    ax.text(*(q + 0.22 * d), f"C{k}", color=colC, ha="center", va="center", fontsize=11)
for i in range(N):
    for j in range(N):
        ax.plot(*P(i, j), "o", color="k", ms=9, zorder=5)
ax.set_title("Reading 1: coincident tri-grid\nevery node touches A$_i$, B$_j$ and C$_{i+j}$  (one 3-terminal device per node)", fontsize=11)

# --- Right: offset (kagome) geometry, only pairwise crossings ---
ax = axes[1]
h = np.sqrt(3) / 2
def line(pt, direction, t0, t1, **kw):
    p, q = pt + t0 * direction, pt + t1 * direction
    ax.plot(*zip(p, q), **kw)
u0 = np.array([1.0, 0.0]); u1 = np.array([0.5, h]); u2 = np.array([-0.5, h])
B = [(np.array([0.0, m * h]), u0) for m in range(N)]
A = [(np.array([float(i), 0.0]), u1) for i in range(N)]
C = [(np.array([k + 0.5, 0.0]), u2) for k in range(2, 2 + N)]   # half-period shift -> kagome
def cross(l1, l2):
    (p1, d1), (p2, d2) = l1, l2
    t = np.linalg.solve(np.array([d1, -d2]).T, p2 - p1)
    return p1 + t[0] * d1
for fam, col in ((A, colA), (B, colB), (C, colC)):
    for p, dvec in fam:
        line(p, dvec, -6, 6, color=col, lw=2.5)
for f1, f2, col in ((A, B, "#7d3c98"), (B, C, "#117a65"), (A, C, "#b9770e")):
    for l1 in f1:
        for l2 in f2:
            ax.plot(*cross(l1, l2), "s", color=col, ms=7, zorder=5)
ax.plot([], [], "s", color="#7d3c98", label="A–B device")
ax.plot([], [], "s", color="#117a65", label="B–C device")
ax.plot([], [], "s", color="#b9770e", label="A–C device")
ax.plot([], [], color=colA, lw=2.5, label="A wires"); ax.plot([], [], color=colB, lw=2.5, label="B wires"); ax.plot([], [], color=colC, lw=2.5, label="C wires")
ax.legend(loc="upper right", fontsize=9, framealpha=0.95)
ax.set_xlim(-2.2, 7.9); ax.set_ylim(-1.9, 5.3)
ax.set_title("Reading 2: offset (kagome) tri-grid\nonly pairwise crossings: three full crossbars sharing wires", fontsize=11)

for ax in axes:
    ax.set_aspect("equal"); ax.axis("off")
plt.tight_layout()
plt.savefig("trigrid_two_readings.png", dpi=130)
