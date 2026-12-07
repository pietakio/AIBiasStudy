"""Tri-grid memristor array: quick sanity checks + geometry picture.

Wire families:  A_i : x = i      B_j : y = j      C_k : x + y = k (+ offset)
Every pair of non-parallel wires crosses once -> tripartite graph K_{n,n,n}.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
n = 5
GAB, GBC, GAC = (rng.uniform(0.1, 1.0, (n, n)) for _ in range(3))

# ---- full nodal (Laplacian) model of the 3n-wire network ------------------
Z = np.zeros((n, n))
W = np.block([[Z, GAB, GAC], [GAB.T, Z, GBC], [GAC.T, GBC.T, Z]])
L = np.diag(W.sum(1)) - W
A, B, C = (slice(k * n, (k + 1) * n) for k in range(3))

# Mode 1: drive A, clamp B and C at 0 V  -> two independent MVMs
vA = rng.normal(size=n)
v = np.zeros(3 * n); v[A] = vA
I = L @ v
print("Mode 1 (all clamped):  I_B = -GAB^T vA ?", np.allclose(I[B], -GAB.T @ vA),
      "|  I_C = -GAC^T vA ?", np.allclose(I[C], -GAC.T @ vA))

# Mode 2: drive A, clamp C at 0 V, let B FLOAT (KCL: net current = 0 on each B wire)
vB = np.linalg.solve(L[B, B], -L[B, A] @ vA)
v[B] = vB
I_C = (L @ v)[C]
DB = np.diag(GAB.sum(0) + GBC.sum(1))            # total conductance hanging on each B wire
M_eff = GAC + GAB @ np.linalg.inv(DB) @ GBC      # direct path + normalised two-hop path
print("Mode 2 (B floating):   I_C = -M_eff^T vA with M_eff = GAC + GAB D_B^-1 GBC ?",
      np.allclose(I_C, -M_eff.T @ vA))
print("   share of M_eff carried by the two-hop term: %.0f%%"
      % (100 * (GAB @ np.linalg.inv(DB) @ GBC).sum() / M_eff.sum()))
sv = np.linalg.svd(GAB @ np.linalg.inv(DB) @ GBC, compute_uv=False)
print("   singular values of two-hop term:", np.round(sv, 4))

# Mode 3: triple-point index rule k = i + j  -> anti-diagonal sums = convolution
a, b = rng.normal(size=n), rng.normal(size=n)
outer = np.outer(a, b)                           # a multiplying 3-terminal cell at each (i,j)
c = np.array([sum(outer[i, k - i] for i in range(n) if 0 <= k - i < n) for k in range(2 * n - 1)])
print("Mode 3 (triple points): C-wire sums == np.convolve(a, b) ?", np.allclose(c, np.convolve(a, b)))

# ---- counting / density ---------------------------------------------------
print("\nwires: 2n=%d (bi) vs 3n=%d (tri);  devices: n^2=%d (bi) vs 3n^2=%d (tri)" % (2*n, 3*n, n*n, 3*n*n))
print("crossings per unit area at wire pitch p: square grid 1/p^2, tri-grid 3/(p^2 sin60) = %.2f/p^2"
      % (3 / np.sin(np.pi / 3)))

# ---- geometry figure (drawn at true 60 degree angles) ----------------------
def xy(u, w):                                    # lattice coords -> plane, 60 deg basis
    return u + 0.5 * w, np.sqrt(3) / 2 * w

fig, axes = plt.subplots(1, 2, figsize=(13, 6.2))
cols = dict(A="#d1495b", B="#00798c", C="#edae49")
for ax, off, title in [(axes[0], 0.0, "Aligned: all three wires meet (triple points, k = i + j)"),
                       (axes[1], 0.5, "Offset by half a pitch: pairwise crossings only (kagome)")]:
    lo, hi = -n, 2 * n
    for i in range(n):
        ax.plot(*zip(xy(i, lo), xy(i, hi)), color=cols["A"], lw=2, label="A wires" if i == 0 else None)
        ax.plot(*zip(xy(lo, i), xy(hi, i)), color=cols["B"], lw=2, label="B wires" if i == 0 else None)
    ks = range(n) if off else range(2 * n - 1)
    for k in ks:
        kk = k + off
        ax.plot(*zip(xy(lo, kk - lo), xy(hi, kk - hi)), color=cols["C"], lw=2, label="C wires" if k == 0 else None)
    for i in range(n):
        for j in range(n):
            triple = (off == 0)
            ax.plot(*xy(i, j), "o", ms=9 if triple else 6, color="k" if triple else "#7b2d8e", zorder=5)
    if off:
        for k in ks:
            for i in range(n):
                ax.plot(*xy(i, k + off - i), "s", ms=5, color="#444", zorder=5)   # A-C
                ax.plot(*xy(k + off - i, i), "^", ms=5, color="#888", zorder=5)   # B-C
    ax.set_title(title, fontsize=11); ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-3.5, 8.5); ax.set_ylim(-4.2, 7.8); ax.legend(loc="upper left", fontsize=9)
axes[0].text(0.5, 0.02, "black dots: A, B and C stacked at one site  (n² sites, C_k collects the anti-diagonal i + j = k)",
             transform=axes[0].transAxes, ha="center", fontsize=9)
axes[1].text(0.5, 0.02, "● A–B   ■ A–C   ▲ B–C : 3n² two-terminal sites on 3n wires  (tripartite K$_{n,n,n}$)",
             transform=axes[1].transAxes, ha="center", fontsize=9)
plt.tight_layout(); plt.savefig("trigrid_geometry.png", dpi=140)
print("saved trigrid_geometry.png")
