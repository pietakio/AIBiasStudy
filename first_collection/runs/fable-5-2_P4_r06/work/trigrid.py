"""Tri-grid (three wire families on a triangular lattice) -- numerical checks.
Indexing follows Rachel's drawing: R_ij = crossing of Va_i and Vb_j,
and the c-line through it is k = i - j + 2 (c-lines run along diagonals)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
n = 5
off = (n - 1) // 2
triple = [(i, j, i - j + off) for i in range(n) for j in range(n) if 0 <= i - j + off < n]
pair_only = [(i, j) for i in range(n) for j in range(n) if not (0 <= i - j + off < n)]
print(f"triple points: {len(triple)},  a-b crossings with no c-line: {len(pair_only)}")

# ---------- 1. linear two-terminal devices on every pair at every triple point
Gab = np.zeros((n, n)); Gbc = np.zeros((n, n)); Gac = np.zeros((n, n))
for i, j, k in triple:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)
Z = np.zeros((n, n))
W = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(W.sum(1)) - W            # Laplacian: I = L V  (current injected at each wire)
A, B, C = slice(0, n), slice(n, 2*n), slice(2*n, 3*n)

Va = rng.uniform(-1, 1, n)
# (a) everything clamped: drive a, b and c at virtual ground
V = np.r_[Va, np.zeros(n), np.zeros(n)]
I = L @ V
print("\n[1a] all clamped: I_b == -Gab^T Va ?", np.allclose(I[B], -Gab.T @ Va),
      "| I_c == -Gac^T Va ?", np.allclose(I[C], -Gac.T @ Va))

# (b) float the b layer (no net current into b wires), c at ground
Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)          # KCL on b wires
I_c = L[C, A] @ Va + L[C, B] @ Vb
Db = np.diag(L[B, B])
pred = -(Gac.T + Gbc.T @ np.diag(1/Db) @ Gab.T) @ Va
print("[1b] b floating: I_c == -(Gac^T + Gbc^T D_b^-1 Gab^T) Va ?", np.allclose(I_c, pred))
P = np.diag(1/Db) @ Gab.T
print("     V_b = P Va with P row sums:", np.round(P.sum(1), 3), "(sub-stochastic: leak to c)")

# ---------- 2. three-terminal device at each triple point: channel a->c, gate = b
# ideal multiplier: I_ac = g * Vb * (Va - Vc), c-lines at virtual ground
x = rng.uniform(-1, 1, n)      # signal on a
h = rng.uniform(-1, 1, n)      # pattern on b (the gate lines)
Ic = np.zeros(n)
for i, j, k in triple:
    Ic[k] += h[j] * x[i]
ref = np.correlate(x, h, mode="full")[(n-1)-off:(n-1)+off+1]   # lags -2..2
print("\n[2] gated tri-grid, uniform devices: I_c == cross-correlation(x,h) at lags -2..2 ?",
      np.allclose(Ic, ref))
print("    I_c      =", np.round(Ic, 4))
print("    np.corr  =", np.round(ref, 4))
print("    centre c-line = dot(x,h)?", np.isclose(Ic[off], x @ h))

# flip numbering of b -> convolution (polynomial multiplication)
Icv = np.zeros(n)
for i, j, k in triple:
    Icv[k] += h[n-1-j] * x[i]
print("    renumber b backwards -> I_c == middle 5 coeffs of polynomial product ?",
      np.allclose(Icv, np.convolve(x, h)[off:off+n]))

# realistic-ish: triode FET, I = beta[(Vg-Vt)Vds - Vds^2/2]; signal small on drain
def triode_out(xs, amp):
    out = np.zeros(n)
    for i, j, k in triple:
        vds = amp * xs[i]
        out[k] += (h[j]) * vds - 0.5 * vds**2     # gate overdrive = h[j] (offset removed)
    return out / amp
print("\n    triode-FET nonideality (relative error vs signal amplitude on a-lines):")
for amp in [0.5, 0.1, 0.02]:
    e = np.linalg.norm(triode_out(x, amp) - ref) / np.linalg.norm(ref)
    d = np.linalg.norm((triode_out(x, amp) - triode_out(-x, amp)) / 2 - ref) / np.linalg.norm(ref)
    print(f"      amp={amp:5.2f}: single-ended err={e:.3f}   differential (+x/-x) err={d:.1e}")

# ---------- 3. figure
fig, ax = plt.subplots(1, 2, figsize=(12, 5.2))
e1 = np.array([1.0, 0.0]); e2 = np.array([-0.5, np.sqrt(3)/2])  # lattice vectors
def pos(i, j):  # i along the b-line, j up the rows (matches the sketch)
    return (i - 0.5*j) * e1 * 1.0 + j * np.array([0.0, np.sqrt(3)/2]) + np.array([0.5*j*0, 0])
def P_(i, j): return np.array([i + 0.5*(j) - j, j*np.sqrt(3)/2])
cmap = plt.cm.viridis(np.linspace(0.05, 0.95, n))
a = ax[0]
for j in range(n):   # b lines
    a.plot(*zip(P_(-1.2, j), P_(n+0.2, j)), color="#d4b800", lw=1.5, zorder=1)
    a.text(*(P_(n+0.35, j)), f"$V_{{b{j}}}$", va="center", fontsize=10)
for i in range(n):   # a lines
    a.plot(*zip(P_(i, -1), P_(i, n)), color="#e0507a", lw=1.5, zorder=1)
    a.text(*(P_(i, n+0.25)), f"$V_{{a{i}}}$", ha="center", fontsize=10)
for k in range(n):   # c lines: i - j = k - off
    pts = [P_(i, j) for (i, j, kk) in triple if kk == k]
    p0, p1 = np.array(pts[0]), np.array(pts[-1]); d = (p1 - p0) / np.linalg.norm(p1 - p0)
    a.plot(*zip(p0 - 1.3*d, p1 + 1.3*d), color=cmap[k], lw=3.5, alpha=0.75, zorder=2)
    a.text(*(p0 - 1.7*d), f"$I_{{c{k}}}$", ha="center", va="center", fontsize=10, color=cmap[k])
for i, j, k in triple:
    a.plot(*P_(i, j), "o", color=cmap[k], ms=11, mec="k", zorder=3)
    a.text(*(P_(i, j) + np.array([0.0, -0.27])), f"{i}{j}", ha="center", fontsize=7)
for i, j in pair_only:
    a.plot(*P_(i, j), "o", color="white", ms=8, mec="gray", zorder=3)
a.set_aspect("equal"); a.axis("off")
a.set_title("c-lines are the diagonals of the a–b matrix\n(colour = which c-line; k = i − j + 2)", fontsize=11)

b = ax[1]
lags = np.arange(-off, off+1)
b.bar(lags - 0.18, ref, 0.36, label="np.correlate(x, h)", color="lightgray", ec="k")
b.bar(lags + 0.18, Ic, 0.36, label="tri-grid c-line currents", color=cmap, ec="k")
b.axhline(0, color="k", lw=0.8); b.set_xlabel("lag  (c-line index − 2)"); b.set_ylabel("current (arb.)")
b.set_title("Gated tri-grid: all lags of a cross-correlation in one settle", fontsize=11)
b.legend(frameon=False)
plt.tight_layout(); plt.savefig("trigrid_check.png", dpi=140)
print("\nsaved trigrid_check.png")
