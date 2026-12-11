"""Tri-grid crossbar: check what three wire families at 60 degrees compute.

Regime 1: two-terminal (pairwise) memristors  -> linear tripartite network
Regime 2: three-terminal multiplicative devices at triple points -> correlation
"""
import itertools
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
n = 5

# ---------------------------------------------------------------- geometry
# Lattice point (i, j): a-index i, b-index j, as labelled R_ij in the sketch.
# b lines horizontal (row j); a lines run upper-left -> lower-right;
# c lines run lower-left -> upper-right.
def xy(i, j):
    return np.array([i - 0.5 * j + 1.0, j * np.sqrt(3) / 2])   # R00 bottom-left

def c_index(i, j):
    return i - j + (n - 1) // 2          # c_k passes through points with i-j = k-2

pts = list(itertools.product(range(n), range(n)))
triple = [(i, j, c_index(i, j)) for i, j in pts if 0 <= c_index(i, j) < n]
ab_only = [(i, j) for i, j in pts if not 0 <= c_index(i, j) < n]
print(f"a-b crossings: {len(pts)}, of which triple points: {len(triple)}, "
      f"a-b only: {len(ab_only)}")
print(f"distinct crossing points incl. b-c-only and a-c-only corners: "
      f"{len(triple) + 3 * len(ab_only)}")

# ---------------------------------------------------------------- regime 1
# Pairwise conductances: A (a-b), B (b-c), C (a-c). Solve the full network by
# nodal analysis with a driven, c grounded (virtual ground), b floating.
A = rng.uniform(0.1, 1, (n, n))   # A[i, j]
B = rng.uniform(0.1, 1, (n, n))   # B[j, k]
C = rng.uniform(0.1, 1, (n, n))   # C[i, k]

