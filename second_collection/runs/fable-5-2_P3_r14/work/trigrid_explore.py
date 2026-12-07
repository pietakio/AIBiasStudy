"""Tri-grid exploration: (1) the two possible geometries, (2) what a passive
three-family resistor network computes when the middle family floats."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

a1 = np.array([1.0, 0.0])
a2 = np.array([0.5, np.sqrt(3) / 2])
def xy(u, v):
    return u * a1 + v * a2

COL = {"A": "#d1495b", "B": "#2e86ab", "C": "#3a9d5d"}

def draw(ax, shift, title):
    n = 4
    lo, hi = -0.6, n - 0.4
    # A: u = i (runs along a2), B: v = j (runs along a1), C: u + v = k + shift
    for i in range(n):
        p, q = xy(i, lo), xy(i, hi)
        ax.plot([p[0], q[0]], [p[1], q[1]], color=COL["A"], lw=3, alpha=.8)
    for j in range(n):
        p, q = xy(lo, j), xy(hi, j)
        ax.plot([p[0], q[0]], [p[1], q[1]], color=COL["B"], lw=3, alpha=.8)
    for k in range(-1, 2 * n):
        c = k + shift
        u0, u1 = max(lo, c - hi), min(hi, c - lo)
        if u1 <= u0:
            continue
        p, q = xy(u0, c - u0), xy(u1, c - u1)
        ax.plot([p[0], q[0]], [p[1], q[1]], color=COL["C"], lw=3, alpha=.8)
    pts = {"AB": [], "AC": [], "BC": []}
    for i in range(n):
        for j in range(n):
            pts["AB"].append(xy(i, j))
    for k in range(-1, 2 * n):
        c = k + shift
        for i in range(n):
            if lo < c - i < hi:
                pts["AC"].append(xy(i, c - i))
        for j in range(n):
            if lo < c - j < hi:
                pts["BC"].append(xy(c - j, j))
    if shift == 0:
        P = np.array(pts["AB"])
        ax.scatter(P[:, 0], P[:, 1], s=90, color="k", zorder=5, label="triple point (A,B,C meet)")
    else:
        for name, mk, c in [("AB", "o", "#7b4b94"), ("AC", "s", "#8a6d1c"), ("BC", "^", "#1f7a7a")]:
            P = np.array(pts[name])
            ax.scatter(P[:, 0], P[:, 1], s=70, marker=mk, color=c, zorder=5, label=f"{name} crossing")
    ax.set_title(title, fontsize=12)
    ax.set_aspect("equal"); ax.axis("off")
    ax.legend(loc="upper left", fontsize=8, frameon=False)

fig, axes = plt.subplots(1, 2, figsize=(12, 5.5))
draw(axes[0], 0.0, "Reading 1: aligned  ->  triple points\nwire C_k passes over every (i, j) with i + j = k")
draw(axes[1], 0.5, "Reading 2: offset by half a pitch  ->  kagome\nthree separate pairwise matrices: AB, BC, AC")
for name, x in zip("ABC", (0.36, 0.5, 0.64)):
    fig.text(x, 0.03, f"family {name}", color=COL[name], ha="center", fontsize=12, weight="bold")
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig("/home/rachel/AIWork/work/trigrid_two_readings.png", dpi=150)

# ---- (2) passive network: drive A, float B, read C at virtual ground ----
rng = np.random.default_rng(7)
nA, nB, nC = 6, 2, 5
G_AB = rng.uniform(0.1, 1, (nA, nB))
G_BC = rng.uniform(0.1, 1, (nB, nC))
G_AC = rng.uniform(0.1, 1, (nA, nC))
N = nA + nB + nC
W = np.zeros((N, N))
A, B, C = slice(0, nA), slice(nA, nA + nB), slice(nA + nB, N)
W[A, B] = G_AB; W[B, C] = G_BC; W[A, C] = G_AC
W = W + W.T
L = np.diag(W.sum(1)) - W            # full nodal (Laplacian) matrix
VA = rng.normal(size=nA)
# brute-force circuit solve: KCL at floating B nodes, C held at 0 V
VB = np.linalg.solve(L[B, B], -L[B, A] @ VA)
I_C = G_AC.T @ VA + G_BC.T @ VB      # current flowing into the grounded C wires
# closed form
D = np.diag(G_AB.sum(0) + G_BC.sum(1))
M_direct = G_AC.T
M_hop = G_BC.T @ np.linalg.inv(D) @ G_AB.T
print("max |circuit - formula| =", np.abs(I_C - (M_direct + M_hop) @ VA).max())
print("rank of direct term:", np.linalg.matrix_rank(M_direct),
      "| rank of two-hop term:", np.linalg.matrix_rank(M_hop), f"(nB = {nB})")
print("floating B voltages are sub-averages of A: row sums of D^-1 G_AB^T =",
      np.round((np.linalg.inv(D) @ G_AB.T).sum(1), 3))
print("two-hop share of total output current norm:",
      round(np.linalg.norm(M_hop @ VA) / np.linalg.norm(I_C), 3))
