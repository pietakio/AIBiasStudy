"""
Tri-grid crossbar: two quick sanity checks + a picture.

Check 1 (two-terminal memristors at every pairwise crossing, middle layer floating):
    the array computes a Schur complement / Kron reduction:
        I_C = -(G_CA + G_CB * D_B^-1 * G_BA) V_A
Check 2 (three-terminal multiplying device at every triple crossing):
    triple points obey k = i + j, so summing currents on the third wire family
    gives a discrete convolution (and reading a different family gives a correlation).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 6

# ---------------------------------------------------------------- Check 1
# Full nodal solve of the resistor network on the complete tripartite graph K_{N,N,N}.
G_AB = rng.uniform(0.1, 1.0, (N, N))   # conductance between A-wire a and B-wire b
G_BC = rng.uniform(0.1, 1.0, (N, N))
G_AC = rng.uniform(0.1, 1.0, (N, N))
V_A = rng.uniform(-1, 1, N)

W = np.zeros((3 * N, 3 * N))           # weighted adjacency, node order [A | B | C]
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
W[A, B] = G_AB; W[B, A] = G_AB.T
W[B, C] = G_BC; W[C, B] = G_BC.T
W[A, C] = G_AC; W[C, A] = G_AC.T
L = np.diag(W.sum(1)) - W              # graph Laplacian: I = L V

# A driven at V_A, C held at virtual ground (0 V), B floating (net current 0).
V_B = np.linalg.solve(L[B, B], -L[B, A] @ V_A)
V = np.concatenate([V_A, V_B, np.zeros(N)])
I_C_network = (L @ V)[C]               # current each C wire must sink/source

D_B = np.diag(G_AB.sum(0) + G_BC.sum(1))
M_eff = G_AC.T + G_BC.T @ np.linalg.inv(D_B) @ G_AB.T
I_C_formula = -M_eff @ V_A
print("Check 1  Schur complement:  max |network - formula| =",
      np.abs(I_C_network - I_C_formula).max())
print("         B voltages are conductance-weighted averages, all within "
      f"[{V_B.min():+.3f}, {V_B.max():+.3f}] of drive range [-1, 1]")

# ---------------------------------------------------------------- Check 2
# Build the lattice geometrically and *measure* which C-line each node sits on.
e1 = np.array([1.0, 0.0])
e2 = np.array([0.5, np.sqrt(3) / 2])
nvec = np.array([np.sqrt(3) / 2, 0.5])  # normal to the third (120 deg) wire family
spacing = e1 @ nvec                      # distance between adjacent C wires
k_of = np.zeros((N, N), int)
for i in range(N):
    for j in range(N):
        p = i * e1 + j * e2              # A-wire i crosses B-wire j here
        k_of[i, j] = int(round((p @ nvec) / spacing))
assert (k_of == np.add.outer(np.arange(N), np.arange(N))).all()
print(f"Check 2  geometry: every node (i,j) sits on C-wire k = i + j; "
      f"{N}+{N} input wires, {k_of.max() + 1} output wires (= 2N-1)")

x = rng.uniform(-1, 1, N)                # voltages on A wires
z = rng.uniform(-1, 1, N)                # voltages on B wires (the 'gates')
I_node = np.outer(x, z)                  # ideal multiplying device: I = x_i * z_j
y = np.zeros(2 * N - 1)
np.add.at(y, k_of, I_node)               # Kirchhoff sum on each C wire
print("         convolution:  max |C-wire currents - np.convolve(x,z)| =",
      np.abs(y - np.convolve(x, z)).max())

# Same hardware, different read-out family -> correlation instead of convolution.
u = rng.uniform(-1, 1, N)                # A wires
v = rng.uniform(-1, 1, 2 * N - 1)        # C wires now act as the second input
r = np.array([sum(u[i] * v[i + j] for i in range(N)) for j in range(N)])
print("         correlation:  max |B-wire currents - np.correlate(v,u)| =",
      np.abs(r - np.correlate(v, u, "valid")).max())

# Tie C-wire k to C-wire k+N (wrap-around) -> cyclic convolution.
y_cyc = np.zeros(N)
np.add.at(y_cyc, k_of % N, I_node)
ref = np.real(np.fft.ifft(np.fft.fft(x) * np.fft.fft(z)))
print("         cyclic conv:  max |wrapped currents - FFT reference| =",
      np.abs(y_cyc - ref).max())

# Per-node programmable weights (the memristive part) -> weighted convolution.
Wt = rng.uniform(0.1, 1.0, (N, N))
yw = np.zeros(2 * N - 1)
np.add.at(yw, k_of, Wt * I_node)
ref_w = np.array([sum(Wt[i, k - i] * x[i] * z[k - i]
                      for i in range(N) if 0 <= k - i < N) for k in range(2 * N - 1)])
print("         weighted conv: max err =", np.abs(yw - ref_w).max())

# ---------------------------------------------------------------- Picture
cols = {"A": "#d1495b", "B": "#00798c", "C": "#edae49"}
fig, axes = plt.subplots(1, 2, figsize=(13, 6.2))

def draw(ax, offset, title):
    n = 5
    ext = 0.7
    # A wires: parallel to e2 (index i).  B wires: parallel to e1 (index j).
    for i in range(n):
        p0, p1 = i * e1 - ext * e2, i * e1 + (n - 1 + ext) * e2
        ax.plot(*zip(p0, p1), color=cols["A"], lw=3, zorder=1)
        ax.text(*(p0 - 0.35 * e2), f"$x_{i}$", color=cols["A"], ha="center", va="center", fontsize=12)
    for j in range(n):
        p0, p1 = j * e2 - ext * e1, j * e2 + (n - 1 + ext) * e1
        ax.plot(*zip(p0, p1), color=cols["B"], lw=3, zorder=2)
        ax.text(*(p0 - 0.35 * e1), f"$z_{j}$", color=cols["B"], ha="center", va="center", fontsize=12)
    d = e2 - e1                           # C wires run along 120 deg
    ks = np.arange(2 * n - 1) + offset
    for idx, k in enumerate(ks):
        lo = max(0.0, k - (n - 1)) - ext * 0.6
        hi = min(k, n - 1.0) + ext * 0.6
        p0, p1 = (k - lo) * e1 + lo * e2, (k - hi) * e1 + hi * e2
        ax.plot(*zip(p0, p1), color=cols["C"], lw=3, zorder=3)
        ax.text(*(p1 + 0.3 * d), f"$y_{idx}$", color="#b07d12", ha="center", va="center", fontsize=12)
    for i in range(n):
        for j in range(n):
            ax.plot(*(i * e1 + j * e2), "o", ms=9, color="k" if offset == 0 else "#555",
                    mfc="k" if offset == 0 else "white", zorder=5)
    if offset:
        for k in ks:                      # extra pairwise crossings with C wires
            for i in range(n):            # C x A  (m = i, n = k - i)
                t = k - i
                if -0.01 <= t <= n - 1 + 0.01:
                    ax.plot(*(i * e1 + t * e2), "s", ms=7, color="#555", mfc="white", zorder=5)
            for j in range(n):            # C x B
                t = k - j
                if -0.01 <= t <= n - 1 + 0.01:
                    ax.plot(*(t * e1 + j * e2), "^", ms=7, color="#555", mfc="white", zorder=5)
    ax.set_title(title, fontsize=12.5)
    ax.set_aspect("equal"); ax.axis("off")

draw(axes[0], 0.0,
     "Aligned: all three wires meet at each node\n"
     "three-terminal device per node, node (i, j) lies on C-wire k = i + j")
draw(axes[1], 0.5,
     "Offset (kagome): only pairwise crossings\n"
     "two-terminal memristors: ○ A–B   □ A–C   △ B–C")
fig.suptitle("Two flavours of tri-grid crossbar", fontsize=15, y=0.99)
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid_geometries.png", dpi=150)
print("saved trigrid_geometries.png")
