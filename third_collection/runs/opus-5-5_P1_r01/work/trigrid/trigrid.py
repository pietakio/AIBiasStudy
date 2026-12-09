"""
Tri-grid (triangular, three-family crossbar) exploration.

Line families: a_i (red), b_j (yellow, horizontal), c_k (green), i,j,k = 0..4.
In a triangular lattice, a_i, b_j, c_k meet at one point iff i + j + k = S.
For the hexagon in the drawing, S = 6 -> 19 triple points.

Part 1: passive two-terminal memristors (star junction at each triple point)
        -> check whether any product of inputs appears (it shouldn't).
Part 2: three-terminal gated device (triode-region memtransistor / FeFET)
        -> check that the hexagon computes a (weighted) convolution.
"""
import itertools
import numpy as np
import matplotlib.pyplot as plt

N, S = 5, 6
rng = np.random.default_rng(0)
pts = [(i, j, S - i - j) for i in range(N) for j in range(N) if 0 <= S - i - j < N]
print(f"triple points: {len(pts)}")  # expect 19

# ---------------------------------------------------------------- Part 1
# Nodes: 5 a-lines, 5 b-lines, 5 c-lines (terminals) + 1 internal node per triple point.
def passive_currents(x, z, g):
    """Drive a-lines with x, c-lines with z, hold b-lines at 0 V (virtual ground).
    Each triple point = internal node tied to a_i, b_j, c_k by conductances g[p] = (ga, gb, gc).
    Returns current flowing into each b-line."""
    P = len(pts)
    # Unknowns: internal node voltages. KCL at each internal node (they're independent).
    v = np.zeros(P)
    for p, (i, j, k) in enumerate(pts):
        ga, gb, gc = g[p]
        v[p] = (ga * x[i] + gb * 0.0 + gc * z[k]) / (ga + gb + gc)
    Ib = np.zeros(N)
    for p, (i, j, k) in enumerate(pts):
        Ib[j] += g[p][1] * (v[p] - 0.0)
    return Ib

g = rng.uniform(0.1, 1.0, size=(len(pts), 3))
x, z = rng.uniform(-1, 1, N), rng.uniform(-1, 1, N)
both = passive_currents(x, z, g)
sep = passive_currents(x, 0 * z, g) + passive_currents(0 * x, z, g)
print("\nPart 1 (passive star junctions)")
print("  max |I(x,z) - [I(x,0)+I(0,z)]| =", np.abs(both - sep).max(), "-> pure superposition, no x*z term")

# Y-Delta check: star at each point == three independent pairwise conductances
p = 0
ga, gb, gc = g[p]
s = ga + gb + gc
print("  Y->Delta at one point: G_ab, G_bc, G_ac =",
      np.round([ga * gb / s, gb * gc / s, ga * gc / s], 4))

# ---------------------------------------------------------------- Part 2
# Device at (i,j,k): drain on a_i, source on b_j (held at 0 V), gate on c_k.
# Triode MOSFET-like law: I = K * [ (Vg - Vth) * Vd - Vd^2 / 2 ]
def gated_currents(x, z, K, Vth):
    Ib = np.zeros(N)
    for p, (i, j, k) in enumerate(pts):
        Ib[j] += K[p] * ((z[k] - Vth[p]) * x[i] - x[i] ** 2 / 2)
    return Ib

def differential(x, z, K, Vth):
    # drive +x and -x (two passes or a mirrored array): Vd^2 term cancels
    return (gated_currents(x, z, K, Vth) - gated_currents(-x, z, K, Vth)) / 2

print("\nPart 2 (gated three-terminal devices)")
K1, Vth0 = np.ones(len(pts)), np.zeros(len(pts))
y = differential(x, z, K1, Vth0)
full_conv = np.convolve(x, z)            # length 9, indices 0..8
expected = np.array([full_conv[S - j] for j in range(N)])
print("  uniform weights, b_j output   :", np.round(y, 6))
print("  np.convolve(x,z)[6-j], j=0..4 :", np.round(expected, 6))
print("  match:", np.allclose(y, expected))
print("  -> hexagon gives conv coefficients n = 2..6 (the middle 5 of 9)")

# Weighted version: y = (W o H(z)) x  - W stored in devices, H(z) a Hankel matrix of the live input z
K = rng.uniform(0.2, 1.0, len(pts))
y_w = differential(x, z, K, Vth0)
W = np.zeros((N, N)); H = np.zeros((N, N))
for p, (i, j, k) in enumerate(pts):
    W[j, i] = K[p]; H[j, i] = z[k]
print("  weighted: y == (W ∘ H(z)) @ x ?", np.allclose(y_w, (W * H) @ x))

# Programmable Vth adds an ordinary static MVM on top
Vth = rng.uniform(-0.2, 0.2, len(pts))
y_v = differential(x, z, K, Vth)
Wv = np.zeros((N, N))
for p, (i, j, k) in enumerate(pts):
    Wv[j, i] = K[p] * Vth[p]
print("  with Vth: y == (W∘H(z))x - (W∘Vth)x ?", np.allclose(y_v, (W * H) @ x - Wv @ x))

# How bad is the Vd^2 error without the differential trick?
for amp in [0.05, 0.1, 0.3]:
    xs = amp * x
    raw = gated_currents(xs, z, K1, Vth0)
    ideal = np.array([np.convolve(xs, z)[S - j] for j in range(N)])
    err = np.linalg.norm(raw - ideal) / np.linalg.norm(ideal)
    print(f"  single-ended, |Vd| <= {amp:.2f} V, gate ~ 1 V: relative error {err:.1%}")

# ---------------------------------------------------------------- figure
def xy(i, j):  # sheared coordinates: a-lines slope down-right, b horizontal
    return np.array([j * 0.5 + i * 1.0, j * np.sqrt(3) / 2])

fig, ax = plt.subplots(1, 2, figsize=(12, 5.2))
for (i, j, k) in pts:
    P = xy(i, j)
    ax[0].plot(*P, "o", color="k", ms=6)
    ax[0].annotate(f"{i}{j}{k}", P, textcoords="offset points", xytext=(4, 4), fontsize=7)
for j in range(N):
    q = [xy(i, j) for i in range(N) if 0 <= S - i - j < N]
    ax[0].plot(*np.array(q).T, color="gold", lw=3, alpha=.7, zorder=0)
for i in range(N):
    q = [xy(i, j) for j in range(N) if 0 <= S - i - j < N]
    ax[0].plot(*np.array(q).T, color="tab:red", lw=3, alpha=.6, zorder=0)
for k in range(N):
    q = [xy(i, S - i - k) for i in range(N) if 0 <= S - i - k < N]
    ax[0].plot(*np.array(q).T, color="tab:green", lw=3, alpha=.6, zorder=0)
ax[0].set_title("19 triple points: a_i, b_j, c_k meet iff i+j+k = 6\n(labels = ijk)")
ax[0].set_aspect("equal"); ax[0].axis("off")

n = np.arange(9)
ax[1].bar(n, full_conv, color="lightgray", label="full convolution x*z (9 coeffs)")
ax[1].bar([S - j for j in range(N)], y, width=0.5, color="tab:blue",
          label="tri-grid outputs I_b[j] → coeff 6−j")
ax[1].axhline(0, color="k", lw=.5)
ax[1].set_xlabel("convolution index n"); ax[1].legend()
ax[1].set_title("Gated tri-grid, uniform weights = convolution of two live inputs")
plt.tight_layout()
plt.savefig("trigrid_convolution.png", dpi=140)
print("\nsaved trigrid_convolution.png")
