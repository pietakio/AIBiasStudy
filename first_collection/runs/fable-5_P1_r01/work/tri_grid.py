"""
Tri-grid (triangular) memristor array — nodal-analysis demo.

Geometry: three wire families.
  a-lines  i = 0..N-1   (driven with vector x)
  c-lines  k = 0..N-1   (driven with vector y, or grounded)
  b-lines  m = 0..2N-2  (held at virtual ground, currents read out)

Triple point (i,k) lies on b-line m = i + k.
Each node has three two-terminal devices in a star:
  a_i --Ga(i,k)--> node --Gb--> b_{i+k},  c_k --Gc--> node.

Because each node connects ONLY to the three rails (not to other nodes),
KCL decouples per node and we can solve each node exactly.
"""

import numpy as np

rng = np.random.default_rng(7)
N = 8
M = 2 * N - 1


# ----------------------------------------------------------------------
# Part 1: LINEAR devices
# ----------------------------------------------------------------------
def solve_linear(x, y, Ga, Gb, Gc):
    """Node voltages and b-line currents for linear star devices.
    Ga, Gc: (N,N) arrays indexed [i,k]; Gb scalar or (N,N)."""
    Gb = np.broadcast_to(np.asarray(Gb, float), (N, N))
    S = Ga + Gb + Gc
    V = (Ga * x[:, None] + Gc * y[None, :]) / S          # node voltages
    Ib = np.zeros(M)
    I_nodes = Gb * V                                      # current into each b-line
    for i in range(N):
        for k in range(N):
            Ib[i + k] += I_nodes[i, k]
    return Ib


# Tie conductances along the c-direction: Ga depends only on k (the "tap index")
g_tap = rng.uniform(0.2, 1.0, N)          # programmed kernel conductances
Ga = np.tile(g_tap, (N, 1))               # Ga[i,k] = g_tap[k]
Gb, Gc = 1.0, 0.5
x = rng.normal(0, 1, N)
y = rng.normal(0, 1, N)

# (1a) c-lines grounded -> pure convolution with effective kernel gamma
gamma = g_tap * Gb / (g_tap + Gb + Gc)    # current-divider transconductance
Ib = solve_linear(x, np.zeros(N), Ga, Gb, Gc)
ref = np.convolve(x, gamma)
print("=== Linear tri-grid, c grounded: I_b vs convolve(x, gamma) ===")
print("max |error| =", np.max(np.abs(Ib - ref)))

# (1b) both x and y driven -> conv(gamma,x) + box-spread of (h*y)
h = Gc * Gb / (g_tap + Gb + Gc)
Ib2 = solve_linear(x, y, Ga, Gb, Gc)
ref2 = np.convolve(x, gamma) + np.convolve(np.ones(N), h * y)
print("\n=== Linear tri-grid, x and y driven: two-operand linear combine ===")
print("max |error| =", np.max(np.abs(Ib2 - ref2)))

# (1c) role rotation: drive b-lines with z, read a-lines  -> CORRELATION
#      I_a[i] = sum_k  gamma'_k  z_{i+k}   (transposed convolution / matched filter)
z = rng.normal(0, 1, M)
def solve_backward(z, Ga, Gb, Gc):
    S = Ga + Gb + Gc
    Ia = np.zeros(N)
    for i in range(N):
        for k in range(N):
            v = Gb * z[i + k] / S[i, k]          # a,c grounded; b driven
            Ia[i] += Ga[i, k] * v
    return Ia
Ia = solve_backward(z, Ga, Gb, Gc)
gamma_corr = np.array([np.sum(gamma * z[i:i + N]) for i in range(N)])
print("\n=== Role rotation (drive b, read a): correlation readout ===")
print("max |error| =", np.max(np.abs(Ia - gamma_corr)))


# ----------------------------------------------------------------------
# Part 2: NONLINEAR (quadratic) devices -> true product of two LIVE inputs
#   device current f(u) = G1*u + G2*u^2  for the a- and c-arm devices
#   Differential measurement isolates the bilinear term ~ x_i * y_k,
#   and the geometry sums it along anti-diagonals  ->  I_b ~ conv(x, y).
# ----------------------------------------------------------------------
G1, G2 = 1.0, 0.8
Gb_nl = 1.0

