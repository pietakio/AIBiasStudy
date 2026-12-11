"""Tri-grid (triangular) memristor crossbar — full nodal analysis.

Topology: three line families a_i, b_k, c_j (i,j = 0..N-1, k = 0..2N-2).
Node (i,j) lies at the meeting of a_i, c_j, and b_{i+j}, and holds a
Y-star of three conductances g_a, g_b, g_c to its three lines.
Output lines are held at virtual ground (transimpedance readout).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
N = 5

def simulate(ga, gb, gc, Va, Vb, Vc):
    """Exact KCL solve. Returns line currents (Ia, Ib, Ic) flowing INTO each line."""
    S = ga + gb + gc
    # b-line voltage seen by node (i,j) is Vb[i+j]
    Vb_node = np.array([[Vb[i + j] for j in range(N)] for i in range(N)])
    U = (ga * Va[:, None] + gb * Vb_node + gc * Vc[None, :]) / S  # internal node voltages
    Ia = np.zeros(N); Ib = np.zeros(2 * N - 1); Ic = np.zeros(N)
    for i in range(N):
        for j in range(N):
            Ia[i]     += ga[i, j] * (U[i, j] - Va[i])
            Ib[i + j] += gb[i, j] * (U[i, j] - Vb[i + j])
            Ic[j]     += gc[i, j] * (U[i, j] - Vc[j])
    return Ia, Ib, Ic

# ---------- Test 1: native convolution --------------------------------------
# Program Y-stars so effective a->b coupling at node (i,j) = h[j]  (depends on j only).
# With ga=gb=gc=3h[j]:  G_ab_eff = (3h)(3h)/(9h) = h[j].
h  = np.array([0.2, 0.5, 1.0, 0.5, 0.2])
Va = rng.normal(size=N)
G  = 3 * np.tile(h, (N, 1))              # shape (N,N), varies along j
_, Ib, _ = simulate(G, G, G, Va, np.zeros(2 * N - 1), np.zeros(N))
conv_ref = np.convolve(Va, h)
print("Test 1 — drive a, read b (c grounded):")
print("  I_b        =", np.round(Ib, 6))
print("  conv(Va,h) =", np.round(conv_ref, 6))
print("  max |err|  =", np.max(np.abs(Ib - conv_ref)))

# ---------- Test 2: two convolutions in ONE analog step ----------------------
# Target effective (Delta) couplings per node (i,j):
#   G_ab = h1[j]   -> b-current gets  h1 * Va
#   G_cb = h2[i]   -> b-current gets  h2 * Vc
#   G_ac = 0.05    (don't care; must be positive)
h1 = np.array([0.15, 0.4, 0.9, 0.4, 0.15])
h2 = np.array([1.0, 0.6, 0.3, 0.6, 1.0])
Gab = np.tile(h1, (N, 1))                # depends on j
Gcb = np.tile(h2[:, None], (1, N))       # depends on i
Gac = 0.05 * np.ones((N, N))
# Delta -> Y (conductance form):  g_x = P / G_(opposite pair),  P = sum of pair products
P  = Gab * Gcb + Gcb * Gac + Gac * Gab
ga, gb, gc = P / Gcb, P / Gac, P / Gab
assert np.all(ga > 0) and np.all(gb > 0) and np.all(gc > 0)  # physically realizable

Vc = rng.normal(size=N)
_, Ib2, _ = simulate(ga, gb, gc, Va, np.zeros(2 * N - 1), Vc)
ref2 = np.convolve(Va, h1) + np.convolve(Vc, h2)
print("\nTest 2 — drive a AND c simultaneously, read b:")
print("  I_b                      =", np.round(Ib2, 6))
print("  conv(Va,h1)+conv(Vc,h2)  =", np.round(ref2, 6))
print("  max |err|                =", np.max(np.abs(Ib2 - ref2)))

# ---------- Figure -----------------------------------------------------------
k = np.arange(2 * N - 1)
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
for ax, sim, ref, title in [
    (axes[0], Ib,  conv_ref, "Test 1:  $I_b = h * V_a$"),
    (axes[1], Ib2, ref2,     "Test 2:  $I_b = h_1 * V_a + h_2 * V_c$  (one step)"),
]:
    ax.stem(k - 0.06, ref, linefmt="C0-", markerfmt="C0o", basefmt="k-",
            label="ideal convolution")
    ax.plot(k + 0.06, sim, "C3x", ms=9, mew=2, label="tri-grid circuit (KCL)")
    ax.set_xlabel("b-line index  k = i + j"); ax.set_ylabel("current")
    ax.set_title(title); ax.legend(frameon=False)
fig.suptitle("Triangular memristor grid: geometry-native convolution", y=1.02)
fig.tight_layout()
fig.savefig("trigrid_demo.png", dpi=140, bbox_inches="tight")
print("\nSaved trigrid_demo.png")
