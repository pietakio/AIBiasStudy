"""Tri-grid memristor array: geometry + circuit checks.
Wire families: a (inputs), b (horizontal), c (third family).
Indexing follows Rachel's sketch: R_ij sits on a_i and b_j.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
rng = np.random.default_rng(0)

# ---------- 1. Geometry: which c-line passes through crossing (a_i, b_j)? ----------
e1 = np.array([1.0, 0.0])                 # step along a b-line (i -> i+1)
e2 = np.array([-0.5, np.sqrt(3) / 2])     # step along an a-line (j -> j+1)
off = (N - 1) // 2
kmap = {(i, j): i - j + off for i in range(N) for j in range(N)}
triple = {p: k for p, k in kmap.items() if 0 <= k < N}
pair_only = sorted(p for p, k in kmap.items() if not (0 <= k < N))
print("1. GEOMETRY")
print("   triple points:", len(triple), " a-b-only crossings:", len(pair_only), pair_only)

# ---------- 2. Passive linear network: full nodal analysis ----------
# Each triple point holds a 'delta' of three 2-terminal memristors (a-b, b-c, a-c).
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for (i, j), k in triple.items():
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)
for (i, j) in pair_only:
    Gab[i, j] = rng.uniform(0.1, 1.0)

Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])   # tripartite adjacency
L = np.diag(A.sum(1)) - A                                           # Laplacian: I = L V
ia, ib, ic = np.arange(N), np.arange(N, 2 * N), np.arange(2 * N, 3 * N)

def solve(Va, float_b=True):
    """Drive a-lines with Va, ground c-lines, b floating (or grounded). Returns Vb, current INTO c amps."""
    V = np.zeros(3 * N); V[ia] = Va
    if float_b:
        V[ib] = np.linalg.solve(L[np.ix_(ib, ib)], -L[np.ix_(ib, ia)] @ Va)
    return V[ib], -(L @ V)[ic]

x = rng.uniform(-1, 1, N)
Vb, Ic = solve(x)
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
M_eff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("2. PASSIVE LINEAR")
print("   b floating: I_c == (Gac^T + Gbc^T Db^-1 Gab^T) Va ?", np.allclose(Ic, M_eff @ x))
print("   b-line voltage is a weighted AVERAGE of a-voltages? ", np.allclose(Vb, (Gab.T @ x) / np.diag(Db)))
_, Ic_g = solve(x, float_b=False)
print("   b grounded: I_c == Gac^T Va ?", np.allclose(Ic_g, Gac.T @ x))
x2 = rng.uniform(-1, 1, N)
print("   superposition holds (no bilinear term)?", np.allclose(solve(x + x2)[1], Ic + solve(x2)[1]))
# shortest sneak path
print("   shortest sneak loop: tri-grid = 2 devices in series (a-c-b); 2-layer crossbar = 3")

# ---------- 3. Three-terminal (gated) devices: c-line scales a whole diagonal ----------
W = np.zeros((N, N))
for (i, j) in triple: W[i, j] = 1.0          # uniform stored weights
z = rng.uniform(0, 1, N)                      # gate signals on c-lines
Mz = np.array([[W[i, j] * z[kmap[i, j]] if (i, j) in triple else 0 for j in range(N)] for i in range(N)])
y = Mz.T @ x                                  # currents on b-lines
ref = np.correlate(x, z, mode="same")         # cross-correlation of x with z
print("   I_b == cross-correlation of x with z ?", np.allclose(y, ref),
      "| == convolution of x with reversed z ?", np.allclose(y, np.convolve(x, z[::-1], mode="same")))
print("   bilinear: y(x, z1+z2) = y(x,z1)+y(x,z2), and y(2x,z)=2y(x,z)  -> a genuine 3-index tensor T_ijk x_i z_k")
print("   nonzeros in T: %d of %d (support = the plane k = i - j + %d)" % (len(triple), N**3, off))

# ---------- figure ----------
fig, axs = plt.subplots(1, 2, figsize=(13, 6))
ax = axs[0]
cols = plt.cm.viridis(np.linspace(0.05, 0.95, N))
P = lambda i, j: i * e1 + j * e2
ext = 1.3
for j in range(N):   # b lines
    p0, p1 = P(-ext, j), P(N - 1 + ext, j); ax.plot(*zip(p0, p1), color="#d4b400", lw=2, zorder=1)
    ax.text(*(p1 + [0.15, 0]), f"b{j}", va="center", color="#8a7500", fontsize=11)
for i in range(N):   # a lines
    p0, p1 = P(i, -ext), P(i, N - 1 + ext); ax.plot(*zip(p0, p1), color="#e0526a", lw=2, zorder=1)
    ax.text(*(p1 + [-0.2, 0.15]), f"a{i}", color="#b02040", fontsize=11, ha="center")
for k in range(N):   # c lines: i - j = k - off
    pts = [P(i, j) for (i, j), kk in triple.items() if kk == k]
    pts = sorted(pts, key=lambda p: p[1]); d = (e1 + e2)
    p0, p1 = pts[0] - ext * d, pts[-1] + ext * d
    ax.plot(*zip(p0, p1), color=cols[k], lw=3, zorder=2, alpha=0.9)
    ax.text(*(p0 + [-0.1, -0.3]), f"c{k}", color=cols[k], fontsize=11, ha="center", weight="bold")
for (i, j) in kmap:
    p = P(i, j)
    if (i, j) in triple:
        ax.scatter(*p, s=330, color=cols[triple[i, j]], edgecolor="k", zorder=3)
        ax.text(*p, f"{i}{j}", ha="center", va="center", color="w", fontsize=8, weight="bold", zorder=4)
    else:
        ax.scatter(*p, s=330, color="#cccccc", edgecolor="k", zorder=3)
        ax.text(*p, f"{i}{j}", ha="center", va="center", fontsize=8, zorder=4)
ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Tri-grid: 19 triple points (coloured by c-line)\n+ 6 a-b-only crossings (grey)", fontsize=12)

ax = axs[1]
for i in range(N):
    for j in range(N):
        c = cols[kmap[i, j]] if (i, j) in triple else "#cccccc"
        ax.add_patch(plt.Rectangle((j, N - 1 - i), 1, 1, color=c, ec="w", lw=2))
        lab = f"R{i}{j}\nc{kmap[i,j]}" if (i, j) in triple else f"R{i}{j}\n—"
        ax.text(j + 0.5, N - 1 - i + 0.5, lab, ha="center", va="center",
                color="w" if (i, j) in triple else "k", fontsize=10)
ax.set_xlim(0, N); ax.set_ylim(0, N); ax.set_aspect("equal")
ax.set_xticks(np.arange(N) + 0.5); ax.set_xticklabels([f"b{j}" for j in range(N)])
ax.set_yticks(np.arange(N) + 0.5); ax.set_yticklabels([f"a{i}" for i in range(N)][::-1])
ax.xaxis.tick_top(); ax.tick_params(length=0)
for s in ax.spines.values(): s.set_visible(False)
ax.set_title("Same thing as the a–b matrix:\neach c-wire runs along one DIAGONAL", fontsize=12, pad=28)
plt.tight_layout(); plt.savefig("trigrid_diagonals.png", dpi=130)
print("saved trigrid_diagonals.png")
