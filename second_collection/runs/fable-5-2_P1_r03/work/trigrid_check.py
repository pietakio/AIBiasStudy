"""Numerical checks for the tri-grid (three wire families) memristor idea.

1. Tripartite resistor network: nodal analysis vs closed-form formulas.
2. Triple-point geometry with a multiplying 3-terminal device: convolution.
3. Geometry figure: triangular (triple-point) vs kagome (pairwise) layouts.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)

# ---------------------------------------------------------------- 1. network
N = 5
X = rng.uniform(0.1, 1.0, (N, N))  # A_i - B_j conductances
Y = rng.uniform(0.1, 1.0, (N, N))  # B_j - C_k
Z = rng.uniform(0.1, 1.0, (N, N))  # C_k - A_i  (stored as Z[k, i])

# Full weighted Laplacian on nodes ordered (A, B, C)
Adj = np.block([
    [np.zeros((N, N)), X, Z.T],
    [X.T, np.zeros((N, N)), Y],
    [Z, Y.T, np.zeros((N, N))],
])
L = np.diag(Adj.sum(1)) - Adj
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)


def solve(fixed, v_fixed):
    """Clamp nodes in `fixed` to v_fixed, float the rest; return all voltages
    and the current each node draws from its external source."""
    n = L.shape[0]
    free = np.setdiff1d(np.arange(n), fixed)
    v = np.zeros(n)
    v[fixed] = v_fixed
    if free.size:
        v[free] = np.linalg.solve(L[np.ix_(free, free)],
                                  -L[np.ix_(free, fixed)] @ v_fixed)
    return v, L @ v  # current injected by sources (0 at floating nodes)


x = rng.uniform(-1, 1, N)
idx = np.arange(3 * N)

# (a) all clamped: A = +x, C = -x, B at virtual ground -> signed weights
v, I = solve(idx, np.concatenate([x, np.zeros(N), -x]))
pred = -(X.T - Y) @ x
print("(a) differential read, max err:", np.abs(I[B] - pred).max())

# (b) B floating: A = x, C at virtual ground, sense C
fixed = np.concatenate([idx[A], idx[C]])
v, I = solve(fixed, np.concatenate([x, np.zeros(N)]))
dB = X.sum(0) + Y.sum(1)                       # total conductance on each B wire
W_eff = Z + Y.T @ np.diag(1 / dB) @ X.T        # direct + mediated path
print("(b) floating-B Schur formula, max err:", np.abs(-I[C] - W_eff @ x).max())
print("    floating B voltages are weighted averages:",
      np.allclose(v[B], (X.T @ x) / dB))
print("    max |I| at floating nodes:", np.abs(I[B]).max())

# (c) is the mediated path "just a matrix product"?  Only up to the
#     normalisation 1/dB, which couples X and Y.
print("(c) rel. deviation of mediated term from plain Y^T X^T (rescaled):",
      np.linalg.norm(Y.T @ np.diag(1 / dB) @ X.T - Y.T @ X.T / dB.mean())
      / np.linalg.norm(Y.T @ X.T / dB.mean()))

# (d) linearity: whatever the topology, outputs are linear in applied voltages
x2 = rng.uniform(-1, 1, N)
_, I1 = solve(fixed, np.concatenate([x, np.zeros(N)]))
_, I2 = solve(fixed, np.concatenate([x2, np.zeros(N)]))
_, I12 = solve(fixed, np.concatenate([x + x2, np.zeros(N)]))
print("(d) superposition holds:", np.allclose(I12, I1 + I2))

# ------------------------------------------------- 2. triple-point convolution
# Triangular layout: A wire i (x = i), B wire j (y = j), C wire k (x + y = k).
# Point (i, j) sits on C wire k = i + j.  A device there that passes a current
# w_ij * x_i * y_j into C_k (e.g. FET in triode: drain = A, gate = B, source = C)
# gives I_k = sum_{i+j=k} w_ij x_i y_j.
n = 8
xa, yb = rng.uniform(-1, 1, n), rng.uniform(-1, 1, n)
Ik = np.zeros(2 * n - 1)
for i in range(n):
    for j in range(n):
        Ik[i + j] += xa[i] * yb[j]
print("(e) triple-point currents == np.convolve:", np.allclose(Ik, np.convolve(xa, yb)))
# tie C_k to C_{k+n} at the periphery -> circular convolution
Icirc = Ik[:n].copy()
Icirc[: n - 1] += Ik[n:]
ref = np.real(np.fft.ifft(np.fft.fft(xa) * np.fft.fft(yb)))
print("    with C_k tied to C_{k+n} == circular convolution:", np.allclose(Icirc, ref))

# ---------------------------------------------------------- 3. device counts
print("\nDevices per wire (n wires total, complete r-partite):")
for r in (2, 3, 4, 6):
    print(f"  r={r}: {(1 - 1 / r) / 2:.3f} n^2   (complete graph: 0.500 n^2)")

# ------------------------------------------------------------------ 4. figure
u = [np.array([np.cos(t), np.sin(t)]) for t in np.deg2rad([0, 60, 120])]
nrm = [np.array([-d[1], d[0]]) for d in u]
cols = ["#1f77b4", "#d62728", "#2ca02c"]
names = ["A", "B", "C"]
h = np.sqrt(3) / 2  # line spacing for unit lattice constant


def draw(ax, offsets, title, m=3, R=3.3):
    lines = []
    for f in range(3):
        for s in range(-m, m + 1):
            p0 = (s + offsets[f]) * h * nrm[f]
            half = np.sqrt(max(R**2 - np.dot(p0, p0), 0))
            if half == 0:
                continue
            a, b = p0 - half * u[f], p0 + half * u[f]
            ax.plot([a[0], b[0]], [a[1], b[1]], color=cols[f], lw=1.6,
                    label=names[f] if s == -m else None, zorder=1)
            lines.append((f, p0))
    # pairwise crossings
    pts = {}
    for a_ in range(len(lines)):
        for b_ in range(a_ + 1, len(lines)):
            fa, pa = lines[a_]
            fb, pb = lines[b_]
            if fa == fb:
                continue
            M = np.array([u[fa], -u[fb]]).T
            t = np.linalg.solve(M, pb - pa)
            p = pa + t[0] * u[fa]
            if np.dot(p, p) < (R - 0.15) ** 2:
                key = (round(p[0], 3), round(p[1], 3))
                pts.setdefault(key, set()).update({fa, fb})
    for (px, py), fams in pts.items():
        if len(fams) == 3:
            ax.plot(px, py, "o", ms=9, mfc="gold", mec="k", zorder=3)
        else:
            f1, f2 = sorted(fams)
            ax.plot(px, py, "o", ms=6, mfc="white", mec="k", zorder=3)
    n3 = sum(len(f) == 3 for f in pts.values())
    n2 = sum(len(f) == 2 for f in pts.values())
    ax.set_title(f"{title}\n{n3} triple points, {n2} pairwise crossings", fontsize=10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.legend(loc="upper right", fontsize=8, frameon=False)


fig, axs = plt.subplots(1, 2, figsize=(11, 5.6))
draw(axs[0], [0, 0, 0],
     "Triangular layout: all three wires meet (gold)\nindex rule  k = i + j")
draw(axs[1], [0, 0, 0.5],
     "Kagome layout: C shifted half a pitch, pairwise only\none device per A-B, B-C, C-A pair")
fig.suptitle("Two different 'tri-grids' from three wire families at 0 / 60 / 120 degrees")
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid_layouts.png", dpi=150)
print("\nsaved trigrid_layouts.png")
