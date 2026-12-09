"""
Simulation of a triangular ("tri-grid") three-wire-family analog array.

Geometry: three line families a_i, b_j, c_k (i,j = 0..N-1, k = 0..2N-2),
with a triple junction wherever k = i + j (concurrency condition of a
triangular line arrangement).

Regime 1: passive star of conductances (ga, gb, gc) at each junction.
  Drive a-lines with voltages x, hold b- and c-lines at virtual ground.
  Each junction star node settles independently (its three neighbors are
  all fixed potentials), so we can solve exactly:
      v_node = ga*x_i / (ga+gb+gc)
      I into b_j += gb * v_node ;  I into c_k += gc * v_node
  -> two simultaneous matrix-vector products with coupled weights;
     the a->c map is forced to be banded/Hankel-structured by geometry.

Regime 2: gated (three-terminal) junction, small-signal model
      I(a_i -> c_k) = K * x_i * y_j      (y_j on the b/gate line)
  -> output on c is the full linear convolution (x*y);
     swapping roles (drive c, read a) gives correlation = the adjoint.

Also: full Kirchhoff solve with finite wire resistance to check the
ideal-virtual-ground analysis against a "real" network.
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5                      # lines per a,b family
Nc = 2 * N - 1             # c-lines needed to cover all junctions

# ---------------------------------------------------------------- Regime 1
ga = rng.uniform(0.2, 1.0, (N, N))   # junction conductances (arb. units)
gb = rng.uniform(0.2, 1.0, (N, N))
gc = rng.uniform(0.2, 1.0, (N, N))
x = rng.uniform(-1, 1, N)            # drive voltages on a-lines

# analytic solution (ideal virtual grounds)
S = ga + gb + gc
vnode = ga * x[:, None] / S                       # junction node potentials
Ib = (gb * vnode).sum(axis=0)                     # current into each b_j
Ic = np.zeros(Nc)
for i in range(N):
    for j in range(N):
        Ic[i + j] += gc[i, j] * vnode[i, j]

# effective transfer matrices
M_ab = (ga * gb / S).T                            # I_b = M_ab @ x  (N x N, dense)
M_ac = np.zeros((Nc, N))                          # I_c = M_ac @ x  (banded!)
for i in range(N):
    for j in range(N):
        M_ac[i + j, i] += (ga[i, j] * gc[i, j] / S[i, j])

assert np.allclose(M_ab @ x, Ib) and np.allclose(M_ac @ x, Ic)
print("Regime 1 (passive stars, ideal virtual grounds):")
print("  I_b = M_ab x  and  I_c = M_ac x   -> verified")
print("  M_ac bandwidth check: nonzeros only where 0 <= k - i <= N-1 :",
      all(abs(M_ac[k, i]) < 1e-15 for k in range(Nc) for i in range(N)
          if not (0 <= k - i <= N - 1)))

# If junction strengths depend only on j (program each b-diagonal uniformly),
# M_ac becomes exactly Toeplitz -> stored-kernel convolution with x.
w = rng.uniform(0.2, 1.0, N)
M_toe = np.zeros((Nc, N))
for i in range(N):
    for j in range(N):
        M_toe[i + j, i] += w[j]
conv_check = np.allclose(M_toe @ x, np.convolve(x, w))
print("  uniform-per-diagonal programming -> M_ac @ x == convolve(x, w):",
      conv_check)

# ---- full Kirchhoff solve with finite wire resistance (sanity check) ----
# Nodes: junction nodes (N*N) + line nodes. Model each line as one node with
# a series access resistance r_acc to its source/ammeter; this captures
# loading without a full distributed-wire model.
def full_solve(r_acc):
    nj = N * N
    nl = N + N + Nc                     # a, b, c line nodes
    def Jn(i, j): return i * N + j
    def An(i): return nj + i
    def Bn(j): return nj + N + j
    def Cn(k): return nj + 2 * N + k
    n = nj + nl
    G = np.zeros((n, n)); Ivec = np.zeros(n)
    def stamp(p, q, g):
        G[p, p] += g; G[q, q] += g; G[p, q] -= g; G[q, p] -= g
    for i in range(N):
        for j in range(N):
            stamp(Jn(i, j), An(i), ga[i, j])
            stamp(Jn(i, j), Bn(j), gb[i, j])
            stamp(Jn(i, j), Cn(i + j), gc[i, j])
    gsrc = 1.0 / r_acc
    for i in range(N):                  # a-lines driven at x_i via r_acc
        G[An(i), An(i)] += gsrc; Ivec[An(i)] += gsrc * x[i]
    for j in range(N):                  # b-lines to ground via r_acc (ammeter)
        G[Bn(j), Bn(j)] += gsrc
    for k in range(Nc):
        G[Cn(k), Cn(k)] += gsrc
    V = np.linalg.solve(G, Ivec)
    Ib_f = np.array([gsrc * V[Bn(j)] for j in range(N)])
    Ic_f = np.array([gsrc * V[Cn(k)] for k in range(Nc)])
    return Ib_f, Ic_f

for r in (1e-6, 0.05, 0.3):
    Ib_f, Ic_f = full_solve(r)
    err = max(np.max(np.abs(Ib_f - Ib)) / np.max(np.abs(Ib)),
              np.max(np.abs(Ic_f - Ic)) / np.max(np.abs(Ic)))
    print(f"  full Kirchhoff solve, access resistance r={r:g}: "
          f"max relative deviation from ideal = {err:.3e}")

# ---------------------------------------------------------------- Regime 2
print("\nRegime 2 (gated three-terminal junctions, I = K * x_i * y_j):")
xs = rng.uniform(-1, 1, N)
ys = rng.uniform(-1, 1, N)
Ic2 = np.zeros(Nc)
for i in range(N):
    for j in range(N):
        Ic2[i + j] += xs[i] * ys[j]          # geometry does the index sum
print("  output on c == np.convolve(x, y):",
      np.allclose(Ic2, np.convolve(xs, ys)))

# role swap: drive c-lines with z, gate with y, read a-lines -> correlation
zs = rng.uniform(-1, 1, Nc)
Ia = np.zeros(N)
for i in range(N):
    for j in range(N):
        Ia[i] += ys[j] * zs[i + j]
print("  role-swapped output on a == correlate(z, y) (adjoint/backprop):",
      np.allclose(Ia, np.correlate(zs, ys, mode="valid")))

# matched filter demo: noisy chirp, template on gate lines, peak at alignment
Nf = 64
t = np.arange(Nf)
template = np.sin(0.2 * t + 0.015 * t**2) * np.hanning(Nf)
sig = np.zeros(3 * Nf)
shift = 71
sig[shift:shift + Nf] = template
sig += 0.6 * rng.standard_normal(sig.size)
mf_out = np.correlate(sig, template, mode="valid")   # what the tri-grid does
print(f"  matched-filter demo: true shift {shift}, "
      f"tri-grid correlator peak at {int(np.argmax(mf_out))}")

# ---------------------------------------------------------------- figure
fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))

im0 = axes[0].imshow(M_ab, cmap="viridis")
axes[0].set_title("Regime 1: effective $a\\to b$ matrix\n(dense, like a normal crossbar)")
axes[0].set_xlabel("input $a_i$"); axes[0].set_ylabel("output $b_j$")
plt.colorbar(im0, ax=axes[0], fraction=0.046)

im1 = axes[1].imshow(M_ac, cmap="viridis")
axes[1].set_title("Regime 1: effective $a\\to c$ matrix\n(geometry forces banded/Toeplitz-like)")
axes[1].set_xlabel("input $a_i$"); axes[1].set_ylabel("output $c_k$")
plt.colorbar(im1, ax=axes[1], fraction=0.046)

axes[2].plot(mf_out, lw=1.2)
axes[2].axvline(shift, color="crimson", ls="--", lw=1,
                label=f"true alignment ({shift})")
axes[2].set_title("Regime 2: one-shot analog matched filter\n(signal $\\times$ signal correlation)")
axes[2].set_xlabel("lag"); axes[2].set_ylabel("$I_a$ (arb.)")
axes[2].legend()

fig.suptitle("Triangular tri-grid array: what the third wire family buys you",
             y=1.03)
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/tri_grid_results.png",
            dpi=150, bbox_inches="tight")
print("\nFigure saved to tri_grid_results.png")
