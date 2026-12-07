"""Checks for the three-family ("tri-grid") memristor array idea.

1. Geometry: do the three wire families meet at triple points, and which wire
   indices meet there?  What changes if one family is shifted half a pitch?
2. Two-terminal devices: nodal analysis of the tripartite resistor network with
   the middle family floating, compared against the Schur-complement formula.
3. Three-terminal (gated) devices at triple points: currents collected on the
   third family, compared against a discrete convolution.
4. A figure of the two possible registrations.
"""
import itertools

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

rng = np.random.default_rng(0)
S3 = np.sqrt(3.0)

# Wire families, written as n . r = c * pitch, with unit normals n.
# A: horizontal wires.  B: wires at 60 deg.  C: wires at 120 deg.
PITCH = 1.0
NORMALS = {
    "A": np.array([0.0, 1.0]),
    "B": np.array([S3 / 2, -0.5]),
    "C": np.array([S3 / 2, 0.5]),
}


def crossing(f1, c1, f2, c2):
    """Point where wire c1 of family f1 crosses wire c2 of family f2."""
    m = np.array([NORMALS[f1], NORMALS[f2]])
    return np.linalg.solve(m, np.array([c1, c2]) * PITCH)


def c_offset(point):
    """Signed position of a point along the C-family normal, in pitches."""
    return NORMALS["C"] @ point / PITCH


# ---------------------------------------------------------------- 1. geometry
print("1. GEOMETRY")
N = 6
worst = 0.0
for j, i in itertools.product(range(N), range(N)):
    p = crossing("A", j, "B", i)
    worst = max(worst, abs(c_offset(p) - (i + j)))
print(f"   registered grid: A_j x B_i lies on C wire k = i + j "
      f"(max deviation {worst:.1e} pitches)")
print(f"   -> C wires needed to cover an N x N block of A-B crossings: {2 * N - 1}"
      f" for N = {N}")

# shifted registration: C wires sit at half-integer offsets
frac = []
for j, i in itertools.product(range(N), range(N)):
    d = c_offset(crossing("A", j, "B", i)) - 0.5   # C wires now sit at k + 0.5
    frac.append(abs(d - np.round(d)))
print(f"   C shifted by half a pitch: nearest C wire is {min(frac):.2f} pitches "
      "from every A-B crossing -> only pairwise crossings")

# hexagonal chip: how many of the wire pairs actually cross on-chip?
print("   hexagonal chip with 2n+1 wires per family:")
for n in (2, 5, 20, 100):
    w = 2 * n + 1
    inside = sum(1 for j, i in itertools.product(range(-n, n + 1), repeat=2)
                 if abs(i + j) <= n)
    print(f"     n={n:3d}: {inside:6d} of {w * w:6d} A-B pairs cross on-chip "
          f"({inside / w ** 2:.3f})")

# areal density at minimum pitch 2F
a = 2 / (S3 / 2)                 # lattice constant in F for wire pitch 2F
cell = (S3 / 2) * a * a          # area per lattice point, F^2
print(f"   area per lattice point at pitch 2F: {cell:.2f} F^2 "
      f"(square crossbar: 4 F^2)")
print(f"   3 pairwise devices per cell -> {cell / 3:.2f} F^2 per device")

# ------------------------------------------- 2. two-terminal tripartite network
print("\n2. TWO-TERMINAL DEVICES, FAMILY B FLOATING")
N = 5
G_ab = rng.uniform(0.1, 1.0, (N, N))   # device between A_i and B_j
G_bc = rng.uniform(0.1, 1.0, (N, N))   # device between B_j and C_k
G_ac = rng.uniform(0.1, 1.0, (N, N))   # device between A_i and C_k

# full conductance (Laplacian) matrix of the 3N-node network
W = np.zeros((3 * N, 3 * N))
W[:N, N:2 * N] = G_ab
W[N:2 * N, 2 * N:] = G_bc
W[:N, 2 * N:] = G_ac
W = W + W.T
L = np.diag(W.sum(1)) - W

x = rng.uniform(-1, 1, N)
a_idx, b_idx, c_idx = np.arange(N), np.arange(N, 2 * N), np.arange(2 * N, 3 * N)

# nodal analysis: V_A = x (driven), V_C = 0 (virtual ground), no current into B
v = np.zeros(3 * N)
v[a_idx] = x
v[b_idx] = np.linalg.solve(L[np.ix_(b_idx, b_idx)], -L[np.ix_(b_idx, a_idx)] @ x)
i_c_nodal = -(L @ v)[c_idx]            # current flowing into the C grounds

