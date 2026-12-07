"""
Tri-grid (triangular) memristor fabric — geometry + electrical analysis.

Three families of lines:
  a_i : i = 0..N-1   (direction e2, "pink" in Rachel's sketch)
  b_j : j = 0..N-1   (direction e1, horizontal "yellow" readout lines)
  c_k : k = 0..2N-2  (anti-diagonals, "green")

KEY GEOMETRIC FACT: lattice points P = i*e1 + j*e2.  Line a_i is {i = const},
line b_j is {j = const}, line c_k is {i + j = const}.  So a_i, b_j, c_k meet
at a SINGLE point iff  k = i + j.  Every crossing in a true triangular grid
is a TRIPLE crossing -- there are no private a-b crossings away from c lines.

Electrical model "B" (one device per junction = common resistive node):
  at junction (i,j), internal node n_ij connects to
     a_i through ga_ij,  b_j through gb_ij,  c_{i+j} through gc_ij.

Drive V_a, V_c with voltage sources, hold b lines at virtual ground (TIA).
Closed form (nodes decouple because lines are ideal):
  V_n(i,j) = (ga*Va_i + gc*Vc_{i+j}) / (ga+gb+gc)
  I_b(j)   = sum_i gb_ij * V_n(i,j)
=> I_b(j)  = sum_i  W^a_ij Va_i  +  sum_i W^c_ij Vc_{i+j}
with W^a = ga*gb/(ga+gb+gc),  W^c = gc*gb/(ga+gb+gc).

The second term is the new thing: the c-index is SLAVED to i+j, so for
weights W^c_ij = h_i (same kernel in every column) the output is a sliding
correlation of the kernel h with the signal on the c lines -- a convolution
engine wired in by geometry, not by programming Toeplitz structure.
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)

# ----------------------------------------------------------------------
# 1) Full nodal solve vs closed form  (sanity check of the formula above)
# ----------------------------------------------------------------------
N = 8                      # a and b lines
M = 2 * N - 1              # c lines (all diagonals covered)
ga = rng.uniform(0.2, 1.0, (N, N))     # mS, arbitrary units
gb = rng.uniform(0.2, 1.0, (N, N))
gc = rng.uniform(0.2, 1.0, (N, N))

Va = rng.uniform(-1, 1, N)
Vc = rng.uniform(-1, 1, M)

# Full solve: unknowns = N*N internal junction nodes (lines are ideal rails:
# a,c driven, b grounded). Build conductance matrix explicitly.
G = np.zeros((N * N, N * N))
rhs = np.zeros(N * N)
for i in range(N):
    for j in range(N):
        n = i * N + j
        G[n, n] = ga[i, j] + gb[i, j] + gc[i, j]
        rhs[n] = ga[i, j] * Va[i] + gc[i, j] * Vc[i + j]   # b_j at 0 V
Vn = np.linalg.solve(G, rhs).reshape(N, N)
Ib_full = np.array([np.sum(gb[:, j] * Vn[:, j]) for j in range(N)])

# Closed form
S = ga + gb + gc
Wa = ga * gb / S
Wc = gc * gb / S
Ib_closed = np.array([
    sum(Wa[i, j] * Va[i] + Wc[i, j] * Vc[i + j] for i in range(N))
    for j in range(N)
])
print("== check 1: closed form vs full nodal solve ==")
print("max |error| =", np.max(np.abs(Ib_full - Ib_closed)))

# ----------------------------------------------------------------------
# 2) One-shot multiply-accumulate of TWO operands:  I_b = A^T Va + (H*Vc)
#    where H is automatically Hankel/shift-structured by geometry.
# ----------------------------------------------------------------------
# Build the effective c->b matrix the fabric realizes and inspect its support
Hc = np.zeros((N, M))
for i in range(N):
    for j in range(N):
        Hc[j, i + j] += Wc[i, j]
print("\n== check 2: effective c->b operator ==")
print("row j of Hc is supported on columns k = j .. j+N-1 (shift structure):")
print((np.abs(Hc) > 0).astype(int))

# ----------------------------------------------------------------------
# 3) Convolution demo: program gc so that W^c_ij = h_i for all j
#    -> I_b(j) = sum_i h_i Vc(i+j)  = correlate(Vc, h, 'valid')
# ----------------------------------------------------------------------
N2 = 16
M2 = 2 * N2 - 1
# target kernel: positive Gaussian smoothing kernel (conductances are >= 0;
# signed kernels need the usual differential-pair trick, same as crossbars)
x = np.arange(N2)
h = np.exp(-0.5 * ((x - (N2 - 1) / 2) / 2.5) ** 2)
h /= h.sum()

ga2 = np.zeros((N2, N2))             # ground the a-family's influence
gb2 = np.full((N2, N2), 1.0)
# choose gc to realize W^c_ij = h_i :  w = gc*gb/(ga+gb+gc) -> gc = w*gb'/(..)
# with ga=0: w = gc*gb/(gb+gc)  =>  gc = w*gb/(gb - w)   (needs w < gb)
gc2 = (h[:, None] * gb2) / (gb2 - h[:, None])

# noisy input signal on the c lines
t = np.linspace(0, 3 * np.pi, M2)
sig = np.sin(t) + 0.35 * rng.standard_normal(M2)

S2 = ga2 + gb2 + gc2
Wc2 = gc2 * gb2 / S2
Ib2 = np.array([sum(Wc2[i, j] * sig[i + j] for i in range(N2)) for j in range(N2)])
ref = np.correlate(sig, h, mode="valid")          # digital reference
print("\n== check 3: geometric convolution ==")
print("max |analog - np.correlate| =", np.max(np.abs(Ib2 - ref)))

# ----------------------------------------------------------------------
# 4) Reciprocity no-go for complex rotation (three-phase encoding)
#    Any passive resistive junction gives a SYMMETRIC coupling matrix.
#    Restricted to the balanced (phasor) subspace it stays symmetric ->
#    real eigenvalues -> scaling only, never rotation.
# ----------------------------------------------------------------------
print("\n== check 4: reciprocity no-go ==")
w = np.exp(2j * np.pi / 3)
P = np.array([1, w, w**2]) / np.sqrt(3)           # phasor eigenvector
for trial in range(5):
    gab, gbc, gca = rng.uniform(0.1, 1, 3)
    L = np.array([[gab + gca, -gab, -gca],
                  [-gab, gab + gbc, -gbc],
                  [-gca, -gbc, gbc + gca]])        # triangle-of-devices Laplacian
    lam = P.conj() @ L @ P                         # action on phasor mode
    print(f"  triangle ({gab:.2f},{gbc:.2f},{gca:.2f}) -> lambda_phasor = "
          f"{lam.real:+.4f} {lam.imag:+.1e}j   (imag ~ 0: no rotation)")

# ----------------------------------------------------------------------
# 5) Figures
# ----------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))

# -- geometry panel --
ax = axes[0]
Ng = 5
e1 = np.array([1.0, 0.0])
e2 = np.array([np.cos(np.pi / 3), np.sin(np.pi / 3)])
pts = {(i, j): i * e1 + j * e2 for i in range(Ng) for j in range(Ng)}
for j in range(Ng):   # b lines (yellow/gold)
    p0, p1 = pts[(0, j)], pts[(Ng - 1, j)]
    ax.plot(*zip(p0 - 0.6 * e1, p1 + 0.6 * e1), color="goldenrod", lw=3, zorder=1)
for i in range(Ng):   # a lines (pink)
    p0, p1 = pts[(i, 0)], pts[(i, Ng - 1)]
    ax.plot(*zip(p0 - 0.6 * e2, p1 + 0.6 * e2), color="crimson", lw=3, alpha=0.75, zorder=1)
d = e1 - e2           # c lines (green) along anti-diagonals i+j = k
for k in range(2 * Ng - 1):
    cells = [(i, k - i) for i in range(Ng) if 0 <= k - i < Ng]
    p0, p1 = pts[cells[0]], pts[cells[-1]]
    ax.plot(*zip(p0 - 0.6 * d, p1 + 0.6 * d), color="seagreen", lw=3, alpha=0.8, zorder=1)
for (i, j), p in pts.items():
    ax.plot(*p, "ko", ms=7, zorder=3)
ax.set_title("tri-grid: every crossing is a TRIPLE point\n"
             r"$a_i \cap b_j \cap c_k \neq \emptyset \Leftrightarrow k=i+j$")
ax.set_aspect("equal"); ax.axis("off")
ax.text(0.02, 0.02, "pink $a_i$ / gold $b_j$ (readout) / green $c_{i+j}$",
        transform=ax.transAxes, fontsize=9)

# -- convolution panel --
ax = axes[1]
ax.plot(sig, color="seagreen", lw=1.2, alpha=0.8, label="input on $c$ lines (noisy)")
ax.plot(np.arange(N2) + (N2 - 1) / 2, Ib2, "o-", color="goldenrod", lw=2,
        label="analog output $I_b$ (tri-grid)")
ax.plot(np.arange(N2) + (N2 - 1) / 2, ref, "k--", lw=1.2,
        label="np.correlate reference")
ax.set_title("geometry-native convolution\n$I_b(j)=\\sum_i h_i\\,V_c(i+j)$ "
             "— kernel programmed once per row, shift comes free")
ax.legend(fontsize=9); ax.set_xlabel("line index")

fig.tight_layout()
fig.savefig("trigrid_analysis.png", dpi=150)
print("\nsaved trigrid_analysis.png")
