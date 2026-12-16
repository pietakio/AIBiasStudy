"""
Tri-grid memristor array: my reading of the hand drawing + numerical checks.

Indexing (read off the sketch):
  a-lines (red,    Va0..Va4)  diagonal "\"
  b-lines (yellow, Vb0..Vb4)  horizontal
  c-lines (green,  Vc0..Vc4)  diagonal "/"
  Node R_ij = crossing of a_i and b_j.  The green line through it is
  c_k with k = i - j + 2  (e.g. Vc2 passes R00,R11,R22,R33,R44).
  Triple points exist only where 0 <= k <= 4  -> |i-j| <= 2 -> 19 nodes
  (the shaded hexagon).  R30,R40,R41,R03,R04,R14 are a-b crossings only.
"""
import numpy as np
import matplotlib.pyplot as plt

N = 5
rng = np.random.default_rng(0)
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print(f"triple-point nodes: {len(nodes)} (of {N*N} a-b crossings)")

# ---------------------------------------------------------------------------
# Figure: my reading of the drawing
# ---------------------------------------------------------------------------
def pos(i, j):  # a_i x b_j in the plane; a-lines tilt "\" , b horizontal
    return np.array([i + 0.5 * j, j * np.sqrt(3) / 2])

fig, ax = plt.subplots(figsize=(7, 6))
for i in range(N):
    p, q = pos(i, -0.6), pos(i, N - 0.4)
    ax.plot([p[0], q[0]], [p[1], q[1]], color="tab:red", lw=2, alpha=.6)
    ax.text(*q + [0, .15], f"a{i}", color="tab:red", ha="center")
for j in range(N):
    p, q = pos(-0.6, j), pos(N - 0.4, j)
    ax.plot([p[0], q[0]], [p[1], q[1]], color="goldenrod", lw=2, alpha=.6)
    ax.text(*q + [.15, 0], f"b{j}", color="goldenrod", va="center")
for k in range(N):
    pts = np.array([pos(i, i - k + 2) for i in range(N) if 0 <= i - k + 2 < N])
    d = pts[-1] - pts[0]; d /= np.linalg.norm(d)
    p, q = pts[0] - 0.7 * d, pts[-1] + 0.7 * d
    ax.plot([p[0], q[0]], [p[1], q[1]], color="tab:green", lw=2, alpha=.6)
    ax.text(*p - [.1, .2], f"c{k}", color="tab:green", ha="center")
for i in range(N):
    for j in range(N):
        triple = 0 <= i - j + 2 < N
        ax.plot(*pos(i, j), "ko" if triple else "o", mfc="k" if triple else "w", mec="k", ms=7)
        ax.text(*pos(i, j) + [.08, .08], f"R{i}{j}", fontsize=7)
ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Reading of the sketch: filled = a/b/c triple point (k = i - j + 2)\n"
             "open = a-b crossing only")
plt.tight_layout(); plt.savefig("trigrid_reading.png", dpi=150)

# ---------------------------------------------------------------------------
# Model 1: passive two-terminal memristors between line pairs at each node
#   ("delta" node: G_ab, G_bc, G_ac).  Line index: a=0..4, b=5..9, c=10..14
# ---------------------------------------------------------------------------
A, B, C = 0, N, 2 * N
L = np.zeros((3 * N, 3 * N))
Gab, Gbc, Gac = (np.zeros((N, N)) for _ in range(3))
def add(u, v, g):
    L[u, u] += g; L[v, v] += g; L[u, v] -= g; L[v, u] -= g
for i, j, k in nodes:
    g1, g2, g3 = rng.uniform(1, 10, 3)       # microsiemens, say
    Gab[i, j], Gbc[j, k], Gac[i, k] = g1, g2, g3
    add(A + i, B + j, g1); add(B + j, C + k, g2); add(A + i, C + k, g3)

# (a) whole array is a weighted graph Laplacian -> I = L V  (linear, superposition holds)
V1, V2 = rng.normal(size=3 * N), rng.normal(size=3 * N)
print("superposition holds:", np.allclose(L @ (2 * V1 + 3 * V2), 2 * L @ V1 + 3 * L @ V2))

# (b) drive a, hold b and c at virtual ground -> I_b = -Gab^T V_a  (ordinary MVM)
Va = rng.normal(size=N)
V = np.zeros(3 * N); V[A:A + N] = Va
Ib = (L @ V)[B:B + N]
print("drive a, ground b,c: I_b == -Gab^T Va :", np.allclose(Ib, -Gab.T @ Va))

# (c) drive a, ground b, FLOAT c -> Kron reduction: two-hop path through c-lines
#     G_eff = Gab + Gac D_c^{-1} Gbc^T   (D_c = total conductance on each c-line)
fixed = list(range(A, A + N)) + list(range(B, B + N)); free = list(range(C, C + N))
Vfix = np.r_[Va, np.zeros(N)]
Vc = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fixed)] @ Vfix)
Vall = np.zeros(3 * N); Vall[fixed] = Vfix; Vall[free] = Vc
Ib_float = (L @ Vall)[B:B + N]
Dc = np.diag(L)[C:C + N]
Geff = Gab + Gac @ np.diag(1 / Dc) @ Gbc.T
print("float c: I_b == -(Gab + Gac Dc^-1 Gbc^T)^T Va :", np.allclose(Ib_float, -Geff.T @ Va))
print("   floating c-line voltages are convex averages (all within input range):",
      bool(np.all((Vc >= min(Va.min(), 0) - 1e-12) & (Vc <= max(Va.max(), 0) + 1e-12))))

# ---------------------------------------------------------------------------
# Model 2: gated node (memtransistor-like): a-b channel conductance set by c-line
#   I_ab = (g0 + g1*V_c) * (V_a - V_b), gate draws no current (idealized)
#   b at virtual ground:  I_b[j] = sum_i (g0 + g1*V_c[i-j+2]) * V_a[i]
# ---------------------------------------------------------------------------
x = rng.normal(size=N)      # on a-lines
z = rng.normal(size=N)      # on c-lines
g0, g1 = 0.0, 1.0           # uniform weights to expose the geometry
Ib_gate = np.zeros(N)
for i, j, k in nodes:
    Ib_gate[j] += (g0 + g1 * z[k]) * x[i]
full = np.correlate(z, x, mode="full")        # lags -(N-1)..(N-1)
# I_b[j] = sum_i x_i z_{i-j+2}: the central N lags of the correlation of x and z
ref = np.array([sum(x[i] * z[i - j + 2] for i in range(N) if 0 <= i - j + 2 < N) for j in range(N)])
print("gated tri-grid output = correlation of two LIVE inputs:", np.allclose(Ib_gate, ref))
print("   I_b       :", np.round(Ib_gate, 4))
print("   np.correlate (central 5 lags, reversed):", np.round(full[2:7][::-1], 4))
