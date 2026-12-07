"""Numerical checks for the tri-grid (three wire families at 0/60/120 deg) analysis."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)

# ---------------------------------------------------------------- geometry
# Family f has unit normal n_f; wire m of family f is the line n_f . r = m + off_f
ang = np.deg2rad([90, 210, 330])
normals = np.stack([np.cos(ang), np.sin(ang)], axis=1)
print("sum of normals:", np.round(normals.sum(axis=0), 12))


def cross(f, m, g, n, off):
    """Intersection of wire m of family f with wire n of family g."""
    M = np.stack([normals[f], normals[g]])
    return np.linalg.solve(M, [m + off[f], n + off[g]])


def census(N, off):
    idx = np.arange(N) - N // 2  # integer indices
    triple, pair_only = 0, 0
    sums = set()
    for i in idx:
        for j in idx:
            r = cross(0, i, 1, j, off)
            k = normals[2] @ r - off[2]  # C-index passing through this point
            on_C = abs(k - round(k)) < 1e-9 and idx[0] - 1e-9 <= k <= idx[-1] + 1e-9
            if on_C:
                triple += 1
                sums.add(round(i + j + k, 9))
            else:
                pair_only += 1
    return triple, pair_only, sums


for N in (8, 16, 32, 64):
    t, p, s = census(N, off=[0, 0, 0])
    print(f"N={N:3d} coincident registration: A-B crossings={N*N}, of which triple points={t} "
          f"({t/N**2:.3f} N^2), i+j+k values at triple points={s}")
t, p, s = census(16, off=[0, 0, 0.5])
print(f"N= 16 offset (kagome) registration: triple points={t}, pairwise-only A-B crossings={p}")

# areal density, wire pitch p = 1
cell = 2 / np.sqrt(3)  # primitive cell area of the triangular Bravais lattice with line pitch 1
print(f"primitive cell area = {cell:.4f} p^2 ; kagome: 3 two-terminal sites/cell -> "
      f"{3/cell:.3f} sites per p^2 (two-deck orthogonal stack: 2.000) ; "
      f"coincident: 1 triple point/cell -> {1/cell:.3f} per p^2")

# ---------------------------------------------------------------- Kron reduction
N = 6
GAB, GBC, GCA = (rng.uniform(1e-6, 1e-4, (N, N)) for _ in range(3))  # G_XY[x, y]
VA = rng.uniform(-0.2, 0.2, N)

# full nodal analysis: A driven, C at virtual ground, B floating
DB = GAB.sum(axis=0) + GBC.sum(axis=1)          # total conductance hanging on each B wire
VB = (GAB.T @ VA) / DB                          # KCL on floating B wires (V_C = 0)
IC_full = GCA @ VA + GBC.T @ VB                 # current into each C wire
Geff = GCA + GBC.T @ np.diag(1 / DB) @ GAB.T
print("Kron-reduction formula matches nodal solve:", np.allclose(IC_full, Geff @ VA))

# independent check through the full Laplacian
n = 3 * N
W = np.zeros((n, n))
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
W[A, B] = GAB; W[B, A] = GAB.T
W[B, C] = GBC; W[C, B] = GBC.T
W[C, A] = GCA; W[A, C] = GCA.T
L = np.diag(W.sum(axis=1)) - W
VBL = np.linalg.solve(L[B, B], -L[B, A] @ VA)
IC_L = -(L[C, A] @ VA + L[C, B] @ VBL)
print("Laplacian Schur complement agrees:       ", np.allclose(IC_L, IC_full))

# rank of the two-hop correction when only r of the B wires float (rest grounded)
for r in (1, 2, 3):
    fl = np.arange(r)
    D = GAB[:, fl].sum(axis=0) + GBC[fl, :].sum(axis=1)
    corr = GBC[fl, :].T @ np.diag(1 / D) @ GAB[:, fl].T
    print(f"  {r} floating B wire(s): rank of correction to G_CA = {np.linalg.matrix_rank(corr)}")

# all-clamped operation: drive A and B, sense C  ==  N x 2N crossbar, G_AB only burns power
VBd = rng.uniform(-0.2, 0.2, N)
IC = GCA @ VA + GBC.T @ VBd
P_wasted = np.sum(GAB * (VA[:, None] - VBd[None, :]) ** 2)
P_useful = np.sum(GCA * VA[None, :] ** 2) + np.sum(GBC * VBd[:, None] ** 2)
print(f"all-clamped: I_C = [G_CA  G_CB][V_A;V_B]; power in idle A-B devices / power in used devices = "
      f"{P_wasted/P_useful:.2f}")

# ---------------------------------------------------------------- gated triple-point devices
# device at triple point (i, j, k=s-i-j): I = w_ij * V_C[k] * V_A[i]  (conductance linear in gate voltage)
N = 8
x = rng.normal(size=N)            # on A wires
c = rng.normal(size=2 * N - 1)    # on C wires (2N-1 needed to cover the full N x N rhombus)
s = 2 * N - 2
y = np.array([sum(c[s - i - j] * x[i] for i in range(N)) for j in range(N)])
ref = np.convolve(c, x, mode="valid")[::-1]
print("uniform-weight gated tri-grid output equals the valid-mode convolution of c with x:",
      np.allclose(y, ref))
H = np.array([[c[s - i - j] for i in range(N)] for j in range(N)])
print("effective matrix is Hankel (constant on anti-diagonals):",
      all(np.allclose(np.diag(H[:, ::-1], d), np.diag(H[:, ::-1], d)[0]) for d in range(-N + 1, N)))

# ---------------------------------------------------------------- figure
fig, axes = plt.subplots(1, 2, figsize=(11.5, 6.4))
cols = ["#1f77b4", "#d62728", "#2ca02c"]
names = ["A (bottom)", "B (middle)", "C (top)"]
Nf = 5
idx = np.arange(Nf) - Nf // 2
for ax, off, title in zip(
        axes, ([0, 0, 0], [0, 0, 0.5]),
        ("(a) Coincident registration\nN$^2$-scale triple points, constraint i + j + k = const",
         "(b) Offset (kagome) registration\nthree separate pairwise matrices: A-B, B-C, C-A")):
    for f in range(3):
        t = np.array([-normals[f][1], normals[f][0]])
        for m in idx:
            p0 = normals[f] * (m + off[f])
            ax.plot(*np.stack([p0 - 4.2 * t, p0 + 4.2 * t]).T, color=cols[f], lw=2.2,
                    label=names[f] if m == idx[0] else None, zorder=1 + f)
    pair_cols = {(0, 1): "k", (1, 2): "#ff7f0e", (0, 2): "#9467bd"}
    for (f, g), pc in pair_cols.items():
        pts = np.array([cross(f, m, g, n2, off) for m in idx for n2 in idx])
        if off[2] == 0:
            h = 3 - f - g
            k = pts @ normals[h]
            ok = (np.abs(k - np.round(k)) < 1e-9) & (np.abs(k) <= idx[-1] + 1e-9)
            ax.scatter(*pts[ok].T, s=70, color="k", zorder=10)
            ax.scatter(*pts[~ok].T, s=40, facecolor="white", edgecolor="k", zorder=9)
        else:
            ax.scatter(*pts.T, s=40, color=pc, zorder=10, edgecolor="k", linewidth=0.4)
    ax.set_aspect("equal"); ax.set_xlim(-4.6, 4.6); ax.set_ylim(-4.6, 4.6)
    ax.set_xticks([]); ax.set_yticks([]); ax.set_title(title, fontsize=10.5)
axes[0].legend(loc="upper left", fontsize=8, framealpha=0.95)
axes[0].set_xlabel("filled: triple point (3-terminal site)     open: only two wires cross", fontsize=9)
axes[1].set_xlabel("black: A-B     orange: B-C     purple: A-C (needs a via through the B layer)", fontsize=9)
fig.tight_layout(rect=(0, 0, 1, 0.97))
fig.savefig("trigrid_registrations.png", dpi=150)
print("saved trigrid_registrations.png")
