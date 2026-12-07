"""Figure: the two readings of Rachel's tri-grid."""
import numpy as np
import matplotlib.pyplot as plt

PINK, YELLOW, GREEN = "#f4597b", "#e6c229", "#5cb85c"
fig, axes = plt.subplots(1, 2, figsize=(13, 6.2))

s3 = np.sqrt(3)
# direction vectors: b horizontal, a at -60 deg from vertical-ish, c the other
da = np.array([0.5, -s3 / 2])   # a-lines run "down-right" (pink)
db = np.array([1.0, 0.0])       # b-lines horizontal (yellow)
dc = np.array([0.5, s3 / 2])    # c-lines run "up-right" (green)

def draw_family(ax, origin0, step, d, n, color, lw, L=6.0, dash=None):
    for t in range(n):
        o = origin0 + t * step
        p0, p1 = o - L * d, o + L * d
        ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color=color, lw=lw,
                solid_capstyle="round", dashes=dash if dash else (None, None),
                zorder=1)

# ---------- Panel 1: concurrent (triple points) ----------
ax = axes[0]
nL = 5
# triangular lattice: b-lines stacked vertically, a and c through lattice pts
draw_family(ax, np.array([0.0, 0.0]), np.array([0.0, s3 / 2]), db, nL, YELLOW, 3)
draw_family(ax, np.array([0.0, 0.0]), np.array([1.0, 0.0]), da, nL, PINK, 3)
draw_family(ax, np.array([0.0, 0.0]), np.array([1.0, 0.0]), dc, nL, GREEN, 3)
# triple points: intersections of b-line j (y = j*s3/2) with a-line i and c-line k
pts = []
for i in range(nL):
    for j in range(nL):
        if i + j > nL - 1:
            continue  # the a-line through this b/c crossing is off-grid
        # c-line i and b-line j cross here; a-line (i+j) also passes through
        x = i + 0.5 * j
        y = j * s3 / 2
        pts.append((x, y))
pts = np.array(pts)
ax.scatter(pts[:, 0], pts[:, 1], s=55, c="k", zorder=3)
ax.set_title("Concurrent tri-grid: triple points\n"
             r"$a_i, b_j, c_k$ meet  $\Leftrightarrow$  $i+j+k=$ const"
             "\n+ gated cells  →  one-shot CONVOLUTION", fontsize=11)
ax.text(5.6, 1.0, "read\nΣ u·v\nalong\neach line", fontsize=9, color="0.3")

# ---------- Panel 2: offset (pairwise only) ----------
ax = axes[1]
eps_a = np.array([0.33, 0.0])
eps_c = np.array([0.15, 0.0])
draw_family(ax, np.array([0.0, 0.0]), np.array([0.0, s3 / 2]), db, nL, YELLOW, 3)
draw_family(ax, eps_a, np.array([1.0, 0.0]), da, nL, PINK, 3)
draw_family(ax, eps_c, np.array([1.0, 0.0]), dc, nL, GREEN, 3)
ax.set_title("Offset tri-grid: pairwise crossings only\n"
             "three interleaved crossbars sharing wires\n"
             r"ring of matrices: $G_{AB},\; G_{BC},\; G_{CA}$", fontsize=11)

for ax in axes:
    ax.set_xlim(-2.2, 7.2)
    ax.set_ylim(-1.4, 4.9)
    ax.set_aspect("equal")
    ax.axis("off")

# legend
import matplotlib.lines as mlines
h = [mlines.Line2D([], [], color=PINK, lw=3, label="a-lines (inputs $u$)"),
     mlines.Line2D([], [], color=YELLOW, lw=3, label="b-lines (outputs $I_b$)"),
     mlines.Line2D([], [], color=GREEN, lw=3, label="c-lines (inputs/outputs)")]
fig.legend(handles=h, loc="lower center", ncol=3, frameon=False, fontsize=10)
fig.suptitle("Two readings of the triangular memristor grid", fontsize=13, y=0.98)
plt.tight_layout(rect=[0, 0.05, 1, 0.96])
plt.savefig("trigrid.png", dpi=160, bbox_inches="tight")
print("saved trigrid.png")
