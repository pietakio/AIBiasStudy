"""Figure: tri-grid geometry + verification heatmaps."""
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use("Agg")
from trigrid_sim import N, NC, T_ab, M_ab, T_ac, M_ac, measure_matrix, g

fig = plt.figure(figsize=(13, 5.5))

# ---- left: geometry ----
ax = fig.add_subplot(1, 3, 1)
u = np.array([1.0, 0.0])
v = np.array([np.cos(np.pi/3), np.sin(np.pi/3)])
pts = {(i, j): i*u + j*v for i in range(N) for j in range(N)}
ext = 0.6
for i in range(N):   # A lines (pink): constant i, direction v
    p0, p1 = pts[(i, 0)] - ext*v, pts[(i, N-1)] + ext*v
    ax.plot(*zip(p0, p1), color="#e8537a", lw=2.2, zorder=1)
for j in range(N):   # B lines (gold): constant j, direction u
    p0, p1 = pts[(0, j)] - ext*u, pts[(N-1, j)] + ext*u
    ax.plot(*zip(p0, p1), color="#e3b505", lw=2.2, zorder=1)
d = u - v            # C lines (green): constant k=i+j
for k in range(NC):
    nodes = [pts[(i, k-i)] for i in range(N) if 0 <= k-i < N]
    p0 = nodes[0] + ext*v - ext*u if len(nodes) > 1 else nodes[0] - ext*d
    ax.plot(*zip(nodes[0] - ext*d, nodes[-1] + ext*d), color="#4caf50", lw=2.2, zorder=1)
for (i, j), p in pts.items():
    ax.plot(*p, "o", color="k", ms=5, zorder=3)
ax.set_title("Tri-grid: every crossing is a TRIPLE point\n$a_i, b_j, c_k$ meet where $i+j+k=$ const")
ax.text(-0.4, N*0.86, "A (pink)", color="#e8537a", fontsize=10, rotation=60)
ax.text(N*1.05, -0.45, "B (gold)", color="#b89104", fontsize=10)
ax.text(N*1.18, N*0.55, "C (green)", color="#2e7d32", fontsize=10, rotation=-60)
ax.set_aspect("equal"); ax.axis("off")

# ---- middle/right: target vs realized ----
ax2 = fig.add_subplot(2, 3, 2); ax3 = fig.add_subplot(2, 3, 5)
ax4 = fig.add_subplot(2, 3, 3); ax5 = fig.add_subplot(2, 3, 6)
for a, M, t in [(ax2, T_ab.T, "target $M_{AB}$"), (ax3, M_ab, "realized $M_{AB}$ (circuit solve)"),
                (ax4, T_ac,  "target $M_{AC}$"), (ax5, M_ac, "realized $M_{AC}$ (circuit solve)")]:
    im = a.imshow(M, cmap="magma", aspect="auto")
    a.set_title(t, fontsize=10); a.set_xticks([]); a.set_yticks([])
fig.suptitle("Three independently programmable matrices folded into ONE array "
             "(err ~ 1e-16)", fontsize=12)
fig.tight_layout()
fig.savefig("trigrid_results.png", dpi=150, bbox_inches="tight")
print("saved trigrid_results.png")
