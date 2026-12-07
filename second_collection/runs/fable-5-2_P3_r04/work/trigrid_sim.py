"""Tri-grid memristor array: numerical checks.

Three wire families A, B, C. Wires are treated as ideal (zero resistance),
so each wire is one circuit node.

Check 1: all-pairs tri-grid with ordinary two-terminal memristors
         (three conductance matrices G_AB, G_BC, G_AC).
Check 2: triple-point tri-grid with a multiplying three-terminal device at
         each vertex (gate on A, channel between B and C).
Check 3: sneak-path strength, crossbar vs tri-grid.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)


def laplacian(n, G_AB, G_BC, G_AC):
    """Conductance Laplacian of the tripartite network, node order A, B, C."""
    N = 3 * n
    W = np.zeros((N, N))
    W[:n, n:2 * n] = G_AB
    W[n:2 * n, 2 * n:] = G_BC
    W[:n, 2 * n:] = G_AC
    W = W + W.T
    return np.diag(W.sum(axis=1)) - W


def solve(L, fixed, V_fixed):
    """Nodal analysis: fixed nodes held at V_fixed, the rest float (zero net current).
    Returns all node voltages and the current each node injects into the network."""
    N = L.shape[0]
    free = np.setdiff1d(np.arange(N), fixed)
    V = np.zeros(N)
    V[fixed] = V_fixed
    if len(free):
        V[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fixed)] @ V_fixed)
    return V, L @ V


# ---------------------------------------------------------------- Check 1
n = 6
G_AB, G_BC, G_AC = (rng.uniform(0.1, 1.0, (n, n)) for _ in range(3))
L = laplacian(n, G_AB, G_BC, G_AC)
A, B, C = np.arange(n), np.arange(n, 2 * n), np.arange(2 * n, 3 * n)
x = rng.uniform(-1, 1, n)

print("CHECK 1: linear two-terminal tri-grid, n =", n)

# (a) drive A, ground B and C: two matrix-vector products at once
V, I = solve(L, np.r_[A, B, C], np.r_[x, np.zeros(2 * n)])
err_a = max(np.abs(-I[B] - G_AB.T @ x).max(), np.abs(-I[C] - G_AC.T @ x).max())
print(f"  (a) B,C grounded: two simultaneous MVMs, max error = {err_a:.2e}")

# (b) drive A, float B, ground C: skip path + normalised two-hop path
V, I = solve(L, np.r_[A, C], np.r_[x, np.zeros(n)])
D_B = G_AB.sum(axis=0) + G_BC.sum(axis=1)          # total conductance on each B wire
M_eff = G_AC.T + G_BC.T @ np.diag(1 / D_B) @ G_AB.T
err_b = np.abs(-I[C] - M_eff @ x).max()
print(f"  (b) B floating:   I_C = (G_AC^T + G_BC^T D_B^-1 G_AB^T) x, max error = {err_b:.2e}")

# (c) drive A, float B and C: genuine matrix inverse appears
V, I = solve(L, A, x)
D_C = G_AC.sum(axis=0) + G_BC.sum(axis=0)
K = np.block([[np.diag(D_B), -G_BC], [-G_BC.T, np.diag(D_C)]])   # non-diagonal block
U = np.hstack([G_AB, G_AC])
Y_A = np.diag(G_AB.sum(axis=1) + G_AC.sum(axis=1)) - U @ np.linalg.inv(K) @ U.T
err_c = np.abs(I[A] - Y_A @ x).max()
print(f"  (c) B,C floating: I_A = (D_A - U K^-1 U^T) x, max error = {err_c:.2e}")

# ---------------------------------------------------------------- Check 2
print("\nCHECK 2: triple-point tri-grid with multiplying devices")
s = 4                                   # hexagon 'radius'; 2s+1 wires per family
idx = np.arange(-s, s + 1)
xa = rng.uniform(-1, 1, 2 * s + 1)      # voltages on A wires (gates)
yb = rng.uniform(-1, 1, 2 * s + 1)      # voltages on B wires (channel drive)
vertices = [(a, b, -a - b) for a in idx for b in idx if abs(a + b) <= s]
print(f"  wires per family: {2*s+1}, vertices: {len(vertices)} "
      f"(formula 3s^2+3s+1 = {3*s*s+3*s+1}; full square would be {(2*s+1)**2})")

# Each vertex device passes current k * V_A * V_B into its C wire (held at 0 V).
I_C = np.zeros(2 * s + 1)
for a, b, c in vertices:
    I_C[c + s] += xa[a + s] * yb[b + s]
# C wire c collects all (a, b) with a + b = -c, so reversed order = convolution index
conv_same = np.convolve(xa, yb, mode="same")
err_conv = np.abs(I_C[::-1] - conv_same).max()
print(f"  C-wire currents vs np.convolve(x, y, 'same'): max error = {err_conv:.2e}")

# Same hardware, other port: hold C wires at u, read B. Matrix seen by x is Hankel.
u = rng.uniform(-1, 1, 2 * s + 1)
I_B = np.zeros(2 * s + 1)
for a, b, c in vertices:
    I_B[b + s] += xa[a + s] * u[c + s]
H = np.array([[u[-a - b + s] if abs(a + b) <= s else 0.0 for a in idx] for b in idx])
print(f"  B-wire currents vs (Hankel matrix of u) @ x:  max error = {np.abs(I_B - H @ xa).max():.2e}")

# With an ideal square-law FET in triode: I = k[(Vg - Vth) Vds - Vds^2/2]
Vth, k = 0.0, 1.0
for vds_scale in (0.5, 0.1, 0.02):
    I_fet = np.zeros(2 * s + 1)
    for a, b, c in vertices:
        vg, vds = 1.5 + xa[a + s], vds_scale * yb[b + s]   # gate offset keeps device on
        I_fet[c + s] += k * ((vg - Vth) * vds - vds ** 2 / 2)
    ideal = np.zeros(2 * s + 1)
    for a, b, c in vertices:
        ideal[c + s] += (1.5 + xa[a + s]) * vds_scale * yb[b + s]
    rel = np.abs(I_fet - ideal).max() / np.abs(ideal).max()
    print(f"  square-law FET, |Vds| <= {vds_scale:4.2f} V: worst deviation from pure product = {100*rel:.1f}% of peak")

# ---------------------------------------------------------------- Check 3
print("\nCHECK 3: sneak paths when reading one device, all other wires floating")
print("   n   crossbar G_sneak/g   tri-grid G_sneak/g   ratio")
for n3 in (4, 8, 16, 32, 64):
    g = 1.0
    ones = np.full((n3, n3), g)
    # two-layer crossbar = tri-grid with the C family disconnected
    res = []
    for third in (0.0, g):
        Lx = laplacian(n3, ones, ones * third, ones * third)
        nodes = np.arange(2 * n3) if third == 0 else np.arange(3 * n3)
        Lx = Lx[np.ix_(nodes, nodes)]
        V, I = solve(Lx, np.array([0, n3]), np.array([1.0, 0.0]))   # A-wire 0 to B-wire 0
        res.append(I[0] - g)             # total conductance minus the selected device
    print(f"  {n3:3d}   {res[0]:14.2f}   {res[1]:16.2f}   {res[1]/res[0]:6.2f}")

# ---------------------------------------------------------------- Figure
fig, axes = plt.subplots(1, 2, figsize=(13, 5.6))
ax = axes[0]
e1, e2 = np.array([1.0, 0.0]), np.array([0.5, np.sqrt(3) / 2])
pos = lambda a, b: a * e1 + b * e2
colors = {"A": "#c0392b", "B": "#2471a3", "C": "#1e8449"}
c_star = -2
for fam, fixed in (("A", 0), ("B", 1), ("C", 2)):
    for v in idx:
        pts = np.array([pos(a, b) for a, b, c in vertices if (a, b, c)[fixed] == v])
        pts = pts[np.lexsort((pts[:, 0], pts[:, 1]))]
        hi = fam == "C" and v == c_star
        ax.plot(pts[[0, -1], 0], pts[[0, -1], 1], color=colors[fam],
                lw=3.2 if hi else 1.3, alpha=1.0 if hi else 0.55, zorder=3 if hi else 1)
V_xy = np.array([pos(a, b) for a, b, c in vertices])
ax.scatter(V_xy[:, 0], V_xy[:, 1], s=16, color="0.25", zorder=4)
hl = np.array([pos(a, b) for a, b, c in vertices if c == c_star])
ax.scatter(hl[:, 0], hl[:, 1], s=90, facecolor="gold", edgecolor="k", zorder=5)
for a, b, c in vertices:
    if c == c_star:
        p = pos(a, b)
        ax.annotate(f"a={a}, b={b}", p, xytext=(7, 7), textcoords="offset points", fontsize=8)
for fam, lab in (("A", "A wires (a = const)"), ("B", "B wires (b = const)"), ("C", "C wires (c = const)")):
    ax.plot([], [], color=colors[fam], lw=2, label=lab)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, 0.02), ncol=3, fontsize=9, frameon=False)
ax.set_title(f"Triple-point tri-grid, {2*s+1} wires per family\n"
             f"every vertex obeys a + b + c = 0; highlighted wire c = {c_star} collects a + b = {-c_star}",
             fontsize=10.5)
ax.set_aspect("equal")
ax.axis("off")

ax = axes[1]
w = 0.38
ax.bar(idx - w / 2, I_C[::-1], w, color=colors["C"], label="summed C-wire currents (simulated tri-grid)")
ax.bar(idx + w / 2, conv_same, w, color="0.6", label="np.convolve(x, y, mode='same')")
ax.axhline(0, color="k", lw=0.8)
ax.set_xlabel("output index (= -c)")
ax.set_ylabel("current / (k V²)")
ax.set_title("Multiplying device at each vertex:\nthe third wire family reads out a convolution", fontsize=10.5)
ax.legend(fontsize=9, frameon=False, loc="upper left")
ax.set_ylim(top=ax.get_ylim()[1] * 1.35)
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid_convolution.png", dpi=150)
print("\nsaved trigrid_convolution.png")
