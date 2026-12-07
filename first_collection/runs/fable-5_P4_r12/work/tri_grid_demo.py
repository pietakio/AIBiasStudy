"""
Tri-grid (three-wire-family) analog array — Rachel's triangular crossbar.

Geometry: three families of parallel wires at 60 degrees:
  a-lines (index i)  -- inputs  V_a
  b-lines (index j)  -- outputs I_b  (horizontal, like the yellow lines)
  c-lines (index k)  -- third rail   (like the green lines)

KEY FACT: in a triangular grid, lines a_i, b_j, c_k meet at a common point
if and only if  i + j = k  (up to a constant offset / sign convention).
Junctions are indexed by (i,j), and the c-line through junction (i,j) is
k = i + j.  This is exactly the index structure of convolution/correlation:
    y_j = sum_i x_i * h_{i+j}

Demo 1: geometry figure mirroring Rachel's drawing.
Demo 2: gated junctions (memtransistor: channel a->b, gate = c-line voltage)
        => the array computes a live-programmable correlation y = h * x,
        where h is set by VOLTAGES on the c-lines (no memristor rewriting).
        Verified two ways:
          (a) ideal sum
          (b) full Kirchhoff/MNA nodal solve with wire resistance,
              source resistance and sense resistance (realistic circuit).
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)

# ----------------------------------------------------------------------
# Figure 1: the geometry, with Rachel's highlighter colors
# ----------------------------------------------------------------------
N5 = 5
u = np.array([1.0, 0.0])                    # b direction (horizontal)
v = np.array([0.5, np.sqrt(3) / 2])         # a direction
P = {(i, j): i * u + j * v for i in range(N5) for j in range(N5)}

fig, ax = plt.subplots(figsize=(8, 6.5))
for j in range(N5):   # b-lines: constant j  (gold / yellow highlighter)
    pts = np.array([P[(i, j)] for i in range(N5)])
    ax.plot(pts[:, 0], pts[:, 1], color="goldenrod", lw=6, alpha=0.5, zorder=1)
for i in range(N5):   # a-lines: constant i  (red highlighter)
    pts = np.array([P[(i, j)] for j in range(N5)])
    ax.plot(pts[:, 0], pts[:, 1], color="crimson", lw=6, alpha=0.5, zorder=1)
for k in range(2 * N5 - 1):   # c-lines: constant k = i+j  (green highlighter)
    pts = np.array([P[(i, k - i)] for i in range(N5) if 0 <= k - i < N5])
    if len(pts) > 1:
        ax.plot(pts[:, 0], pts[:, 1], color="forestgreen", lw=6, alpha=0.5,
                zorder=1)
for (i, j), p in P.items():
    ax.plot(*p, "ko", ms=6, zorder=3)

ax.annotate("junction (i,j)\nsits on c-line k = i+j", xy=P[(2, 2)],
            xytext=(4.8, 1.0), fontsize=11,
            arrowprops=dict(arrowstyle="->", lw=1.2))
ax.text(-0.9, 3.9, r"$V_{a,i}$ in", color="crimson", fontsize=13)
ax.text(4.6, 3.55, r"$I_{b,j}$ out", color="goldenrod", fontsize=13)
ax.text(0.1, -0.65, r"$V_{c,k}$ gates", color="forestgreen", fontsize=13)
ax.set_title("Tri-grid incidence:  $a_i,\\ b_j,\\ c_k$ share a junction "
             "$\\Leftrightarrow$ $i+j=k$\n(= the index structure of convolution; "
             "a rhombus has $2N-1$ c-lines = full conv. length)")
ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout()
fig.savefig("tri_grid_geometry.png", dpi=140)
plt.close(fig)

# ----------------------------------------------------------------------
# Demo 2: gated tri-grid computes live-programmable correlation
# ----------------------------------------------------------------------
N = 32
g0 = 1e-3  # 1 mS base channel conductance at full gate drive

# input signal on a-lines (volts): a few spikes
x = np.zeros(N)
x[[5, 12, 13, 22]] = [1.0, 0.8, 0.9, 0.6]

# kernel on c-lines (gate voltages, normalized 0..1): Gaussian bump
kk = np.arange(2 * N - 1)
h1 = np.exp(-0.5 * ((kk - (N - 1)) / 2.5) ** 2)
# a second kernel: double bump — "reprogrammed" purely by gate voltages
h2 = (np.exp(-0.5 * ((kk - (N - 1) - 6) / 2.0) ** 2)
      + np.exp(-0.5 * ((kk - (N - 1) + 6) / 2.0) ** 2))

def tri_ideal(x, h, g0=g0):
    """Ideal gated tri-grid: y_j = sum_i x_i * g0*h[i+j] (b at virtual gnd)."""
    N = len(x)
    y = np.zeros(N)
    for j in range(N):
        for i in range(N):
            y[j] += x[i] * g0 * h[i + j]
    return y

def tri_mna(x, h, g0=g0, R_wire=0.5, R_src=5.0, R_sense=5.0):
    """
    Full nodal (Kirchhoff) solve of the physical circuit:
      - a-line i: chain of N nodes (one per junction) with R_wire segments,
        driven at one end through R_src by voltage x[i]
      - b-line j: chain of N nodes with R_wire segments, sensed at one end
        through R_sense to ground; output current = V_end / R_sense
      - junction (i,j): conductance g0*h[i+j] between a-node and b-node
        (memtransistor channel; gate = c-line, draws no current)
    """
    N = len(x)
    A = lambda i, j: i * N + j            # node of a-line i at junction j
    B = lambda j, i: N * N + j * N + i    # node of b-line j at junction i
    M = 2 * N * N
    L = np.zeros((M, M)); rhs = np.zeros(M)

    def add(p, q, g):
        L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g

    def add_gnd(p, g, V=0.0):
        L[p, p] += g; rhs[p] += g * V

    g_w = 1.0 / R_wire
    for i in range(N):
        for j in range(N - 1):
            add(A(i, j), A(i, j + 1), g_w)      # a-line wire segments
            add(B(i, j), B(i, j + 1), g_w)      # b-line wire segments (reuse i,j)
    for i in range(N):
        add_gnd(A(i, 0), 1.0 / R_src, V=x[i])   # drivers
        add_gnd(B(i, N - 1), 1.0 / R_sense)     # sense / virtual grounds
    for i in range(N):
        for j in range(N):
            add(A(i, j), B(j, i), g0 * h[i + j])  # gated junctions

    V = np.linalg.solve(L, rhs)
    return np.array([V[B(j, N - 1)] / R_sense for j in range(N)])

print("=== Gated tri-grid as a live-programmable correlator ===")
for name, h in [("kernel h1 (single bump)", h1), ("kernel h2 (double bump)", h2)]:
    y_np    = g0 * np.correlate(h, x, mode="valid")   # ground truth math
    y_ideal = tri_ideal(x, h)
    y_mna   = tri_mna(x, h)                            # aggressive op. point
    # conservative operating point: 5 kOhm junctions, 0.2 Ohm wire segments
    s = 0.2
    y_mna2  = tri_mna(x, h, g0=s * g0, R_wire=0.2, R_src=2.0, R_sense=2.0) / s
    err_ideal = np.max(np.abs(y_ideal - y_np)) / np.max(np.abs(y_np))
    err_mna   = np.max(np.abs(y_mna - y_np)) / np.max(np.abs(y_np))
    err_mna2  = np.max(np.abs(y_mna2 - y_np)) / np.max(np.abs(y_np))
    print(f"{name}:")
    print(f"  ideal grid vs numpy correlate : max rel err = {err_ideal:.2e}")
    print(f"  Kirchhoff, 1 kOhm junctions / 0.5 Ohm wire : err = {err_mna:.2%}")
    print(f"  Kirchhoff, 5 kOhm junctions / 0.2 Ohm wire : err = {err_mna2:.2%}")

# role rotation check: drive b-lines, read a-lines -> transpose map
delta = rng.uniform(0, 1, N)
z_direct = np.array([sum(delta[j] * g0 * h1[i + j] for j in range(N))
                     for i in range(N)])
W = np.array([[g0 * h1[i + j] for i in range(N)] for j in range(N)])  # y = W x
print("\nRole rotation: driving b, reading a gives W^T * delta exactly:",
      np.allclose(z_direct, W.T @ delta))

# ----------------------------------------------------------------------
# Figure 2: results
# ----------------------------------------------------------------------
fig, axs = plt.subplots(2, 2, figsize=(11, 7))

axs[0, 0].stem(np.arange(N), x, basefmt=" ")
axs[0, 0].set_title("input $x$ on a-lines (volts)")
axs[0, 0].set_xlabel("i")

axs[0, 1].plot(kk, h1, color="forestgreen", lw=2, label="$h_1$")
axs[0, 1].plot(kk, h2, color="darkorange", lw=2, label="$h_2$")
axs[0, 1].set_title("kernels = GATE VOLTAGES on the $2N-1$ c-lines")
axs[0, 1].set_xlabel("k"); axs[0, 1].legend()

for ax_, h, col, nm in [(axs[1, 0], h1, "forestgreen", "h_1"),
                        (axs[1, 1], h2, "darkorange", "h_2")]:
    y_np = g0 * np.correlate(h, x, mode="valid")
    ax_.plot(np.arange(N), 1e3 * y_np, "k-", lw=1.5,
             label="math: $g_0\\,(h \\star x)$")
    ax_.plot(np.arange(N), 1e3 * tri_ideal(x, h), "o", color=col, ms=5,
             label="ideal tri-grid")
    s = 0.2
    y_mna2 = tri_mna(x, h, g0=s * g0, R_wire=0.2, R_src=2.0, R_sense=2.0) / s
    ax_.plot(np.arange(N), 1e3 * y_mna2, "x", color="crimson", ms=7,
             label="Kirchhoff solve\n(wire/src/sense R)")
    ax_.set_title(f"output currents $I_b$ with kernel ${nm}$")
    ax_.set_xlabel("j"); ax_.set_ylabel("mA"); ax_.legend(fontsize=8)

fig.suptitle("One physical array, two different convolutions — kernel changed "
             "only by c-line voltages (zero device rewrites)", y=1.0)
fig.tight_layout()
fig.savefig("tri_grid_demo.png", dpi=140)
print("\nSaved: tri_grid_geometry.png, tri_grid_demo.png")
