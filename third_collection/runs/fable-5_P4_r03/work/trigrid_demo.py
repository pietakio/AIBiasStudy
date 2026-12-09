"""
Tri-grid (triangular memristor crossbar) — verification of two key claims.

Geometry: three wire families A, B, C in a plane.
A-line i, B-line j, C-line k are concurrent (meet at one node) iff  k = i + j.
(Equivalently i + j - k = 0 — the planar concurrency constraint.)

Claim 1 (convolution mode / "filter rails"):
  Put an A–C memristor at every node (i,j) with conductance g_ac(i,j) = h[j],
  i.e. the SAME value along each B line -> B lines are per-coefficient rails.
  Drive A lines with x, hold C lines at virtual ground, read C currents:
      I_c[k] = sum_{i+j=k} h[j] * x[i]  =  (x * h)[k]   (linear convolution)
  The index arithmetic of convolution is done by the GEOMETRY.

Claim 2 (Y-junction gating / divisive normalization):
  If each node is a wye: three memristors g_a, g_b, g_c from the three wires
  to a floating center node, then with B at virtual ground the effective
  A->B transfer conductance is
      W_eff = g_a * g_b / (g_a + g_b + g_c)
  so the C-plane memristor g_c is a programmable shunting "volume knob"
  (divisive normalization), and the C voltage adds a bias term
      I_b = W_eff * V_a + (g_b g_c / S) * V_c.
  Verified here by brute-force nodal analysis (MNA), not by the formula.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)

# ----------------------------------------------------------------------
# Claim 1: convolution by geometry (delta-style A-C devices only)
# ----------------------------------------------------------------------
N = 8                           # A lines and B lines
x = rng.normal(size=N)          # input signal on A lines (volts)
h = rng.normal(size=N) * 0.5 + 1.0   # filter coefficients (conductances, a.u.)

K = 2 * N - 1                   # number of C lines, k = i + j in 0..2N-2
I_c = np.zeros(K)
for i in range(N):
    for j in range(N):
        k = i + j               # planar concurrency constraint
        g_ac = h[j]             # weight sharing: constant along B-line j
        I_c[k] += g_ac * (x[i] - 0.0)   # C held at virtual ground

ref = np.convolve(x, h)         # ground truth
err = np.max(np.abs(I_c - ref))
print("Claim 1 — convolution mode")
print(f"  max |I_c - conv(x,h)| = {err:.3e}")
assert err < 1e-12

# ----------------------------------------------------------------------
# Claim 2: Y-junction, solved by honest MNA on the floating center node
# ----------------------------------------------------------------------
def y_junction_Ib(ga, gb, gc, Va, Vc):
    """Solve KCL at floating center u, return current delivered into B (at 0V)."""
    # ga*(Va-u) + gb*(0-u) + gc*(Vc-u) = 0
    u = (ga * Va + gc * Vc) / (ga + gb + gc)
    return gb * u

print("\nClaim 2 — Y-junction gating (MNA vs formula)")
ok = True
for _ in range(1000):
    ga, gb, gc = rng.uniform(0.01, 10, size=3)
    Va, Vc = rng.normal(size=2)
    I_mna = y_junction_Ib(ga, gb, gc, Va, Vc)
    S = ga + gb + gc
    I_form = (ga * gb / S) * Va + (gb * gc / S) * Vc
    ok &= abs(I_mna - I_form) < 1e-12
print(f"  1000 random junctions: formula matches MNA -> {ok}")

# Effective weight vs control conductance g_c (the 'volume knob' curve)
gc_sweep = np.linspace(0, 10, 200)

# ----------------------------------------------------------------------
# Bonus: floating C line = weighted-average pooling (divisive normalization)
# ----------------------------------------------------------------------
# One C line crossing M nodes; at each node a single A-C memristor g_m to a
# driven A line at voltage V_m. C line floats; its settled potential is the
# conductance-weighted mean of the inputs.
M = 6
g = rng.uniform(0.1, 3.0, size=M)
V = rng.normal(size=M)
Vc_float = np.sum(g * V) / np.sum(g)        # KCL on the floating line
print("\nBonus — floating C line pools its inputs")
print(f"  V_c(float) = {Vc_float:+.4f}   weighted mean = {np.sum(g*V)/np.sum(g):+.4f}")

# ----------------------------------------------------------------------
# Figure
# ----------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))

ax = axes[0]
kk = np.arange(K)
ax.stem(kk - 0.08, ref, linefmt="C0-", markerfmt="C0o", basefmt=" ",
        label="np.convolve(x, h)")
ax.stem(kk + 0.08, I_c, linefmt="C3--", markerfmt="C3x", basefmt=" ",
        label="tri-grid currents $I_{c,k}$")
ax.set_xlabel("C-line index  k = i + j")
ax.set_ylabel("current (a.u.)")
ax.set_title("Convolution computed by the geometry")
ax.legend()

ax = axes[1]
for ga in (0.5, 1.0, 2.0, 4.0):
    gb = 1.0
    W = ga * gb / (ga + gb + gc_sweep)
    ax.plot(gc_sweep, W, label=f"$g_a={ga}$, $g_b=1$")
ax.set_xlabel("control conductance  $g_c$")
ax.set_ylabel(r"$W_{\rm eff} = g_a g_b/(g_a{+}g_b{+}g_c)$")
ax.set_title("Y-junction: C-plane as divisive gate")
ax.legend()

fig.suptitle("Tri-grid memristor crossbar — two native operations", y=1.02)
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid_demo.png", dpi=140,
            bbox_inches="tight")
print("\nFigure saved: trigrid_demo.png")
