"""Tri-grid sanity checks: (1) pairwise two-terminal network, (2) triple-point multiplier lattice."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
n = 5

# ---------- 1. Pairwise version: three conductance matrices on a tripartite network ----------
G_AB = rng.uniform(0.1, 1, (n, n))
G_BC = rng.uniform(0.1, 1, (n, n))
G_AC = rng.uniform(0.1, 1, (n, n))

# Full nodal (Laplacian) solve. Node order: A (0..n-1), B (n..2n-1), C (2n..3n-1)
W = np.zeros((3 * n, 3 * n))
W[:n, n:2 * n] = G_AB
W[n:2 * n, 2 * n:] = G_BC
W[:n, 2 * n:] = G_AC
W = W + W.T
L = np.diag(W.sum(1)) - W

x = rng.uniform(-1, 1, n)           # voltages on A
A, B, C = slice(0, n), slice(n, 2 * n), slice(2 * n, 3 * n)

# Mode "floating B": A driven at x, C held at 0 V (sensed), B left floating (zero net current)
V = np.zeros(3 * n)
V[A] = x
V[B] = np.linalg.solve(L[B, B], -L[B, A] @ x)       # KCL on B wires
I_C_full = -(L[C] @ V)                               # current flowing into the C sense amps

D = np.diag(G_AB.sum(0) + G_BC.sum(1))               # total conductance hanging on each B wire
M_eff = G_AC.T + G_BC.T @ np.linalg.inv(D) @ G_AB.T
print("floating-B: closed form matches nodal solve:", np.allclose(I_C_full, M_eff @ x))

# Linearity in the inputs (superposition) vs. non-linearity in the stored conductances
x2 = rng.uniform(-1, 1, n)
print("linear in input voltages:", np.allclose(M_eff @ (x + x2), M_eff @ x + M_eff @ x2))
hidden = G_BC.T @ np.linalg.inv(D) @ G_AB.T
D2 = np.diag(2 * G_AB.sum(0) + G_BC.sum(1))
hidden2 = G_BC.T @ np.linalg.inv(D2) @ (2 * G_AB).T
print("doubling G_AB doubles the hidden path? ", np.allclose(hidden2, 2 * hidden))

# Mode "grounded B": A driven with +x, C driven with -x, read B -> signed weights
I_B = G_AB.T @ x + G_BC @ (-x)
print("signed-weight mode matches (G_AB^T - G_BC) x:", np.allclose(I_B, (G_AB.T - G_BC) @ x))

# ---------- 2. Triple-point version: multiplier at every lattice point, third wire = anti-diagonal ----------
a = rng.uniform(-1, 1, n)
b = rng.uniform(-1, 1, n)
I_k = np.zeros(2 * n - 1)
for i in range(n):
    for j in range(n):
        I_k[i + j] += a[i] * b[j]        # the device at (i, j) sits on C-wire number k = i + j
print("C-wire currents == convolution of the two inputs:", np.allclose(I_k, np.convolve(a, b)))
print("triple-point devices: %d  (a full n x n x n tensor would need %d)" % (n * n, n ** 3))

# ---------- figure: the two geometries ----------
fig, axes = plt.subplots(1, 2, figsize=(12, 5.6))
s3 = np.sqrt(3) / 2
e1, e2 = np.array([1.0, 0.0]), np.array([0.5, s3])
cols = {"A": "#d1495b", "B": "#2e86ab", "C": "#3a9a5c"}
m = 4

def draw_lines(ax, shift_c):
    for t in range(m):
        p, q = t * e2 - 0.75 * e1, t * e2 + (m - 0.25) * e1          # A wires: constant j (horizontal)
        ax.plot(*zip(p, q), color=cols["A"], lw=2.5, zorder=1)
        p, q = t * e1 - 0.75 * e2, t * e1 + (m - 0.25) * e2          # B wires: constant i
        ax.plot(*zip(p, q), color=cols["B"], lw=2.5, zorder=2)
    d = e2 - e1
    for k in range(2 * m - 1):                                      # C wires: constant i + j
        kk = k + shift_c
        lo, hi = max(-0.75, kk - (m - 0.25)), min(m - 0.25, kk + 0.75)   # clip to the A/B wire extents
        base = kk * e1
        p, q = base + lo * d, base + hi * d
        ax.plot(*zip(p, q), color=cols["C"], lw=2.5, zorder=3)
    ax.set_aspect("equal"); ax.axis("off")

ax = axes[0]
draw_lines(ax, 0.0)
for i in range(m):
    for j in range(m):
        ax.plot(*(i * e1 + j * e2), "o", color="k", ms=9, zorder=5)
ax.set_title("Version 1: triple points\none 3-terminal device per crossing; C-wire index k = i + j", fontsize=11)

ax = axes[1]
draw_lines(ax, 0.5)
for i in range(m):
    for j in range(m):
        ax.plot(*(i * e1 + j * e2), "s", color="#7b2d8e", ms=7, zorder=5)            # A-B crossings
        for dk in (-0.5, 0.5):
            k = i + j + dk
            if 0.49 <= k <= 2 * m - 2 + 0.51:
                ax.plot(*((i + dk) * e1 + j * e2), "s", color="#b8860b", ms=7, zorder=5)  # A-C
                ax.plot(*(i * e1 + (j + dk) * e2), "s", color="#1b7f79", ms=7, zorder=5)  # B-C
ax.set_title("Version 2: offset (kagome) lines\nthree families of 2-terminal devices: A-B, A-C, B-C", fontsize=11)

for name, c in cols.items():
    axes[0].plot([], [], color=c, lw=2.5, label="%s wires" % name)
axes[0].legend(loc="upper left", frameon=False)
fig.tight_layout()
fig.savefig("trigrid_geometries.png", dpi=140)
print("saved trigrid_geometries.png")