N = 3 * n
L = np.zeros((N, N))
def stamp(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i, j in itertools.product(range(n), range(n)):
    stamp(i, n + j, A[i, j])
    stamp(n + i, 2 * n + j, B[i, j])
    stamp(i, 2 * n + j, C[i, j])

Va = rng.normal(size=n)
ia, ib, ic = slice(0, n), slice(n, 2 * n), slice(2 * n, 3 * n)
# b floating: zero net current -> solve L_bb Vb = -L_ba Va (Vc = 0)
Vb = np.linalg.solve(L[ib, ib], -L[ib, ia] @ Va)
V = np.concatenate([Va, Vb, np.zeros(n)])
Ic_into_ground = -(L @ V)[ic]            # current delivered to the c virtual grounds

Db = np.diag(A.sum(0) + B.sum(1))
W_pred = C.T + B.T @ np.linalg.inv(Db) @ A.T
print("\nRegime 1 (b floating): max |I_c - (C^T + B^T D_b^-1 A^T) V_a| =",
      np.abs(Ic_into_ground - W_pred @ Va).max())
print("  floating b wires sit at the conductance-weighted mean of neighbours:",
      np.allclose(Vb, (A.T @ Va) / np.diag(Db)))

# rank-limited hidden layer: only r middle wires, no direct a-c devices
r = 2
A2, B2 = rng.uniform(0.1, 1, (n, r)), rng.uniform(0.1, 1, (r, n))
W2 = B2.T @ np.diag(1 / (A2.sum(0) + B2.sum(1))) @ A2.T
print(f"  with {r} floating middle wires, rank of a->c map =",
      np.linalg.matrix_rank(W2))

# ---------------------------------------------------------------- regime 2
# One three-terminal device per triple point: channel between a_i and b_j,
# gated by c_k, with k fixed by the geometry.  Ideal: I = G_ij * c_k * (a_i - b_j).
a = rng.normal(size=n)
c = rng.normal(size=n)
G = np.ones((n, n))

def read_b(a, c, G):
    Ib = np.zeros(n)
    for i, j, k in triple:                 # b at virtual ground
        Ib[j] += G[i, j] * c[k] * a[i]
    return Ib

Ib = read_b(a, c, G)
ref = np.correlate(a, c, mode="same")      # sum_i a_i c_{i-j+2}
print("\nRegime 2 (uniform G): I_b            =", np.round(Ib, 4))
print("  np.correlate(a, c, 'same')         =", np.round(ref, 4))
print("  match:", np.allclose(Ib, ref))

# the effective a->b matrix is Toeplitz: one c wire sets one whole diagonal
M = np.zeros((n, n))
for i, j, k in triple:
    M[j, i] = c[k]
print("  effective matrix (rows b_j, cols a_i), c =", np.round(c, 2))
print(np.round(M, 2))

# same trilinear form read out on the other two families
T = lambda a_, b_, c_: sum(a_[i] * b_[j] * c_[k] for i, j, k in triple)
b = rng.normal(size=n)
eps = 1e-6
grad = lambda f, x: np.array([(f(x + eps * e) - f(x - eps * e)) / (2 * eps)
                              for e in np.eye(n)])
out_b = grad(lambda v: T(a, v, c), b)      # forward:   y = a (*) c
out_a = grad(lambda v: T(v, b, c), a)      # backprop of b to the input a
out_c = grad(lambda v: T(a, b, v), c)      # gradient w.r.t. kernel c
print("  read on b == correlate(a,c):", np.allclose(out_b, ref, atol=1e-6))
print("  read on a == convolve(b,c): ",
      np.allclose(out_a, np.convolve(b, c, mode="same"), atol=1e-6))
print("  read on c == correlate(a,b):",
      np.allclose(out_c, np.correlate(a, b, mode="same"), atol=1e-6))

# how good is a real transistor as the multiplier?  triode-region FET:
# I = beta * ((Vg - Vt) * Vds - Vds^2 / 2)
beta, Vt = 1.0, 0.5
for amp in (0.2, 0.05, 0.01):
    a_s = amp * a / np.abs(a).max()
    Ib_fet = np.zeros(n)
    for i, j, k in triple:
        vov = 0.5 + 0.2 * c[k] / np.abs(c).max()     # gate overdrive, always on
        Ib_fet[j] += beta * (vov * a_s[i] - np.sign(a_s[i]) * a_s[i] ** 2 / 2)
    # differential readout: subtract a run with c = 0 (all gates at bias)
    Ib0 = np.zeros(n)
    for i, j, k in triple:
        Ib0[j] += beta * (0.5 * a_s[i] - np.sign(a_s[i]) * a_s[i] ** 2 / 2)
    ideal = np.correlate(a_s, 0.2 * c / np.abs(c).max(), mode="same")
    err = np.abs((Ib_fet - Ib0) - ideal).max() / np.abs(ideal).max()
    raw = np.abs(Ib_fet - beta * np.correlate(
        a_s, 0.5 + 0.2 * c / np.abs(c).max(), mode="same")).max() / np.abs(ideal).max()
    print(f"  triode FET, |Vds| <= {amp:4.2f} V: single-ended error {raw:.1%}, "
          f"differential error {err:.1e}")

# ---------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 2, figsize=(13, 6))
p = ax[0]
ext = 1.6
for i in range(n):
    p0, p1 = xy(i, 0), xy(i, n - 1)
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    p.plot(*zip(p0 - ext * d, p1 + ext * d), color="crimson", lw=2)
    p.text(*(p1 + (ext + .25) * d), f"$a_{i}$", color="crimson", ha="center")
for j in range(n):
    p0, p1 = xy(0, j), xy(n - 1, j)
    p.plot([-2.2, 6.6], [p0[1], p1[1]], color="goldenrod", lw=2)
    p.text(6.8, p0[1], f"$b_{j}$", color="goldenrod", va="center")
for k in range(n):
    on = [xy(i, j) for i, j, kk in triple if kk == k]
    p0, p1 = min(on, key=lambda q: q[1]), max(on, key=lambda q: q[1])
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    p.plot(*zip(p0 - ext * d, p1 + ext * d), color="seagreen", lw=2)
    p.text(*(p0 - (ext + .25) * d), f"$c_{k}$", color="seagreen", ha="center")
for i, j, k in triple:
    p.plot(*xy(i, j), "ko", ms=5)
    p.text(*(xy(i, j) + [0.08, 0.1]), f"{i}{j}{k}", fontsize=8)
for i, j in ab_only:
    p.plot(*xy(i, j), "o", mfc="white", mec="k", ms=5)
p.set_aspect("equal"); p.axis("off")
p.set_title("Triple points labelled (i j k):  k = i − j + 2\n"
            "open circles: a–b crossings with no c wire")

q = ax[1]
mask = np.full((n, n), np.nan)
for i, j, k in triple:
    mask[j, i] = k
im = q.imshow(mask, cmap="Greens", vmin=-1, vmax=n)
for i, j, k in triple:
    q.text(i, j, f"$c_{k}$", ha="center", va="center")
q.set_xticks(range(n)); q.set_xticklabels([f"$a_{i}$" for i in range(n)])
q.set_yticks(range(n)); q.set_yticklabels([f"$b_{j}$" for j in range(n)])
q.set_title("Effective a→b matrix: each c wire sets one diagonal\n"
            "(19 entries = the hexagon = a banded Toeplitz matrix)")
plt.tight_layout()
plt.savefig("/home/richard/AIWork/work/trigrid_structure.png", dpi=130)
print("\nsaved trigrid_structure.png")