d_b = G_ab.sum(0) + G_bc.sum(1)        # total conductance hanging on each B wire
M_eff = G_ac.T + G_bc.T @ np.diag(1 / d_b) @ G_ab.T
print(f"   nodal solve vs  (G_CA + G_CB D_B^-1 G_BA) x : max diff "
      f"{np.max(np.abs(i_c_nodal - M_eff @ x)):.1e}")
print(f"   KCL residual on floating B wires: {np.max(np.abs((L @ v)[b_idx])):.1e}")
vb = v[b_idx]
print(f"   B voltages stay inside the input range: "
      f"{vb.min():.3f}..{vb.max():.3f} within {min(x.min(), 0):.3f}..{max(x.max(), 0):.3f}")

# all three families clamped: it is just a wider crossbar
y = rng.uniform(-1, 1, N)
v = np.concatenate([x, y, np.zeros(N)])
i_c = -(L @ v)[c_idx]
wide = np.hstack([G_ac.T, G_bc.T]) @ np.concatenate([x, y])
print(f"   A and B driven, C sensed vs N x 2N crossbar [G_CA | G_CB]: max diff "
      f"{np.max(np.abs(i_c - wide)):.1e}")

# ------------------------------------- 3. three-terminal devices at triple points
print("\n3. GATED DEVICES AT TRIPLE POINTS")
N = 8
x = rng.uniform(-1, 1, N)              # on B wires (index i): channel voltage
y = rng.uniform(-1, 1, N)              # on A wires (index j): gate voltage
g = rng.uniform(0.2, 1.0, (N, N))      # programmable gain of device at (i, j)


def collect_on_c(gain):
    """Sum device currents on whichever C wire geometrically passes each node."""
    out = np.zeros(2 * N - 1)
    for i, j in itertools.product(range(N), range(N)):
        k = int(round(c_offset(crossing("A", j, "B", i))))   # found from geometry
        out[k] += gain[i, j] * x[i] * y[j]                    # ideal multiplier
    return out


uniform = collect_on_c(np.ones((N, N)))
print(f"   uniform gains: C currents vs numpy.convolve(x, y): max diff "
      f"{np.max(np.abs(uniform - np.convolve(x, y))):.1e}")
weighted = collect_on_c(g)
ref = np.array([sum(g[i, k - i] * x[i] * y[k - i]
                    for i in range(N) if 0 <= k - i < N) for k in range(2 * N - 1)])
print(f"   programmed gains: matches z_k = sum_(i+j=k) g_ij x_i y_j: max diff "
      f"{np.max(np.abs(weighted - ref)):.1e}")
print(f"   independent weights: {N * N}; a general bilinear map to "
      f"{2 * N - 1} outputs would need {N * N * (2 * N - 1)}")

# ------------------------------------------------------------------ 4. figure
fig, axes = plt.subplots(1, 2, figsize=(12, 6.6))
colors = {"A": "tab:blue", "B": "tab:red", "C": "tab:green"}
R = 2.6
for ax, shift, title in (
    (axes[0], 0.0, "Registered: all three wires meet at each node\n"
                   "(triangular lattice, node (i, j) lies on C wire i + j)"),
    (axes[1], 0.5, "C family shifted half a pitch: pairwise crossings only\n"
                   "(kagome lattice, three separate device sites per cell)"),
):
    for fam, nrm in NORMALS.items():
        d = np.array([-nrm[1], nrm[0]])
        off = shift if fam == "C" else 0.0
        for c in np.arange(-4, 5):
            p0 = nrm * (c + off)
            ax.plot(*zip(p0 - 6 * d, p0 + 6 * d), color=colors[fam], lw=1.6,
                    label=fam if c == -4 else None)
    fams = ["A", "B", "C"]
    for f1, f2 in itertools.combinations(fams, 2):
        for c1, c2 in itertools.product(np.arange(-4, 5), repeat=2):
            o1 = shift if f1 == "C" else 0.0
            o2 = shift if f2 == "C" else 0.0
            p = crossing(f1, c1 + o1, f2, c2 + o2)
            if max(abs(p)) < R:
                ax.plot(*p, "o", color="k", ms=5 if shift else 8, zorder=5)
    ax.set_xlim(-R, R)
    ax.set_ylim(-R, R)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(title, fontsize=11)
    ax.legend(loc="upper right", title="wire family")
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid_registrations.png", dpi=130)
print("\nfigure saved: trigrid_registrations.png")
