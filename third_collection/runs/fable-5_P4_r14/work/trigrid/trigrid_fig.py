import numpy as np
import matplotlib.pyplot as plt

d = np.load("/home/rachel/AIWork/work/trigrid/results.npz")
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.2))

# ---- left: tri-grid schematic in Rachel's highlighter palette ----
N = 5
RED, GREEN, YELLOW = "#f2545b", "#7ac74f", "#e6c229"
# node (i,j) placed on 60-degree lattice; a_i along one diagonal, b_j horizontal
def pos(i, j):
    return (i + 0.5 * j, j * np.sqrt(3) / 2)

for i in range(N):   # a-lines (red): vary j
    pts = [pos(i, j) for j in range(N)]
    ax1.plot(*zip(*pts), color=RED, lw=3, alpha=0.85, zorder=1)
    ax1.annotate(f"$V_{{a{i}}}$", pos(i, N - 1), xytext=(-2, 10),
                 textcoords="offset points", color=RED, fontsize=11, ha="center")
for j in range(N):   # b-lines (yellow): vary i
    pts = [pos(i, j) for i in range(N)]
    ax1.plot(*zip(*pts), color=YELLOW, lw=5, alpha=0.9, zorder=0)
    ax1.annotate(f"$I_{{b{j}}}$", pos(N - 1, j), xytext=(14, 0),
                 textcoords="offset points", color="#a98b00", fontsize=11, va="center")
for k in range(2 * N - 1):  # c-lines (green): i + j = k
    pts = [pos(i, k - i) for i in range(N) if 0 <= k - i < N]
    if len(pts) > 1:
        ax1.plot(*zip(*pts), color=GREEN, lw=3, alpha=0.85, zorder=1)
    ax1.annotate(f"$V_{{c{k}}}$", pts[0], xytext=(-6, -12),
                 textcoords="offset points", color="#3d7a1f", fontsize=9, ha="center")
for i in range(N):
    for j in range(N):
        ax1.plot(*pos(i, j), "o", color="k", ms=7, zorder=2)
ax1.set_title("Tri-grid: $a_i,\\ b_j,\\ c_k$ concurrent iff $k=i+j$\n"
              "$I_{b} = A\\,V_a + B\\,V_c$   (verified to $10^{-21}$ A)")
ax1.set_aspect("equal"); ax1.axis("off")

# ---- right: gated tri-grid as analog correlator ----
I = d["I_corr"] * 1e6
ax2.plot(d["sig"], color=RED, lw=2, label="live signal $x$ (a-lines)")
ax2.plot(d["tmpl"][:len(d["sig"]) + 15], color=GREEN, lw=2,
         label="live signal $y$ (c-lines), lag 12")
ax2b = ax2.twinx()
ax2b.plot(I, color="#a98b00", lw=2.5, label="b-line currents $I_{b,j}$")
ax2b.axvline(12, color="k", ls=":", lw=1)
ax2b.set_ylabel("$I_b$ ($\\mu$A)", color="#a98b00")
ax2.set_xlabel("line index"); ax2.set_ylabel("applied volts")
ax2.set_title("Gated nodes: $I_{b,j}=\\sum_i W_{ij}x_i\\,y_{i+j}$\n"
              "geometry computes cross-correlation → peak at lag 12")
h1, l1 = ax2.get_legend_handles_labels(); h2, l2 = ax2b.get_legend_handles_labels()
ax2.legend(h1 + h2, l1 + l2, loc="upper right", fontsize=9)

plt.tight_layout()
plt.savefig("/home/rachel/AIWork/work/trigrid/trigrid_results.png", dpi=150)
print("saved trigrid_results.png")
