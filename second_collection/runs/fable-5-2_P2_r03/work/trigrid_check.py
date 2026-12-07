"""Numerical checks for the tri-grid (three wire families at 0/60/120 deg) analysis.

1. Passive case: memristors at pairwise crossings -> complete tripartite resistor
   network K_{N,N,N}.  Drive A, hold C at virtual ground, float B.
   Claim: I_C = (G_AC^T + G_BC^T D_B^-1 G_AB^T) V_A,  D_B = diag(row sums seen by B).
2. Geometry: where three wires meet at a point, indices obey i + j + k = const,
   so there are O(N^2) triple points, not N^3.
3. Active case: a multiplying three-terminal element at each triple point gives
   z_k = sum_{i+j=k} T_ij x_i y_j, i.e. a (weighted) discrete convolution.
4. Figure of the two possible layouts (triple-point vs. offset/kagome).
"""
import itertools
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)

# ---------- 1. passive tripartite network, full nodal solve vs closed form ----------
N = 6
G_AB, G_BC, G_AC = (rng.uniform(1e-6, 1e-4, (N, N)) for _ in range(3))  # siemens

n = 3 * N
A, B, C = np.arange(N), np.arange(N, 2 * N), np.arange(2 * N, 3 * N)
W = np.zeros((n, n))
W[np.ix_(A, B)] = G_AB
W[np.ix_(B, C)] = G_BC
W[np.ix_(A, C)] = G_AC
W = W + W.T
L = np.diag(W.sum(1)) - W                      # network Laplacian

V_A = rng.uniform(-0.2, 0.2, N)
V_C = np.zeros(N)
# floating B: solve L_BB V_B = -L_BA V_A - L_BC V_C
V_B = np.linalg.solve(L[np.ix_(B, B)], -L[np.ix_(B, A)] @ V_A - L[np.ix_(B, C)] @ V_C)
V = np.concatenate([V_A, V_B, V_C])
I_C_nodal = -(L @ V)[C]                        # current flowing into the C virtual grounds

D_B = np.diag(G_AB.sum(0) + G_BC.sum(1))
M_eff = G_AC.T + G_BC.T @ np.linalg.inv(D_B) @ G_AB.T
print("1. passive, B floating")
print("   max |nodal - closed form| / max|I| =",
      np.abs(I_C_nodal - M_eff @ V_A).max() / np.abs(I_C_nodal).max())
print("   L_BB diagonal (no B-B coupling):", np.allclose(L[np.ix_(B, B)], D_B))
print("   B grounded instead -> G_BC carries no current; I_C = G_AC^T V_A, I_B = G_AB^T V_A")

# rank bookkeeping when the middle family is thin (r < N wires)
r = 2
g_ab, g_bc = rng.uniform(1e-6, 1e-4, (N, r)), rng.uniform(1e-6, 1e-4, (r, N))
d = np.diag(g_ab.sum(0) + g_bc.sum(1))
print("   thin middle family, r = 2: rank of indirect term =",
      np.linalg.matrix_rank(g_bc.T @ np.linalg.inv(d) @ g_ab.T))

# ---------- 2. triple-point index constraint ----------
# family A: y = i*h ; B (60 deg): y = sqrt3*(x - j) ; C (120 deg): y = -sqrt3*(x - k)
h, s3 = np.sqrt(3) / 2, np.sqrt(3)
Nw = 7
idx = range(-Nw, Nw + 1)
triples = []
for i, j in itertools.product(idx, idx):
    y = i * h
    x = j + y / s3                 # A_i meets B_j here
    k = x + y / s3                 # which C line passes through that point
    if abs(k - round(k)) < 1e-9 and int(round(k)) in idx:
        triples.append((i, j, int(round(k))))
triples = np.array(triples)
print("\n2. geometry")
print("   every A-B crossing lies on a C wire; k - i - j is constant:",
      np.unique(triples[:, 2] - triples[:, 0] - triples[:, 1]))
print(f"   wires per family = {len(idx)}, triple points = {len(triples)}, "
      f"N^2 = {len(idx)**2}, N^3 = {len(idx)**3}")

# ---------- 3. multiplying element at each triple point -> convolution ----------
n = 8
x, y = rng.normal(size=n), rng.normal(size=n)
z = np.zeros(2 * n - 1)
for i in range(n):
    for j in range(n):
        z[i + j] += x[i] * y[j]            # wire k = i + j collects cell (i, j)
print("\n3. active (bilinear cell at triple points)")
print("   matches np.convolve:", np.allclose(z, np.convolve(x, y)))

# ---------- 4. layout figure ----------
def draw(ax, offset, title):
    R = 3.2
    fam = [(0, "tab:blue", "A"), (60, "tab:red", "B"), (120, "tab:green", "C")]
    for ang, col, lab in fam:
        t = np.deg2rad(ang)
        dvec, nvec = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)])
        for m in range(-3, 4):
            c = (m * h + (offset if lab == "C" else 0.0)) * nvec
            p, q = c - R * dvec, c + R * dvec
            ax.plot([p[0], q[0]], [p[1], q[1]], color=col, lw=2.2,
                    label=lab if m == -3 else None)
    ax.set_xlim(-2.6, 2.6); ax.set_ylim(-2.6, 2.6)
    ax.set_aspect("equal"); ax.axis("off"); ax.set_title(title, fontsize=10)
    ax.legend(loc="lower right", fontsize=8, frameon=True)

fig, axs = plt.subplots(1, 2, figsize=(10, 5))
draw(axs[0], 0.0, "(a) Coincident: three wires meet at each node\n"
                  "nodes obey i + j + k = const  ->  N$^2$ triple points")
draw(axs[1], h / 2, "(b) Offset (kagome): pairwise crossings only\n"
                    "three matrices G$_{AB}$, G$_{BC}$, G$_{AC}$  ->  3N$^2$ junctions")
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid_layouts.png", dpi=160)
print("\n4. wrote trigrid_layouts.png")
