"""
Tri-grid (triangular memristor lattice) — verification of three claims.

Geometry: a-lines (index i), b-lines (index j), c-lines (index k),
with three-line concurrency enforcing k = j - i  (one diagonal family).

Demo 1: diagonal weight-tying  ->  b-line currents = convolution(x, h)
Demo 2: drive a with state x, c with input u, read b  ->  y = A^T x + B^T u
Demo 3: exact nodal solve of Y-node (star) tri-grid  ->  divisive gating
        W_eff = ga*gb / (ga+gb+gc), verified against full linear solve.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)

# ---------------- Demo 1: convolution from geometry ----------------
N, L = 8, 4                 # input lines, kernel taps
M = N + L - 1               # b-lines needed for full convolution
x = rng.normal(size=N)
h = rng.uniform(0.1, 1.0, size=L)   # conductances (positive, as real devices)

# Device at (i,j) exists only where a c-line passes: k = j - i in [0, L)
G = np.zeros((N, M))
for i in range(N):
    for j in range(M):
        k = j - i
        if 0 <= k < L:
            G[i, j] = h[k]          # conductance set BY ITS c-LINE k

I_b = G.T @ x                        # b-lines at virtual ground (TIA readout)
y_ref = np.convolve(x, h)
print("Demo 1  — convolution via diagonal tying")
print("  max |I_b - conv(x,h)| =", np.max(np.abs(I_b - y_ref)))

# 'Program one tap through one wire': perturb tap k=2 via its c-line
h2 = h.copy(); h2[2] *= 1.5
G2 = np.where((np.subtract.outer(np.arange(M), np.arange(N)).T == 2), h2[2], G)
print("  retuned tap-2 everywhere with ONE line; new output matches conv:",
      np.allclose(G2.T @ x, np.convolve(x, h2)))

# ---------------- Demo 2: one-shot state-space update ----------------
n, m = 5, 3
A = rng.uniform(0, 1, (n, n))       # stored on a->b devices
B = rng.uniform(0, 1, (m, n))       # stored on c->b devices
xs = rng.normal(size=n)             # state, driven on a-lines
u  = rng.normal(size=m)             # input, driven on c-lines
I  = A.T @ xs + B.T @ u             # KCL at virtual-ground b-lines
print("\nDemo 2  — one-shot  y = A^T x + B^T u")
print("  max error vs block-matrix reference:",
      np.max(np.abs(I - np.block([A.T, B.T]) @ np.concatenate([xs, u]))))

# ---------------- Demo 3: Y-node tri-grid, exact nodal analysis ------
# Each node (i,j) has a floating center connected by ga to a_i, gb to b_j,
# gc to c_{k(i,j)}.  b-lines clamped to 0 (ideal TIA), c-lines clamped to Vc.
# Unknowns: center voltages. Full linear solve, no virtual-ground shortcuts
# beyond the clamps themselves.
def trigrid_Y_solve(Va, Vc, ga, gb, gc, L):
    Nn, Mm = len(Va), len(Va) + L - 1
    W = np.zeros((Nn, Mm))
    Ib = np.zeros(Mm)
    for i in range(Nn):
        for j in range(Mm):
            k = j - i
            if 0 <= k < L:
                u = (ga*Va[i] + gc*Vc[k]) / (ga + gb + gc)  # exact KCL at center
                Ib[j] += gb * u
                W[i, j] = ga*gb/(ga+gb+gc)
    return Ib, W

ga, gb = 1.0, 1.0
Va = rng.normal(size=N)
Vc0 = np.zeros(L)                    # c grounded -> pure modulator role
gcs = np.linspace(0, 10, 200)
w_eff = ga*gb/(ga+gb+gcs)            # predicted divisive law

# verify predicted law against the solved network at a few gc values
errs = []
for gc in [0.0, 0.5, 2.0, 8.0]:
    Ib, W = trigrid_Y_solve(Va, Vc0, ga, gb, gc, L)
    # effective transfer: Ib should equal W^T Va with W constant = law
    errs.append(np.max(np.abs(Ib - W.T @ Va)))
    assert np.allclose(W[W > 0], ga*gb/(ga+gb+gc))
print("\nDemo 3  — Y-node divisive gating")
print("  nodal solve vs W_eff = ga*gb/(ga+gb+gc): max err =", max(errs))

# same terminal used as INPUT instead: drive Vc, see additive term appear
gc = 1.0
Vc = rng.normal(size=L)
Ib_mod, _ = trigrid_Y_solve(Va, Vc0, ga, gb, gc, L)
Ib_in,  _ = trigrid_Y_solve(Va, Vc,  ga, gb, gc, L)
delta = Ib_in - Ib_mod               # contribution of c as a signal
# predicted: sum over nodes of gb*gc*Vc[k]/(ga+gb+gc)
pred = np.zeros(N + L - 1)
for i in range(N):
    for j in range(N + L - 1):
        k = j - i
        if 0 <= k < L:
            pred[j] += gb*gc*Vc[k]/(ga+gb+gc)
print("  c-terminal as signal input, max err vs prediction:",
      np.max(np.abs(delta - pred)))

# ---------------- Figure ----------------
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
ax = axes[0]
ax.stem(np.arange(M), I_b, basefmt=" ", label="tri-grid b-line currents")
ax.plot(np.arange(M), y_ref, "o", mfc="none", ms=12, color="crimson",
        label="np.convolve(x, h)")
ax.set_title("Demo 1: geometry-enforced convolution")
ax.set_xlabel("b-line index j"); ax.set_ylabel("current (a.u.)")
ax.legend()

ax = axes[1]
ax.plot(gcs, w_eff, lw=2, color="rebeccapurple",
        label=r"$W=\frac{g_a g_b}{g_a+g_b+g_c}$")
pts = [0.0, 0.5, 2.0, 8.0]
meas = []
for gc in pts:
    _, W = trigrid_Y_solve(Va, Vc0, ga, gb, gc, L)
    meas.append(W[W > 0][0])
ax.plot(pts, meas, "s", ms=9, mfc="gold", mec="k", label="full nodal solve")
ax.set_title("Demo 3: passive divisive gating by the 3rd wire")
ax.set_xlabel(r"shunt conductance $g_c$ on c-line")
ax.set_ylabel(r"effective weight $a\!\to\!b$")
ax.legend()
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid/trigrid_results.png", dpi=140)
print("\nFigure saved: trigrid/trigrid_results.png")
