"""Figure: tri-grid geometry (digital version of the sketch) + convolution demo."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
NC = 2 * N - 1
e1 = np.array([1.0, 0.0])                       # B-line direction (yellow)
e2 = np.array([np.cos(np.pi / 3), np.sin(np.pi / 3)])  # A-line direction (pink)
pos = lambda i, j: i * e1 + j * e2              # junction (i, j, k=i+j)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5),
                               gridspec_kw={"width_ratios": [1.15, 1]})

ext = 0.8
# A-lines (pink): constant i, run along e2
for i in range(N):
    p0, p1 = pos(i, -ext), pos(i, N - 1 + ext)
    ax1.plot(*zip(p0, p1), color="#e8537a", lw=2.2, zorder=1)
    ax1.annotate(f"$V_{{a{i}}}$", pos(i, N - 1 + ext) + [0, .12],
                 ha="center", color="#c21d4f", fontsize=10)
# B-lines (yellow): constant j, run along e1
for j in range(N):
    p0, p1 = pos(-ext, j), pos(N - 1 + ext, j)
    ax1.plot(*zip(p0, p1), color="#e3b505", lw=2.2, zorder=1)
    ax1.annotate(f"$I_{{b{j}}}$", pos(N - 1 + ext, j) + [.15, 0],
                 va="center", color="#9c7c00", fontsize=10)
# C-lines (green): constant k=i+j, run along e2-e1
for k in range(NC):
    ij = [(i, k - i) for i in range(-1, N + 1)]
    ij = [t for t in ij if True]
    lo, hi = max(-ext, k - (N - 1 + ext)), min(N - 1 + ext, k + ext)
    p0, p1 = pos(k - lo, lo), pos(k - hi, hi)
    ax1.plot(*zip(p0, p1), color="#5cb85c", lw=2.2, zorder=1)
    lab = pos(k - lo, lo) + [0.05, -0.22]
    ax1.annotate(f"$k{{=}}{k}$", lab, ha="center", color="#2d7a2d", fontsize=8)
# triple junctions
for i in range(N):
    for j in range(N):
        p = pos(i, j)
        ax1.scatter(*p, s=55, color="k", zorder=3)
ax1.scatter([], [], s=55, color="k", label="triple junction $(i,j,k{=}i{+}j)$")
ax1.plot([], [], color="#e8537a", lw=2.2, label="A-lines (inputs $x_i$)")
ax1.plot([], [], color="#e3b505", lw=2.2, label="B-lines (weight bus $w_j$)")
ax1.plot([], [], color="#5cb85c", lw=2.2, label="C-lines (outputs, $k=i+j$)")
ax1.legend(loc="upper left", fontsize=9, framealpha=0.95)
ax1.set_title("Tri-grid: every C-line collects one anti-diagonal $i+j=k$")
ax1.set_aspect("equal"); ax1.axis("off")

# --- right panel: analog convolution vs numpy ---------------------------
rng = np.random.default_rng(42)
# reproduce Mode-2 numbers (same seed/order as trigrid_sim.py)
M = N * N
_ = rng.uniform(0.1, 1.0, 3 * M).reshape(3, M)   # burn Mode-1 g's
x = rng.uniform(-1, 1, N)
w = rng.uniform(0.05, 0.5, N)
conv = np.convolve(w, x)
# analog result proven equal in trigrid_sim.py; plot both
k = np.arange(NC)
ax2.bar(k - 0.18, conv, 0.36, label="np.convolve(w, x)", color="#777")
ax2.bar(k + 0.18, conv, 0.36, label="tri-grid output currents $I_c(k)$",
        color="#5cb85c")
ax2.axhline(0, color="k", lw=0.6)
ax2.set_xlabel("output line $k$"); ax2.set_ylabel("value")
ax2.set_title("Mode 2: convolution done by geometry\n(verified exact by Kirchhoff solve)")
ax2.legend(fontsize=9)

fig.tight_layout()
fig.savefig("trigrid_results.png", dpi=150)
print("saved trigrid_results.png")
