"""Figure: tri-grid geometry (left) + live-convolution demo (right)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5))

# ---- left: geometry, colored like the sketch (a=pink, b=yellow/gold, c=green)
N = 5
# junction (i,j) at position p = i*u + j*v with 60-degree basis
u = np.array([np.cos(np.pi / 3), np.sin(np.pi / 3)])   # a-direction step
v = np.array([1.0, 0.0])                                # b-direction step
P = {(i, j): i * u + j * v for i in range(N) for j in range(N)}

for i in range(N):   # a-lines: fixed i, vary j (horizontal? no: along v) ...
    pts = np.array([P[(i, j)] for j in range(N)])
    ax1.plot(pts[:, 0], pts[:, 1], color="gold", lw=5, alpha=0.65, zorder=1)
for j in range(N):   # b-lines
    pts = np.array([P[(i, j)] for i in range(N)])
    ax1.plot(pts[:, 0], pts[:, 1], color="#ff6b81", lw=5, alpha=0.65, zorder=1)
for s in range(2 * N - 1):  # c-lines: i + j = s
    pts = np.array([P[(i, s - i)] for i in range(N) if 0 <= s - i < N])
    ax1.plot(pts[:, 0], pts[:, 1], color="#2ecc71", lw=5, alpha=0.65, zorder=1)

for (i, j), p in P.items():
    ax1.plot(*p, "o", color="k", ms=6, zorder=3)
ax1.annotate("junction (i, j)\ntouches a$_i$, b$_j$, c$_{i+j}$",
             xy=P[(2, 2)], xytext=(P[(2, 2)][0] + 1.3, P[(2, 2)][1] - 1.1),
             arrowprops=dict(arrowstyle="->"), fontsize=10)
ax1.set_title("Tri-grid: 3 wire families, concurrent lines\n"
              r"concurrency constraint $i+j=s$  $\Rightarrow$ convolution structure")
ax1.axis("equal"); ax1.axis("off")
ax1.plot([], [], color="gold", lw=5, label="a-lines (signal in)")
ax1.plot([], [], color="#ff6b81", lw=5, label="b-lines (current out)")
ax1.plot([], [], color="#2ecc71", lw=5, label="c-lines (live gate/kernel)")
ax1.legend(loc="upper left", fontsize=9)

# ---- right: gated tri-grid computing a live convolution
Nn = 32
t = np.arange(Nn)
signal = np.sin(2 * np.pi * t / 16) + 0.6 * (t > 20) + 0.25 * np.sin(2 * np.pi * t / 3.1)
kernel_full = np.zeros(2 * Nn - 1)
# smoothing kernel placed on the c-lines (Gaussian, width 2)
kc = np.exp(-0.5 * ((np.arange(2 * Nn - 1) - (Nn - 1)) / 2.0) ** 2)
kernel_full = kc / kc.sum()

I_b = np.zeros(Nn)
for i in range(Nn):
    for j in range(Nn):
        I_b[j] += kernel_full[i + j] * signal[i]   # gated junction current

ref = np.correlate(kernel_full, signal, mode="valid")
ax2.plot(t, signal, "0.6", lw=1.5, label="live signal on a-lines")
ax2.plot(t, I_b[::-1][::1], lw=0)  # placeholder no-op
ax2.plot(t, I_b, "o", ms=5, color="#c0392b",
         label="analog output currents $I_{b_j}$")
ax2.plot(t, ref, "-", lw=1.2, color="k", alpha=0.7,
         label="numpy correlate (reference)")
ax2.set_title("Gated tri-grid: one-shot convolution of two LIVE vectors\n"
              f"(no device writes; max error {np.abs(I_b - ref).max():.1e})")
ax2.set_xlabel("output line j"); ax2.legend(fontsize=9)
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid/trigrid_overview.png", dpi=150)
print("saved trigrid_overview.png")
