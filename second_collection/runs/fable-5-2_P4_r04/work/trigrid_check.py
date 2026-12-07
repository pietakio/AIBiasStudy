"""Two checks on the tri-grid idea, plus a figure of the geometry assumed.

Check 1: three wire families joined pairwise by two-terminal conductances.
         Drive A, ground C, let B float. Compare a full nodal solve against
         the closed form  I_C = (G_CA + G_CB D_B^-1 G_BA) V_A.

Check 2: three wire families at 0/60/120 degrees meeting at triple points.
         Find, by actual line intersection, which C wire passes through each
         A-B crossing, then sum products along the wires and compare with
         numpy's convolution and correlation.
"""
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)

# ---------------------------------------------------------------- check 1
nA, nB, nC = 4, 3, 5
G_AB = rng.uniform(0.1, 1.0, (nA, nB))
G_BC = rng.uniform(0.1, 1.0, (nB, nC))
G_AC = rng.uniform(0.1, 1.0, (nA, nC))

n = nA + nB + nC
W = np.zeros((n, n))
A, B, C = slice(0, nA), slice(nA, nA + nB), slice(nA + nB, n)
W[A, B], W[B, C], W[A, C] = G_AB, G_BC, G_AC
W = W + W.T
L = np.diag(W.sum(1)) - W  # weighted graph Laplacian: I = L V

V_A = rng.uniform(-1, 1, nA)
# B floats: zero net current into each B node, with V_C = 0
V_B = np.linalg.solve(L[B, B], -L[B, A] @ V_A)
V = np.concatenate([V_A, V_B, np.zeros(nC)])
I_C_nodal = -(L @ V)[C]  # current delivered into the grounded C wires

D_B = np.diag(G_AB.sum(0) + G_BC.sum(1))
G_eff = G_AC.T + G_BC.T @ np.linalg.inv(D_B) @ G_AB.T
I_C_formula = G_eff @ V_A

print("check 1  max |nodal - formula| =", np.abs(I_C_nodal - I_C_formula).max())
print("         rank of floating-layer term =",
      np.linalg.matrix_rank(G_BC.T @ np.linalg.inv(D_B) @ G_AB.T), "(n_B = %d)" % nB)

# ---------------------------------------------------------------- check 2
N = 6
e1 = np.array([1.0, 0.0])
e2 = np.array([0.5, np.sqrt(3) / 2])
M = np.column_stack([e1, e2])  # lattice coords (u, v) -> xy


def cross_AB(a, b):
    """A wire a: u = a (runs along e2).  B wire b: v = b (runs along e1)."""
    return M @ np.array([a, b], float)


# C wires run along e1 - e2 (120 degrees); wire c passes through c*e1.
c_dir = e1 - e2
c_normal = np.array([-c_dir[1], c_dir[0]])
c_offsets = np.array([(c * e1) @ c_normal for c in range(2 * N - 1)])

c_of = np.full((N, N), -1)
for a in range(N):
    for b in range(N):
        d = np.abs(cross_AB(a, b) @ c_normal - c_offsets)
        assert d.min() < 1e-9, "no C wire passes through this A-B crossing"
        c_of[a, b] = d.argmin()

print("check 2  every A-B crossing lies on a C wire, and c == a + b:",
      bool((c_of == np.add.outer(np.arange(N), np.arange(N))).all()))

x = rng.uniform(-1, 1, N)
y = rng.uniform(-1, 1, N)
# multiplying cell: inputs on A and B, current collected on C
z = np.zeros(2 * N - 1)
for a in range(N):
    for b in range(N):
        z[c_of[a, b]] += x[a] * y[b]
print("         collect on C  vs np.convolve :", np.abs(z - np.convolve(x, y)).max())

# other role assignment: inputs on A and C, current collected on B
yc = rng.uniform(-1, 1, 2 * N - 1)
r = np.zeros(N)
for a in range(N):
    for b in range(N):
        r[b] += x[a] * yc[c_of[a, b]]
print("         collect on B  vs np.correlate:",
      np.abs(r - np.correlate(yc, x, mode="valid")).max())

# ---------------------------------------------------------------- figure
fig, axes = plt.subplots(1, 2, figsize=(13, 6.2))
colA, colB, colC = "#7b3fa0", "#1f8a70", "#d9822b"
n_draw = 4


def draw(ax, shift, title):
    ext = 0.6
    for a in range(n_draw):
        p, q = M @ [a, -ext], M @ [a, n_draw - 1 + ext]
        ax.plot([p[0], q[0]], [p[1], q[1]], color=colA, lw=2.5, zorder=1)
        ax.text(*(q + [0.08, 0.12]), f"a={a}", color=colA, fontsize=10, ha="center")
    for b in range(n_draw):
        p, q = M @ [-ext, b], M @ [n_draw - 1 + ext, b]
        ax.plot([p[0], q[0]], [p[1], q[1]], color=colB, lw=2.5, zorder=1)
        ax.text(*(q + [0.12, 0.0]), f"b={b}", color=colB, fontsize=10, va="center")
    for c in range(2 * n_draw - 1):
        s = c + shift
        lo, hi = max(0, s - (n_draw - 1)) - ext, min(n_draw - 1, s) + ext
        p, q = M @ [lo, s - lo], M @ [hi, s - hi]
        ax.plot([p[0], q[0]], [p[1], q[1]], color=colC, lw=2.5, zorder=1)
        ax.text(*(q + [0.1, -0.16]), f"c={c}", color=colC, fontsize=10, ha="center")
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=12)


draw(axes[0], 0.0, "Triple points: all three wires meet\n(the C wire through crossing (a, b) is c = a + b)")
for a in range(n_draw):
    for b in range(n_draw):
        p = M @ [a, b]
        axes[0].plot(*p, "o", color="k", ms=11, zorder=3)
        axes[0].text(p[0], p[1], str(a + b), color="w", fontsize=7.5,
                     ha="center", va="center", zorder=4)

draw(axes[1], 0.5, "Pairwise crossings: third family shifted half a pitch\n(three separate matrices: A-B, B-C, A-C)")
for a in range(n_draw):
    for b in range(n_draw):
        axes[1].plot(*(M @ [a, b]), "s", color="k", ms=7, zorder=3)
for c in range(2 * n_draw - 1):
    s = c + 0.5
    for a in range(n_draw):
        if -0.01 <= s - a <= n_draw - 1 + 0.01:
            axes[1].plot(*(M @ [a, s - a]), "D", color=colA, mec="k", ms=7, zorder=3)
    for b in range(n_draw):
        if -0.01 <= s - b <= n_draw - 1 + 0.01:
            axes[1].plot(*(M @ [s - b, b]), "^", color=colB, mec="k", ms=8, zorder=3)

fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid_geometry.png", dpi=140)
print("figure saved")
