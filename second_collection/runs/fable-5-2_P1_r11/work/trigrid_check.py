"""Numerical checks for the tri-grid memristor idea.

1. Geometry: which wires cross, in the triple-point and the kagome layout.
2. Passive two-terminal tri-grid: nodal solve vs. closed-form transfer matrix.
3. Gated (three-terminal) junctions on the triple-point layout: convolution.
Also draws both layouts to trigrid_layouts.png.
"""
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
E1 = np.array([1.0, 0.0])
E2 = np.array([0.5, np.sqrt(3) / 2])


def xy(u, v):
    return u * E1 + v * E2


# ---------------------------------------------------------------- 1. geometry
# Lattice coordinates (u, v): point = u*E1 + v*E2.
#   family A: v = j        (0 degrees)
#   family B: u = i        (60 degrees)
#   family C: u + v = k+s  (120 degrees), s = 0 triple points, s = 1/2 kagome
def crossings(n, shift):
    """Crossings inside the hexagon |u|,|v|,|u+v| <= n. Returns dict of lists."""
    idx = range(-n, n + 1)
    inside = lambda u, v: max(abs(u), abs(v), abs(u + v)) <= n + 1e-9
    ab = [(i, j, i, j) for i in idx for j in idx if inside(i, j)]
    kk = [k for k in range(-n - 1, n + 1) if abs(k + shift) <= n]
    ac = [(j, k, k + shift - j, j) for j in idx for k in kk if inside(k + shift - j, j)]
    bc = [(i, k, i, k + shift - i) for i in idx for k in kk if inside(i, k + shift - i)]
    return {"AB": ab, "AC": ac, "BC": bc}, len(kk)


print("== 1. geometry ==")
for n in (5, 20, 80):
    c, nk = crossings(n, 0.0)
    nlines = 2 * n + 1
    triple = sum(1 for (i, j, u, v) in c["AB"] if abs(i + j) <= n)
    print(
        f"n={n:3d}: {nlines} wires/family, A-B crossings inside hexagon = {len(c['AB'])}"
        f" = {len(c['AB']) / nlines**2:.3f} of N^2; all are triple points: {triple == len(c['AB'])}"
    )
c, nk = crossings(20, 0.5)
pts = {name: {(round(u, 6), round(v, 6)) for (_, _, u, v) in lst} for name, lst in c.items()}
print(
    "kagome shift: shared points between crossing types =",
    len(pts["AB"] & pts["AC"]) + len(pts["AB"] & pts["BC"]) + len(pts["AC"] & pts["BC"]),
)
print("crossing density per pitch^2, per wire pair at 60 deg:", np.sin(np.pi / 3), "-> x3 =", 3 * np.sin(np.pi / 3))

# figure
fig, axes = plt.subplots(1, 2, figsize=(11, 5.5))
n = 3
for ax, shift, title in zip(
    axes, (0.0, 0.5), ("Triple-point layout: C wire k passes through (i, j) with i + j = k", "Kagome layout: only pairwise crossings")
):
    c, _ = crossings(n, shift)
    L = n + 0.6
    for t in range(-n, n + 1):
        # clip each line to the hexagon by sampling
        for fam, col in (("A", "tab:blue"), ("B", "tab:red"), ("C", "tab:green")):
            if fam == "A":
                s = np.linspace(-L - n, L + n, 400); u, v = s, np.full_like(s, t)
            elif fam == "B":
                s = np.linspace(-L - n, L + n, 400); u, v = np.full_like(s, t), s
            else:
                tt = t + shift
                if abs(tt) > n:
                    continue
                s = np.linspace(-L - n, L + n, 400); u, v = s, tt - s
            m = np.maximum.reduce([abs(u), abs(v), abs(u + v)]) <= L
            p = np.array([xy(a, b) for a, b in zip(u[m], v[m])])
            ax.plot(p[:, 0], p[:, 1], color=col, lw=1.6, label=fam if t == -n else None)
    for name, mk in (("AB", "o"), ("AC", "s"), ("BC", "^")):
        p = np.array([xy(u, v) for (_, _, u, v) in c[name]])
        ax.plot(p[:, 0], p[:, 1], mk, color="k", ms=5, mfc="w", label=f"{name} junction")
    ax.set_aspect("equal"); ax.axis("off"); ax.set_title(title, fontsize=10)
axes[1].legend(loc="upper right", fontsize=8)
fig.tight_layout()
fig.savefig("trigrid_layouts.png", dpi=150)

# ------------------------------------------- 2. passive two-terminal tri-grid
print("\n== 2. passive network: drive A, float B, ground C ==")
N = 6
Gab, Gbc, Gac = (rng.uniform(1e-6, 1e-4, (N, N)) for _ in range(3))  # siemens
# full nodal (Laplacian) solve, nodes ordered A, B, C
W = np.zeros((3 * N, 3 * N))
W[:N, N : 2 * N] = Gab
W[N : 2 * N, 2 * N :] = Gbc
W[:N, 2 * N :] = Gac
W = W + W.T
Lap = np.diag(W.sum(1)) - W
Va = rng.uniform(-0.2, 0.2, N)
B = slice(N, 2 * N)
Vb = np.linalg.solve(Lap[B, B], -Lap[B, :N] @ Va)  # KCL at floating B, C at 0 V
V = np.concatenate([Va, Vb, np.zeros(N)])
Ic_nodal = -(Lap @ V)[2 * N :]  # current flowing into the grounded C wires
D = Gab.sum(0) + Gbc.sum(1)
M = Gac.T + Gbc.T @ np.diag(1 / D) @ Gab.T
print("max |nodal - closed form| / max|I| :", np.abs(Ic_nodal - M @ Va).max() / np.abs(Ic_nodal).max())
print("direct path share of |I_C| (typical):", np.linalg.norm(Gac.T @ Va) / np.linalg.norm(Ic_nodal))
# reciprocity: drive C, ground A, read A -> transpose
Vc = rng.uniform(-0.2, 0.2, N)
Vb2 = np.linalg.solve(Lap[B, B], -Lap[B, 2 * N :] @ Vc)
Ia = -(Lap @ np.concatenate([np.zeros(N), Vb2, Vc]))[:N]
print("reverse direction gives transpose:", np.allclose(Ia, M.T @ Vc))
# all-driven mode: B and C at virtual ground -> two independent MVMs, G_BC idle
V = np.concatenate([Va, np.zeros(2 * N)])
I = -(Lap @ V)
print("B, C both grounded: I_B = Gab^T Va:", np.allclose(I[N : 2 * N], Gab.T @ Va), "| I_C = Gac^T Va:", np.allclose(I[2 * N :], Gac.T @ Va))

# ------------------------------- 3. gated junctions on the triple-point layout
print("\n== 3. three-terminal junctions: C-wire readout ==")
n = 6
idx = np.arange(0, n)  # use the rhombus 0..n-1 x 0..n-1 so all (i, j) pairs exist
x, y = rng.normal(size=n), rng.normal(size=n)
out = np.zeros(2 * n - 1)
for i in idx:  # B wire i carries x_i
    for j in idx:  # A wire j carries y_j
        u, v = i, j  # the crossing point in lattice coordinates
        k = int(round(u + v))  # which C wire runs through this point (geometry)
        out[k] += x[i] * y[j]  # ideal multiplying junction dumping into C_k
print("C-wire currents == np.convolve(x, y):", np.allclose(out, np.convolve(x, y)))
print("number of C wires needed for an n x n rhombus:", 2 * n - 1, "| junctions:", n * n, "(not n^3)")
