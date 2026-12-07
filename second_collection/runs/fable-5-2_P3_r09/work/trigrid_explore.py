"""Tri-grid crossbar explorations: geometry, passive network algebra, convolution."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)

# ---------- 1. Geometry: where do the three wire families actually cross? ----------
N = 7
offs = np.arange(N) - (N - 1) / 2          # wire offsets, unit pitch
angles = {"A": 0.0, "B": np.pi / 3, "C": 2 * np.pi / 3}
col = {"A": "#c2410c", "B": "#0f766e", "C": "#6d28d9"}

def line(fam, t, s):
    th = angles[fam]
    d = np.array([np.cos(th), np.sin(th)]); n = np.array([-np.sin(th), np.cos(th)])
    return np.outer(s, d) + t * n

def cross(f1, t1, f2, t2):
    n1 = np.array([-np.sin(angles[f1]), np.cos(angles[f1])])
    n2 = np.array([-np.sin(angles[f2]), np.cos(angles[f2])])
    return np.linalg.solve(np.vstack([n1, n2]), np.array([t1, t2]))

fig, axes = plt.subplots(1, 2, figsize=(13, 6.5))
for ax, shift, title in [(axes[0], 0.0, "aligned: triple points (triangular lattice)"),
                         (axes[1], 0.5, "C shifted half a pitch: pairwise only (kagome)")]:
    L = N * 1.25
    s = np.linspace(-L, L, 2)
    for fam in "ABC":
        for t in offs:
            tt = t + (shift if fam == "C" else 0)
            p = line(fam, tt, s)
            ax.plot(p[:, 0], p[:, 1], color=col[fam], lw=1.3, alpha=.8)
    for (f1, f2, c) in [("A", "B", "k"), ("B", "C", "k"), ("A", "C", "k")]:
        pts = np.array([cross(f1, a + (shift if f1 == "C" else 0), f2, b + (shift if f2 == "C" else 0))
                        for a in offs for b in offs])
        ax.plot(pts[:, 0], pts[:, 1], ".", color=c, ms=4)
    ax.set_aspect("equal"); ax.axis("off"); ax.set_title(title, fontsize=12)
fig.suptitle(f"Three families of {N} wires at 0/60/120 deg: full pairwise coverage needs a hexagram footprint", fontsize=13)
fig.tight_layout(); fig.savefig("trigrid_geometry.png", dpi=140)

# count crossings / triple points
def count(shift):
    pts = {}
    for f1, f2 in [("A", "B"), ("B", "C"), ("A", "C")]:
        for a in offs:
            for b in offs:
                p = cross(f1, a + (shift if f1 == "C" else 0), f2, b + (shift if f2 == "C" else 0))
                key = tuple(np.round(p, 6))
                pts.setdefault(key, set()).add(f1 + f2)
    triple = sum(1 for v in pts.values() if len(v) == 3)
    return len(pts), triple
for sh in (0.0, 0.5):
    n, t = count(sh)
    print(f"shift={sh}: distinct crossing sites={n}, triple points={t}, pair crossings total={3*N*N}")

# ---------- 2. Passive linear tri-grid: drive A, float B, read C at virtual ground ----------
nA, nB, nC = 5, 4, 6
Gab = rng.uniform(.1, 1, (nA, nB)); Gbc = rng.uniform(.1, 1, (nB, nC)); Gac = rng.uniform(.1, 1, (nA, nC))
n = nA + nB + nC
W = np.zeros((n, n))
ia, ib, ic = slice(0, nA), slice(nA, nA + nB), slice(nA + nB, n)
W[ia, ib] = Gab; W[ib, ic] = Gbc; W[ia, ic] = Gac; W = W + W.T
Lap = np.diag(W.sum(1)) - W
Va = rng.normal(size=nA)
# brute-force nodal solve: B floating (KCL), C grounded
Vb = np.linalg.solve(Lap[ib, ib], -Lap[ib, ia] @ Va)
Ic_brute = Gac.T @ Va + Gbc.T @ Vb           # current flowing into the grounded C wires
Db = Gab.sum(0) + Gbc.sum(1)
M_eff = Gac.T + Gbc.T @ np.diag(1 / Db) @ Gab.T
print("passive formula  I_C = (G_AC^T + G_BC^T D_B^-1 G_AB^T) V_A  matches nodal solve:",
      np.allclose(Ic_brute, M_eff @ Va))
print("  rank of the through-B term:", np.linalg.matrix_rank(Gbc.T @ np.diag(1 / Db) @ Gab.T), "(= nB =", nB, ")")

# float B AND C: now the floating block is not diagonal -> genuine linear solve
Lii = Lap[nA:, nA:]
Vi = np.linalg.solve(Lii, -Lap[nA:, ia] @ Va)
print("float B and C: floating-block condition number", round(np.linalg.cond(Lii), 2),
      "| all floating voltages inside [min Va, max Va]:", bool((Vi >= Va.min() - 1e-12).all() and (Vi <= Va.max() + 1e-12).all()))

# ---------- 3. Triple points with a multiplicative 3-terminal device -> convolution ----------
m = 6
x = rng.normal(size=m); y = rng.normal(size=m)
wts = np.ones((m, m))                         # uniform device weights
I = np.zeros(2 * m - 1)
for i in range(m):
    for j in range(m):
        I[i + j] += wts[i, j] * x[i] * y[j]   # device at triple point (i, j, k=i+j) dumps onto C wire k
print("uniform-weight triple-point array == np.convolve(x, y):", np.allclose(I, np.convolve(x, y)))
# one-hot addition
a, b = 2, 3
ea = np.eye(m)[a]; eb = np.eye(m)[b]
print(f"one-hot {a} on A, one-hot {b} on B -> C wire lit:", int(np.argmax(np.convolve(ea, eb))))
