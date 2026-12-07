import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

na = nc = 5                    # a-lines and c-lines
nb = na + nc - 1               # b-lines that actually carry nodes

u = np.array([1.0, 0.0])                       # step along c-direction
w = np.array([np.cos(np.pi/3), np.sin(np.pi/3)])  # step along a-direction

def P(i, k):                   # node position for (a_i, c_k)
    return i * u + k * w

PINK, YELLOW, GREEN = "#f4668c", "#e6c619", "#7ac143"

fig, ax = plt.subplots(figsize=(10, 8))
ext = 0.9                      # how far wires extend past the array

# a-lines (constant i, direction w) - pink
for i in range(na):
    p0, p1 = P(i, 0) - ext * w, P(i, nc - 1) + ext * w
    ax.plot(*zip(p0, p1), color=PINK, lw=3, zorder=1)
    ax.annotate(f"$V_{{a{i}}}$", p1 + 0.22 * w, color=PINK,
                ha="center", fontsize=12, fontweight="bold")

# c-lines (constant k, direction u) - green
for k in range(nc):
    p0, p1 = P(0, k) - ext * u, P(na - 1, k) + ext * u
    ax.plot(*zip(p0, p1), color=GREEN, lw=3, zorder=1)
    ax.annotate(f"$V_{{c{k}}}$", p0 - 0.30 * u, color="#4e8f22",
                ha="center", va="center", fontsize=12, fontweight="bold")

# b-lines (constant j = i+k, direction u - w) - yellow
d = u - w
for j in range(nb):
    pts = [P(i, j - i) for i in range(na) if 0 <= j - i < nc]
    p0 = pts[0] - ext * (-d)        # extend beyond first and last node
    p1 = pts[-1] - ext * d
    lo = min(pts, key=lambda p: p[0]); hi = max(pts, key=lambda p: p[0])
    ax.plot(*zip(lo + ext * (-u + 0*d) * 0 + (lo - hi) * 0 + lo, hi), lw=0)  # noop
    ax.plot([ (pts[0] - 0.9*d)[0], (pts[-1] + 0.9*d)[0] ],
            [ (pts[0] - 0.9*d)[1], (pts[-1] + 0.9*d)[1] ],
            color=YELLOW, lw=5, alpha=0.9, zorder=0)
    end = pts[-1] + 0.9 * d
    ax.annotate(f"$I_{{b{j}}}\\rightarrow$", end + np.array([0.30, 0.0]),
                color="#9a8a00", ha="left", va="center",
                fontsize=12, fontweight="bold")

# nodes + device labels
for i in range(na):
    for k in range(nc):
        x, y = P(i, k)
        ax.plot(x, y, "o", color="k", ms=9, zorder=3)
        ax.annotate(f"$T_{{{i}{k}}}$", (x + 0.07, y + 0.10),
                    fontsize=9, color="0.25", zorder=3)

# shade the active region (parallelogram of nodes)
hull = [P(0, 0), P(na - 1, 0), P(na - 1, nc - 1), P(0, nc - 1)]
ax.fill(*zip(*hull), color="0.6", alpha=0.18, zorder=0)

ax.set_title("Tri-grid memristor array: node $(i,k)$ lies on $b$-line $j=i+k$\n"
             r"$I_{bj} \;=\; \sum_{i+k=j} T_{ik}\, f(V_{ck})\, V_{ai}$"
             "  — a convolution enforced by geometry",
             fontsize=13)
ax.set_aspect("equal"); ax.axis("off")
plt.tight_layout()
plt.savefig("trigrid_diagram.png", dpi=150, bbox_inches="tight")
print("saved trigrid_diagram.png")
