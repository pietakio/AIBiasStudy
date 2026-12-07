"""Clean rendering of the tri-grid with (i,j,k) indexing, plus node-cell options."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N, S = 5, 6
nodes = [(i, j, k) for i in range(N) for j in range(N) for k in range(N)
         if i + j + k == S]
u = np.array([1.0, 0.0]); v = np.array([0.5, np.sqrt(3) / 2])
pos = {n: n[0] * u + n[2] * v for n in nodes}

cA, cB, cC = "#e35d6a", "#c9a227", "#4a9e4a"   # pink/red, gold, green

fig, (ax, ax2) = plt.subplots(1, 2, figsize=(13.5, 7),
                              gridspec_kw={"width_ratios": [2.1, 1]})

def draw_line(ax, pts, color, lab0, lab1=None, lw=2.2):
    pts = np.array(pts)
    d = pts[-1] - pts[0]
    d = d / np.linalg.norm(d)
    p0, p1 = pts[0] - 0.45 * d, pts[-1] + 0.45 * d
    ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color=color, lw=lw, zorder=1)
    ax.annotate(lab0, p0 - 0.22 * d, ha="center", va="center",
                color=color, fontsize=11, fontweight="bold")
    if lab1:
        ax.annotate(lab1, p1 + 0.25 * d, ha="center", va="center",
                    color=color, fontsize=10)

for i in range(N):   # A-lines: direction v
    pts = sorted([pos[n] for n in nodes if n[0] == i], key=lambda p: p[1])
    draw_line(ax, pts, cA, rf"$a_{i}$", r"$V_{a%d}$" % i)
for j in range(N):   # B-lines: direction v-u
    pts = sorted([pos[n] for n in nodes if n[1] == j], key=lambda p: p[0])
    draw_line(ax, pts, cB, rf"$b_{j}$", r"$I_{b%d}$" % j)
for k in range(N):   # C-lines: direction u
    pts = sorted([pos[n] for n in nodes if n[2] == k], key=lambda p: p[0])
    draw_line(ax, pts, cC, rf"$c_{k}$", r"$V_{c%d}$" % k)

for n in nodes:
    ax.plot(*pos[n], "o", color="k", ms=9, zorder=3)
n0 = (2, 1, 3)
ax.annotate(r"node $(i,j,k)=(2,1,3)$" + "\n" + r"$i+j+k=6$",
            pos[n0] + np.array([0.15, 0.3]), fontsize=11,
            bbox=dict(fc="white", ec="0.6", boxstyle="round"))
ax.set_title(f"Tri-grid, $N={N}$ lines/family — hexagonal array, "
             f"{len(nodes)} triple-nodes\nlines $a_i,b_j,c_k$ concurrent iff $i+j+k=S=6$",
             fontsize=12)
ax.set_aspect("equal"); ax.axis("off")

# right panel: delta vs star cell
ax2.set_aspect("equal"); ax2.axis("off")
ang = np.deg2rad([90, 210, 330])
for yoff, name in [(1.3, "delta cell"), (-1.3, "star cell")]:
    ctr = np.array([0.0, yoff])
    tips = [ctr + 0.9 * np.array([np.cos(a), np.sin(a)]) for a in ang]
    for tip, col, lab in zip(tips, [cA, cB, cC], ["$a_i$", "$b_j$", "$c_k$"]):
        ax2.plot(*zip(ctr + 0.0, tip), lw=0)  # placeholder
        ax2.annotate(lab, tip + 0.22 * (tip - ctr), ha="center", va="center",
                     color=col, fontsize=11, fontweight="bold")
        ax2.plot(*tip, "o", color=col, ms=10)
    if name == "delta cell":
        pairs = [(0, 1, r"$G_{ab}$"), (1, 2, r"$G_{bc}$"), (2, 0, r"$G_{ca}$")]
        for p, q, lab in pairs:
            ax2.plot([tips[p][0], tips[q][0]], [tips[p][1], tips[q][1]],
                     "k-", lw=2)
            m = 0.5 * (tips[p] + tips[q])
            ax2.annotate(lab, m + 0.3 * (m - ctr) / np.linalg.norm(m - ctr),
                         ha="center", fontsize=10)
    else:
        for tip, lab in zip(tips, [r"$g_a$", r"$g_b$", r"$g_c$"]):
            ax2.plot([ctr[0], tip[0]], [ctr[1], tip[1]], "k-", lw=2)
            m = 0.55 * tip + 0.45 * ctr
            ax2.annotate(lab, m + np.array([0.18, 0.0]), fontsize=10)
        ax2.plot(*ctr, "s", color="0.3", ms=7)
    ax2.annotate(name, ctr + np.array([0, -1.15]), ha="center", fontsize=12)
ax2.set_xlim(-1.9, 1.9); ax2.set_ylim(-2.9, 2.9)
ax2.set_title("two realizations of a triple-node", fontsize=12)

fig.tight_layout()
fig.savefig("trigrid_figure.png", dpi=160)
print("saved trigrid_figure.png")
