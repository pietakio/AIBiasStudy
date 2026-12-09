"""
Tri-grid (triangular memristor crossbar) simulation via nodal analysis.

Geometry: a-lines i=0..n-1 (inputs), c-lines j=0..m-1 (kernel direction),
b-lines k=0..n+m-2 (outputs). Node (i,j) sits on b-line k=i+j.

Devices at each triple node (full delta):
  g_ab(i,j) = h[j]      (the "compute" device: a_i -- b_{i+j})
  g_ac(i,j), g_cb(i,j)  (the other two legs, random parasitics/extra devices)

Read: drive Va = x, hold all b-lines at virtual ground (TIA), measure I_b.
Case 1: c-lines clamped to 0 V  -> expect I_b = conv(x, h) exactly.
Case 2: c-lines floating        -> sneak paths through c corrupt the read.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)

n, m = 5, 5                      # 5 a-lines, 5 c-lines, like Rachel's drawing
K = n + m - 1                    # 9 b-lines needed to catch every crossing
x = rng.uniform(-1, 1, n)        # input signal (voltages on a-lines)
h = rng.uniform(0.1, 1.0, m)     # kernel taps (conductances, mS-ish units)

g_ab = np.tile(h, (n, 1))                      # weight-shared along c-lines
g_ac = rng.uniform(0.1, 1.0, (n, m))           # other delta legs
g_cb = rng.uniform(0.1, 1.0, (n, m))

def read_currents(clamp_c: bool):
    """Return I_b (current into each virtual-ground b-line)."""
    if clamp_c:
        Vc = np.zeros(m)
    else:
        # Solve KCL for floating c-lines (a at x, b at 0):
        # for each c_j: sum_i [ g_ac(i,j)(x_i - Vc_j) + g_cb(i,j)(0 - Vc_j) ] = 0
        Vc = (g_ac * x[:, None]).sum(0) / (g_ac + g_cb).sum(0)
    Ib = np.zeros(K)
    for i in range(n):
        for j in range(m):
            k = i + j
            Ib[k] += g_ab[i, j] * (x[i] - 0.0)   # a -> b leg
            Ib[k] += g_cb[i, j] * (Vc[j] - 0.0)  # c -> b leg
    return Ib

Ib_clamped  = read_currents(clamp_c=True)
Ib_floating = read_currents(clamp_c=False)
conv_true   = np.convolve(x, h)

print("x =", np.round(x, 3))
print("h =", np.round(h, 3))
print("true conv(x,h)      :", np.round(conv_true, 4))
print("I_b, c-lines clamped:", np.round(B := Ib_clamped, 4))
print("max |error| (clamped) :", np.max(np.abs(Ib_clamped - conv_true)))
print("max |error| (floating):", np.max(np.abs(Ib_floating - conv_true)))

# ---- plot ----
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
k = np.arange(K)
axes[0].stem(np.arange(n), x, basefmt=" ")
axes[0].set_title("input x on a-lines"); axes[0].set_xlabel("i")
w = 0.28
axes[1].bar(k - w, conv_true, w, label="np.convolve(x, h)")
axes[1].bar(k,     Ib_clamped, w, label="tri-grid read, c clamped")
axes[1].bar(k + w, Ib_floating, w, label="tri-grid read, c floating")
axes[1].set_title("output currents on b-lines  ($I_{b_k}=\\sum_{i+j=k} h_j x_i$)")
axes[1].set_xlabel("k"); axes[1].legend(fontsize=8)
fig.suptitle("Triangular tri-grid crossbar computes convolution natively", y=1.02)
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid/trigrid_convolution.png", dpi=130, bbox_inches="tight")
print("saved plot.")
