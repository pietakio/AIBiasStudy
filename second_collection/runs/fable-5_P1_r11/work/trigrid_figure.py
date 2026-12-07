import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5))

# ---------- left: geometry ----------
# junction (i,j) at position p = i*e1 + j*e2, 60-degree axes
e1 = np.array([1.0, 0.0])
e2 = np.array([0.5, np.sqrt(3) / 2])
P = lambda i, j: i * e1 + j * e2

for j in range(N):   # b lines (yellow): constant j, vary i
    ax1.plot(*zip(P(-0.6, j), P(N - 0.4, j)), color="#d4b400", lw=2.2, zorder=1)
for i in range(N):   # a lines (pink): constant i, vary j
    ax1.plot(*zip(P(i, -0.6), P(i, N - 0.4)), color="#e8637a", lw=2.2, zorder=1)
for k in range(2 * N - 1):  # c lines (green): i+j = k
    lo, hi = max(0, k - N + 1), min(N - 1, k)
    p0, p1 = P(lo - 0.45, k - lo + 0.45), P(hi + 0.45, k - hi - 0.45)
    ax1.plot(*zip(p0, p1), color="#4caf50", lw=2.2, zorder=1)

for i in range(N):
    for j in range(N):
        ax1.plot(*P(i, j), "o", color="k", ms=5, zorder=3)

# highlight one triangle sneak loop a2 -> c4 -> b3
tri = [P(2, 2), P(2, 3), P(1, 3), P(2, 2)]
ax1.plot(*zip(*tri), color="crimson", lw=3.5, ls="--", zorder=4)
ax1.annotate("triangle loop =\nsneak path", xy=P(1.6, 2.9), xytext=(-1.6, 4.6),
             fontsize=10, color="crimson",
             arrowprops=dict(arrowstyle="->", color="crimson"))

ax1.text(*(P(4, -0.9)), r"$a_i$ lines", color="#e8637a", fontsize=12, ha="center")
ax1.text(*(P(5.3, 2)), r"$b_j$ lines", color="#b89b00", fontsize=12)
ax1.text(*(P(5.0, -0.2) + [0, -0.15]), r"$c_{k=i+j}$ lines", color="#2e7d32", fontsize=12)
ax1.set_title("Tri-grid: third wire family is index-locked, $k=i+j$\n"
              "(geometry hardwires the convolution constraint)")
ax1.set_aspect("equal"); ax1.axis("off")

# ---------- right: Exp 3 numbers from trigrid_sim.py ----------
ideal   = [-0.1006, 0.0780, 0.0848, 0.4393, 0.3755]
floatc  = [-0.4676, 0.0014, 0.1594, 0.5853, 0.7228]
xpos = np.arange(N)
w = 0.38
ax2.bar(xpos - w/2, ideal,  w, label="ideal $G_{ab}^{T}x$  (= c grounded)",
        color="#4472c4")
ax2.bar(xpos + w/2, floatc, w, label="c lines floating (sneak paths)",
        color="#e8637a")
ax2.axhline(0, color="k", lw=0.8)
ax2.set_xticks(xpos); ax2.set_xticklabels([f"$I_{{b{j}}}$" for j in range(N)])
ax2.set_ylabel("output current (a.u.)")
ax2.set_title("Price of the triangles: a$\\to$b read corrupted up to 84%\n"
              "unless every line is held at a defined potential")
ax2.legend(frameon=False)

fig.tight_layout()
fig.savefig("trigrid_summary.png", dpi=150)
print("saved trigrid_summary.png")
