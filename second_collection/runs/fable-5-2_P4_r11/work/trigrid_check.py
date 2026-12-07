"""Two checks on the tri-grid idea, plus a figure of the two geometries.

Check 1 (pairwise crossings, two-terminal linear devices):
    drive family A, hold family C at virtual ground, let family B float.
    Claim: I_C = (G_CA + G_CB D_B^-1 G_BA) V_A, with D_B = total conductance on each B wire.
    Compared against a generic nodal solve of the whole network.

Check 2 (triple-point crossings, one multiplying device per point):
    lines a, b, c of the three families are concurrent iff a + b + c = 0.
    Relabel c -> -c and wire c collects sum_{a+b=c} w_ab x_a y_b: a weighted convolution.
"""
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)

# ---------- Check 1: tripartite resistor network ----------
nA, nB, nC = 5, 4, 6
G_AB = rng.uniform(0.1, 1.0, (nA, nB))
G_BC = rng.uniform(0.1, 1.0, (nB, nC))
G_AC = rng.uniform(0.1, 1.0, (nA, nC))

# Generic nodal analysis: build the weighted graph Laplacian edge by edge.
n = nA + nB + nC
A_idx = np.arange(nA)
B_idx = nA + np.arange(nB)
C_idx = nA + nB + np.arange(nC)
L = np.zeros((n, n))


def add_edges(rows, cols, G):
    for i, r in enumerate(rows):
        for j, c in enumerate(cols):
            g = G[i, j]
            L[r, r] += g
            L[c, c] += g
            L[r, c] -= g
            L[c, r] -= g


add_edges(A_idx, B_idx, G_AB)
add_edges(B_idx, C_idx, G_BC)
add_edges(A_idx, C_idx, G_AC)

V_A = rng.uniform(-1, 1, nA)
V = np.zeros(n)
V[A_idx] = V_A  # C stays at 0 (virtual ground)
fixed = np.concatenate([A_idx, C_idx])
# Floating B wires: net current zero.
V[B_idx] = np.linalg.solve(L[np.ix_(B_idx, B_idx)], -L[np.ix_(B_idx, fixed)] @ V[fixed])
I_C_nodal = -(L @ V)[C_idx]  # current flowing INTO the grounded C wires

D_B = np.diag(G_AB.sum(axis=0) + G_BC.sum(axis=1))
G_eff = G_AC.T + G_BC.T @ np.linalg.inv(D_B) @ G_AB.T
I_C_formula = G_eff @ V_A

print("Check 1: floating middle family")
print("  max |nodal - closed form| =", np.abs(I_C_nodal - I_C_formula).max())
print("  share of output current carried by the two-hop path A->B->C:",
      round(float(np.abs(G_BC.T @ np.linalg.inv(D_B) @ G_AB.T @ V_A).sum()
                  / (np.abs(G_AC.T @ V_A).sum()
                     + np.abs(G_BC.T @ np.linalg.inv(D_B) @ G_AB.T @ V_A).sum())), 3))

# ---------- Check 2: triangular incidence = convolution ----------
# Three families of lines n_k . r = m (m integer), normals 120 degrees apart.
ang = np.deg2rad([90, 210, 330])
N = np.stack([np.cos(ang), np.sin(ang)], axis=1)
print("\nCheck 2: triple points")
print("  n1 + n2 + n3 =", np.round(N.sum(axis=0), 12))

m = 4
bad = 0
for a in range(m):
    for b in range(m):
        r = np.linalg.solve(N[:2], np.array([a, b], float))  # crossing of A-line a, B-line b
        c = N[2] @ r
        if abs(c + a + b) > 1e-9:
            bad += 1
print(f"  {m*m} A-B crossings checked, {bad} fail a + b + c = 0")

x = rng.integers(-3, 4, m).astype(float)
y = rng.integers(-3, 4, m).astype(float)
I = np.zeros(2 * m - 1)
for a in range(m):
    for b in range(m):
        I[a + b] += x[a] * y[b]  # unit-weight multiplying device at triple point (a, b)
print("  x =", x, " y =", y)
print("  currents on the", 2 * m - 1, "C wires:", I)
print("  np.convolve(x, y):            ", np.convolve(x, y))
print("  equal:", np.allclose(I, np.convolve(x, y)))

# ---------- Figure ----------
fig, axes = plt.subplots(1, 2, figsize=(12, 6))
cols = ["#1f77b4", "#d62728", "#2ca02c"]
names = ["A", "B", "C"]
R = 3.2


def draw(ax, offsets, title, mark_triples):
    for k in range(3):
        d = np.array([-N[k, 1], N[k, 0]])
        for mm in range(-3, 4):
            p0 = N[k] * (mm + offsets[k])
            ax.plot(*np.stack([p0 - 6 * d, p0 + 6 * d]).T, color=cols[k], lw=1.6,
                    label=f"family {names[k]}" if mm == -3 else None)
    if mark_triples:
        for a in range(-3, 4):
            for b in range(-3, 4):
                r = np.linalg.solve(N[:2], np.array([a, b], float))
                if np.abs(r).max() < R and abs(a + b) <= 3:
                    ax.plot(*r, "o", color="k", ms=5)
                    ax.annotate(f"{a},{b},{-a-b}", r, textcoords="offset points",
                                xytext=(5, 5), fontsize=6.5)
    ax.set_xlim(-R, R)
    ax.set_ylim(-R, R)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(title, fontsize=11)
    ax.legend(loc="lower right", fontsize=8, framealpha=0.95)


draw(axes[0], [0, 0, 0],
     "Reading 1: all three families meet at common points\n"
     "labels are wire indices (a, b, c); always a + b + c = 0", True)
draw(axes[1], [0, 0, 0.5],
     "Reading 2: family C shifted by half a pitch (kagome)\n"
     "only pairwise crossings: A-B, B-C, A-C", False)
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid_geometries.png", dpi=140, bbox_inches="tight", pad_inches=0.25)
print("\nsaved trigrid_geometries.png")