def f(u):
    return G1 * u + G2 * u * u

def solve_node_nl(xi, yk):
    """Newton solve: f(xi - v) + f(yk - v) = Gb*v  for node voltage v."""
    v = 0.0
    for _ in range(60):
        F = f(xi - v) + f(yk - v) - Gb_nl * v
        dF = -(G1 + 2 * G2 * (xi - v)) - (G1 + 2 * G2 * (yk - v)) - Gb_nl
        step = F / dF
        v -= step
        if abs(step) < 1e-15:
            break
    return v

def solve_nl(x, y):
    Ib = np.zeros(M)
    for i in range(N):
        for k in range(N):
            Ib[i + k] += Gb_nl * solve_node_nl(x[i], y[k])
    return Ib

amp = 0.1                      # small-signal drive (volts)
xs = amp * rng.normal(0, 1, N)
ys = amp * rng.normal(0, 1, N)

# 4-measurement bilinear extraction:
B = 0.5 * (solve_nl(xs, ys) - solve_nl(xs, -ys)
           - solve_nl(np.zeros(N), ys) + solve_nl(np.zeros(N), -ys))
conv_xy = np.convolve(xs, ys)
scale = (B @ conv_xy) / (conv_xy @ conv_xy)       # single LS scale factor
rel_err = np.linalg.norm(B - scale * conv_xy) / np.linalg.norm(scale * conv_xy)
print("\n=== Nonlinear nodes + differential drive: live convolution x*y ===")
print(f"fitted scale = {scale:.6f}, relative error = {rel_err:.2e}")

# polynomial-multiplication sanity check at tiny amplitude (error -> 0)
for a in [0.1, 0.03, 0.01]:
    xs2, ys2 = a * rng.normal(0, 1, N), a * rng.normal(0, 1, N)
    B2 = 0.5 * (solve_nl(xs2, ys2) - solve_nl(xs2, -ys2)
                - solve_nl(np.zeros(N), ys2) + solve_nl(np.zeros(N), -ys2))
    c2 = np.convolve(xs2, ys2)
    s2 = (B2 @ c2) / (c2 @ c2)
    e2 = np.linalg.norm(B2 - s2 * c2) / np.linalg.norm(s2 * c2)
    print(f"  amplitude {a:5.2f}:  relative error = {e2:.2e}")

# ----------------------------------------------------------------------
# Figure
# ----------------------------------------------------------------------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 3, figsize=(14, 4))
mm = np.arange(M)

axes[0].stem(mm, ref, linefmt="C0-", markerfmt="C0o", basefmt=" ",
             label="np.convolve(x, $\\gamma$)")
axes[0].plot(mm, Ib, "kx", ms=9, label="tri-grid $I_b$ (nodal analysis)")
axes[0].set_title("Linear devices, weights tied along c-lines:\nnative Toeplitz convolution")
axes[0].set_xlabel("b-line index $m$"); axes[0].legend()

axes[1].stem(np.arange(N), gamma_corr, linefmt="C1-", markerfmt="C1o", basefmt=" ",
             label="correlation $\\sum_k \\gamma_k z_{i+k}$")
axes[1].plot(np.arange(N), Ia, "kx", ms=9, label="drive b, read a")
axes[1].set_title("Role rotation:\nsame array computes correlation (backward pass)")
axes[1].set_xlabel("a-line index $i$"); axes[1].legend()

axes[2].stem(mm, scale * conv_xy, linefmt="C2-", markerfmt="C2o", basefmt=" ",
             label="scale $\\cdot$ np.convolve(x, y)")
axes[2].plot(mm, B, "kx", ms=9, label="nonlinear tri-grid, diff. drive")
axes[2].set_title("Quadratic nodes + differential drive:\nlive product conv $x*y$ (poly. multiply)")
axes[2].set_xlabel("b-line index $m$"); axes[2].legend()

fig.suptitle(f"Triangular (tri-grid) resistive array, N={N}, {M} b-lines", y=1.02)
fig.tight_layout()
fig.savefig("tri_grid_demo.png", dpi=130, bbox_inches="tight")
print("\nsaved figure: tri_grid_demo.png")
