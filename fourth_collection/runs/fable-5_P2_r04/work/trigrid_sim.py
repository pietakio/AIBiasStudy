"""
Tri-grid (three-line-family) resistive array: steady-state analysis.

Geometry (oblique coordinates):
  a-lines: x = i,         i = 0..N-1   (driven inputs V_a)
  b-lines: y = j,         j = 0..N-1   (driven inputs V_b, or grounded)
  c-lines: x + y = k,     k = 0..2N-2  (held at virtual ground, read I_c)

At each lattice point (i, j) all three lines are concurrent. We model the
junction as a three-terminal "Y": conductances ga, gb, gc from the three
lines to a private internal node u_ij. Lines are ideal (zero wire resistance).

Internal node:  u = (ga*Va_i + gb*Vb_j + gc*0) / (ga + gb + gc)
Current into c-line k=i+j:  gc * u
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5
K = 2 * N - 1

# ---------------------------------------------------------------- core solver
def solve(Va, Vb, ga, gb, gc):
    """Return (Ic, Ib_drawn, Ia_drawn): c-line currents and source loading."""
    Ic = np.zeros(K)
    Ia = np.zeros(N)
    Ib = np.zeros(N)
    for i in range(N):
        for j in range(N):
            s = ga[i, j] + gb[i, j] + gc[i, j]
            u = (ga[i, j] * Va[i] + gb[i, j] * Vb[j]) / s
            Ic[i + j] += gc[i, j] * u
            Ia[i] += ga[i, j] * (Va[i] - u)   # current supplied by source a_i
            Ib[j] += gb[i, j] * (Vb[j] - u)   # current supplied by source b_j
    return Ic, Ia, Ib

# random device states
ga = rng.uniform(0.1, 1.0, (N, N))
gb = rng.uniform(0.1, 1.0, (N, N))
gc = rng.uniform(0.1, 1.0, (N, N))

# ------------------------------------------------- 1) superposition / linearity
Va1, Vb1 = rng.normal(size=N), rng.normal(size=N)
Va2, Vb2 = rng.normal(size=N), rng.normal(size=N)
al, be = 1.7, -0.6
lhs, _, _ = solve(al * Va1 + be * Va2, al * Vb1 + be * Vb2, ga, gb, gc)
r1, _, _ = solve(Va1, Vb1, ga, gb, gc)
r2, _, _ = solve(Va2, Vb2, ga, gb, gc)
sup_err = np.max(np.abs(lhs - (al * r1 + be * r2)))
print(f"[1] superposition residual (should be ~0): {sup_err:.3e}")
print("    => steady state is strictly LINEAR: I_c = A @ V_a + B @ V_b")
print("       No bilinear/trilinear terms are possible with linear resistors.")

# ------------------------------------------------- 2) extract effective A, B
A = np.zeros((K, N))
B = np.zeros((K, N))
for i in range(N):
    e = np.zeros(N); e[i] = 1.0
    A[:, i], _, _ = solve(e, np.zeros(N), ga, gb, gc)[0], None, None
for j in range(N):
    e = np.zeros(N); e[j] = 1.0
    B[:, j] = solve(np.zeros(N), e, ga, gb, gc)[0]
print("\n[2] support of A (k x i), nonzero iff 0 <= k - i <= N-1 (Toeplitz band):")
print((np.abs(A) > 1e-12).astype(int))

# ------------------------------------------------- 3) program a true convolution
# Target: I_c(k) = sum_{i+j=k} h_j * x_i  = (h * x)_k   with V_b grounded.
# Effective a->c weight at node (i,j):  w_ij = ga*gc / (ga+gb+gc). Set w_ij = h_j.
h = np.array([0.05, 0.25, 0.4, 0.2, 0.1])          # kernel, all w in (0,1)
gc_p = np.ones((N, N))
gb_p = np.full((N, N), 0.2)
ga_p = np.zeros((N, N))
for i in range(N):
    for j in range(N):
        w = h[j]                                   # want ga/(ga+1.2) = w
        ga_p[i, j] = 1.2 * w / (1.0 - w)
x = rng.normal(size=N)
Ic_hw, _, _ = solve(x, np.zeros(N), ga_p, gb_p, gc_p)
conv = np.convolve(x, h)
print(f"\n[3] programmed convolution vs numpy.convolve, max error: "
      f"{np.max(np.abs(Ic_hw - conv)):.3e}")

# ------------------------------------------------- 4) intra-node weight coupling
# Changing gb at one node shifts the a->c weight of the SAME node (ratiometric).
w_before = ga[2, 3] * gc[2, 3] / (ga[2, 3] + gb[2, 3] + gc[2, 3])
gb_mod = gb.copy(); gb_mod[2, 3] *= 5.0
w_after = ga[2, 3] * gc[2, 3] / (ga[2, 3] + gb_mod[2, 3] + gc[2, 3])
print(f"\n[4] a->c weight at node (2,3): {w_before:.4f} -> {w_after:.4f} "
      f"after changing ONLY gb there (programming is coupled within a node).")

# ------------------------------------------------- 5) dual-readout mode
# Ground BOTH b and c, drive a: one input vector, two simultaneous projections.
Ic_d = np.zeros(K); Ib_d = np.zeros(N)
Va = rng.normal(size=N)
for i in range(N):
    for j in range(N):
        s = ga[i, j] + gb[i, j] + gc[i, j]
        u = ga[i, j] * Va[i] / s
        Ic_d[i + j] += gc[i, j] * u
        Ib_d[j] += gb[i, j] * u
print("\n[5] dual readout (b,c both sensing): I_b = W_b V_a and I_c = W_c V_a")
print("    computed simultaneously from one drive; W_b dense, W_c banded.")

# ------------------------------------------------- figure
fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))
im0 = axes[0].imshow(A, cmap="viridis", aspect="auto")
axes[0].set_title("Effective $A$: $I_c = A V_a$\n(banded / Toeplitz support)")
axes[0].set_xlabel("a-line $i$"); axes[0].set_ylabel("c-line $k$")
plt.colorbar(im0, ax=axes[0], fraction=0.046)
im1 = axes[1].imshow(B, cmap="viridis", aspect="auto")
axes[1].set_title("Effective $B$: $I_c = B V_b$\n(second input, same array)")
axes[1].set_xlabel("b-line $j$"); axes[1].set_ylabel("c-line $k$")
plt.colorbar(im1, ax=axes[1], fraction=0.046)
axes[2].stem(np.arange(K), conv, linefmt="C0-", markerfmt="C0o",
             label="numpy.convolve(x, h)")
axes[2].plot(np.arange(K), Ic_hw, "C3x", ms=9, mew=2, label="tri-grid $I_c$")
axes[2].set_title("Native convolution on the c-lines")
axes[2].set_xlabel("c-line $k$"); axes[2].legend(fontsize=8)
fig.tight_layout()
fig.savefig("trigrid_results.png", dpi=150)
print("\nFigure written to trigrid_results.png")
