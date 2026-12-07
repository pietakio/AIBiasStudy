"""Numerical checks and layout figure for the tri-grid (three wire family) memristor array.

Families A, B, C; ideal wires; linear two-terminal conductances unless stated.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 6
G_AB, G_BC, G_AC = (rng.uniform(1e-6, 1e-4, (N, N)) for _ in range(3))  # siemens


def laplacian():
    """Full 3N x 3N nodal conductance matrix of the tripartite network, node order A, B, C."""
    Z = np.zeros((N, N))
    W = np.block([[Z, G_AB, G_AC], [G_AB.T, Z, G_BC], [G_AC.T, G_BC.T, Z]])
    return np.diag(W.sum(1)) - W


# --- Check 1: B floating, A driven, C at virtual ground -> Kron reduction -----------------
L = laplacian()
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
V_A = rng.uniform(-0.2, 0.2, N)
V_B = np.linalg.solve(L[b, b], -L[b, a] @ V_A)          # KCL on floating B wires, V_C = 0
I_C = -(L[c, a] @ V_A + L[c, b] @ V_B)                  # current delivered into C wires
D_B = np.diag(G_AB.sum(0) + G_BC.sum(1))
Y_eff = G_AC.T + G_BC.T @ np.linalg.inv(D_B) @ G_AB.T   # direct path + normalised two-hop path
print("1. floating-B Kron reduction, max rel. error:",
      np.max(np.abs(I_C - Y_eff @ V_A)) / np.max(np.abs(I_C)))

# --- Check 2: all families clamped -> two superposed MVMs on the shared C wires ------------
V_Bd = rng.uniform(-0.2, 0.2, N)
V = np.concatenate([V_A, V_Bd, np.zeros(N)])
I_C2 = -(L @ V)[c]
print("2. clamped superposition, max rel. error:",
      np.max(np.abs(I_C2 - (G_AC.T @ V_A + G_BC.T @ V_Bd))) / np.max(np.abs(I_C2)))

# --- Check 3: closed loop, op-amps hold C at 0 V and drive B -> stored-matrix 'division' ---
# KCL on C: G_AC^T V_A + G_BC^T V_B = 0  =>  V_B = -(G_BC^T)^-1 G_AC^T V_A
V_Bfb = -np.linalg.solve(G_BC.T, G_AC.T @ V_A)
V = np.concatenate([V_A, V_Bfb, np.zeros(N)])
print("3. closed loop, residual current on C wires (A):", np.max(np.abs((L @ V)[c])),
      "| cond(G_BC) =", round(np.linalg.cond(G_BC), 1))

# --- Check 4: aligned triangular lattice, multiplicative three-terminal cell ---------------
# Cell at lattice point (i, j) joins A_i, B_j and C_{i+j}; I = g_ij * a_i * b_j into C_{i+j}.
x, y = rng.normal(size=N), rng.normal(size=N)
g = np.ones((N, N))
out = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        out[i + j] += g[i, j] * x[i] * y[j]
print("4. anti-diagonal summation vs np.convolve, max abs. error:",
      np.max(np.abs(out - np.convolve(x, y))))

# --- Count of triple points for a hexagonal patch with n lines per family ------------------
for m in (1, 2, 5, 10):
    n = 2 * m + 1
    cnt = sum(1 for i in range(-m, m + 1) for j in range(-m, m + 1) if abs(i + j) <= m)
    print(f"   hexagonal patch, n={n:2d} lines/family: {cnt} triple points "
          f"(3n^2/4 = {0.75 * n * n:.1f}; pairwise crossings in offset layout = {3 * cnt})")

# --- Figure: the two distinct three-direction layouts --------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(11, 5.4))
cols = {"A": "tab:blue", "B": "tab:red", "C": "tab:green"}
angles = {"A": 0.0, "B": np.pi / 3, "C": 2 * np.pi / 3}
p, R = 1.0, 3.3


def draw(ax, offset_c, title):
    lines = {}
    for fam, th in angles.items():
        d = np.array([np.cos(th), np.sin(th)])       # direction
        nrm = np.array([-np.sin(th), np.cos(th)])    # normal
        lines[fam] = []
        for k in range(-3, 4):
            s = k * p + (offset_c if fam == "C" else 0.0)
            p0 = s * nrm
            ax.plot(*np.array([p0 - 6 * d, p0 + 6 * d]).T, color=cols[fam], lw=1.6,
                    label=fam if k == -3 else None)
            lines[fam].append((p0, d))
    for f1, f2, mk in (("A", "B", "o"), ("B", "C", "s"), ("A", "C", "^")):
        pts = []
        for p1, d1 in lines[f1]:
            for p2, d2 in lines[f2]:
                t = np.linalg.solve(np.array([d1, -d2]).T, p2 - p1)
                pts.append(p1 + t[0] * d1)
        pts = np.array(pts)
        ax.plot(pts[:, 0], pts[:, 1], mk, color="k", ms=5, mfc="w", ls="none",
                label=f"{f1}-{f2} crossing" if offset_c else None)
    ax.set_xlim(-R, R); ax.set_ylim(-R, R); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(title, fontsize=10)


draw(axes[0], 0.0, "(a) Aligned: triple points (triangular lattice)\n"
                   "A$_i$, B$_j$, C$_k$ meet only if k = i + j")
draw(axes[1], 0.5 * p, "(b) Offset: pairwise crossings only (kagome lattice)\n"
                       "three full matrices G$_{AB}$, G$_{BC}$, G$_{AC}$")
axes[1].legend(loc="lower right", fontsize=7, framealpha=0.95)
fig.tight_layout()
fig.savefig("trigrid_layouts.png", dpi=160)
print("figure written: trigrid_layouts.png")
