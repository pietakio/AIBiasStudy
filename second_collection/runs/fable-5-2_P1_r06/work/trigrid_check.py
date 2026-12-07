"""Checks two claims about a three-layer (0/60/120 degree) memristor grid.

1. Geometry: where three wire families meet, the wire indices obey a + b + c = 0,
   so a three-terminal multiplying device at each triple point makes the C layer
   read out the convolution of the A and B voltage vectors.
2. Circuit: with two-terminal memristors between layer pairs and the middle layer
   floating, the grid computes I_C = (G_CB D^-1 G_BA + G_CA) V_A, which is linear.
"""
import itertools
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
n = 6

# --- 1. Geometry -----------------------------------------------------------
# Unit normals 120 degrees apart; wire k of a family is the line normal . r = k.
angles = np.deg2rad([90, 210, 330])
nA, nB, nC = (np.array([np.cos(t), np.sin(t)]) for t in angles)
assert np.allclose(nA + nB + nC, 0)


def crossing(a, b):
    """Point where A-wire a meets B-wire b."""
    return np.linalg.solve(np.array([nA, nB]), np.array([a, b], dtype=float))


points = {}
for a, b in itertools.product(range(n), repeat=2):
    r = crossing(a, b)
    c = nC @ r
    assert abs(c - round(c)) < 1e-9, "C wire does not pass through the A-B crossing"
    assert round(c) == -(a + b)
    points[(a, b)] = r
n_c_wires = len({a + b for a, b in points})
print(f"{n} A-wires x {n} B-wires -> {len(points)} triple points on {n_c_wires} C-wires")

# Three-terminal device at each triple point: current into C = w * V_A * V_B.
x = rng.normal(size=n)
y = rng.normal(size=n)
i_c = np.zeros(2 * n - 1)
for (a, b) in points:
    i_c[a + b] += x[a] * y[b]
print("uniform weights  -> matches np.convolve:", np.allclose(i_c, np.convolve(x, y)))

# Tie C-wire c to C-wire c+n at the edge of the chip: cyclic convolution, and with
# programmable weights and y = 1 it is an arbitrary dense n x n matrix-vector product.
W = rng.uniform(0.1, 1.0, size=(n, n))  # W[a, b] = weight at crossing (a, b)
z = np.zeros(n)
for (a, b) in points:
    z[(a + b) % n] += W[a, b] * x[a] * 1.0
M = np.zeros((n, n))
for a, b in points:
    M[(a + b) % n, a] = W[a, b]
print("tied C-wires, y=1 -> dense matrix-vector product:", np.allclose(z, M @ x),
      "| zero entries in M:", int((M == 0).sum()))

# --- 2. Two-terminal memristors, middle layer floating ----------------------
nA_, nB_, nC_ = 5, 3, 4
G_BA = rng.uniform(0.1, 1.0, size=(nB_, nA_))
G_CB = rng.uniform(0.1, 1.0, size=(nC_, nB_))
G_CA = rng.uniform(0.1, 1.0, size=(nC_, nA_))
N = nA_ + nB_ + nC_
L = np.zeros((N, N))  # full nodal (Laplacian) matrix of the resistor network
ia = np.arange(nA_)
ib = nA_ + np.arange(nB_)
ic = nA_ + nB_ + np.arange(nC_)
for rows, cols, G in ((ib, ia, G_BA), (ic, ib, G_CB), (ic, ia, G_CA)):
    for p, q in itertools.product(range(len(rows)), range(len(cols))):
        g = G[p, q]
        L[rows[p], rows[p]] += g
        L[cols[q], cols[q]] += g
        L[rows[p], cols[q]] -= g
        L[cols[q], rows[p]] -= g
V_A = rng.normal(size=nA_)
# A driven, C at virtual ground, B floating: solve Kirchhoff for the B voltages.
V_B = np.linalg.solve(L[np.ix_(ib, ib)], -L[np.ix_(ib, ia)] @ V_A)
I_C = -(L[np.ix_(ic, ia)] @ V_A + L[np.ix_(ic, ib)] @ V_B)
D = np.diag(G_BA.sum(1) + G_CB.sum(0))
formula = (G_CB @ np.linalg.inv(D) @ G_BA + G_CA) @ V_A
print("floating middle layer -> I_C = (G_CB D^-1 G_BA + G_CA) V_A:", np.allclose(I_C, formula))
print("rank of the through-B path:", np.linalg.matrix_rank(G_CB @ np.linalg.inv(D) @ G_BA),
      f"(B has {nB_} wires)")

# --- Figure -----------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 6.5))
pts = np.array(list(points.values()))
colours = {"A": "#1b6ca8", "B": "#c0392b", "C": "#2e8b57"}
for a in range(n):
    p, q = points[(a, 0)], points[(a, n - 1)]
    ax.plot(*zip(p, q), color=colours["A"], lw=2, zorder=1)
    ax.annotate(f"a={a}", p, xytext=(10, 0), textcoords="offset points",
                color=colours["A"], va="center", fontsize=9)
for b in range(n):
    p, q = points[(0, b)], points[(n - 1, b)]
    ax.plot(*zip(p, q), color=colours["B"], lw=2, zorder=1)
    ax.annotate(f"b={b}", p, xytext=(4, -16), textcoords="offset points",
                color=colours["B"], fontsize=9)
for s in range(2 * n - 1):
    on_wire = [points[(a, s - a)] for a in range(n) if 0 <= s - a < n]
    p, q = np.array(on_wire[0]), np.array(on_wire[-1])
    d = nC[::-1] * np.array([-1, 1]) * 0.45  # direction along the C wire
    if d @ (q - p) < 0 or len(on_wire) == 1:
        d = -d if len(on_wire) > 1 else d
    ax.plot(*zip(p - d, q + d), color=colours["C"], lw=2, zorder=1)
    ax.annotate(f"c={s}", q + d, xytext=(3, 3), textcoords="offset points",
                color=colours["C"], fontsize=9)
ax.scatter(pts[:, 0], pts[:, 1], s=45, color="black", zorder=2)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("Tri-grid: A-wire a and B-wire b always meet on C-wire c = a + b\n"
             f"({n} x {n} inputs, {2 * n - 1} outputs, as in a discrete convolution)",
             fontsize=11)
fig.tight_layout()
fig.savefig("trigrid_index_rule.png", dpi=150)
print("saved trigrid_index_rule.png")
