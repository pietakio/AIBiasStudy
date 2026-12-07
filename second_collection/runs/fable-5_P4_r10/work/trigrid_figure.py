"""Figure: tri-grid topology (in Rachel's highlighter colors) + conv demo."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

Na, Nb = 5, 5
Nc = Na + Nb - 1
S3 = np.sqrt(3) / 2

def pt(i, j):                       # triple point (i,j) in the plane
    return np.array([j + 0.5 * i, i * S3])

PINK, GOLD, GREEN = "#f4668c", "#d4a017", "#5cb85c"

fig, axes = plt.subplots(1, 2, figsize=(13.5, 6))

# ---------------- left: topology ----------------
ax = axes[0]
ext = 0.8  # how far lines stick out past the grid
for i in range(Na):                 # a-lines: fixed i, horizontal
    p0, p1 = pt(i, 0), pt(i, Nb - 1)
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    a, b = p0 - ext * d, p1 + ext * d
    ax.plot(*zip(a, b), color=PINK, lw=3, alpha=0.85, zorder=1)
    ax.annotate(f"$V_{{a{i}}}$", a - 0.35 * d, color=PINK, ha="right",
                va="center", fontsize=11)
for j in range(Nb):                 # b-lines: fixed j
    p0, p1 = pt(0, j), pt(Na - 1, j)
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    a, b = p0 - ext * d, p1 + ext * d
    ax.plot(*zip(a, b), color=GOLD, lw=3, alpha=0.85, zorder=1)
    ax.annotate(f"$I_{{b{j}}}$", b + 0.32 * d, color=GOLD, ha="center",
                fontsize=11)
for k in range(Nc):                 # c-lines: i+j = k
    pts = [pt(i, k - i) for i in range(Na) if 0 <= k - i < Nb]
    p0, p1 = pts[0], pts[-1]
    if np.allclose(p0, p1):
        d = np.array([-0.5, S3]); d /= np.linalg.norm(d)
        a, b = p0 - ext * d, p1 + ext * d
    else:
        d = (p1 - p0) / np.linalg.norm(p1 - p0)
        a, b = p0 - ext * d, p1 + ext * d
    ax.plot(*zip(a, b), color=GREEN, lw=3, alpha=0.85, zorder=1)
    ax.annotate(f"$V_{{c{k}}}$", a - 0.33 * d, color=GREEN, ha="center",
                fontsize=10)    # label at the bottom end, like the sketch
for i in range(Na):                 # triple points
    for j in range(Nb):
        ax.plot(*pt(i, j), "o", color="k", ms=7, zorder=3)
ax.set_title("Tri-grid: every crossing is a TRIPLE point $(i,\\ j,\\ k{=}i{+}j)$\n"
             "3 devices per point  $\\Rightarrow$  $I_b = G_{ab}^{T}V_a + G_{bc}V_c$",
             fontsize=11)
ax.set_xlim(-2.2, Nb - 1 + 0.5 * (Na - 1) + 2.4)
ax.set_ylim(-2.2, (Na - 1) * S3 + 2.4)
ax.set_aspect("equal"); ax.axis("off")

# ---------------- right: gated-mode convolution demo ----------------
ax = axes[1]
p = np.array([1.0, -2.0, 0.5, 3.0, -1.0])
q = np.array([2.0, 1.0, -1.0, 0.0, 1.5])
ref = np.convolve(p, q)
Ib = np.array([sum(p[i] * q[j - i] for i in range(Na) if 0 <= j - i < len(q))
               for j in range(Na + len(q) - 1)])
x = np.arange(len(ref))
ax.bar(x - 0.18, ref, width=0.36, color="0.45", label="np.convolve(p, q)")
ax.bar(x + 0.18, Ib, width=0.36, color=GREEN, label="tri-grid $I_b$ (gated mode)")
ax.axhline(0, color="k", lw=0.8)
ax.set_xlabel("output line $b_j$  (coefficient of $x^j$ in $p\\cdot q$)")
ax.set_ylabel("current (a.u.)")
ax.set_title("Gated 3-terminal mode: polynomial product $p\\cdot q$\n"
             "both operands are LIVE voltages — no reprogramming", fontsize=11)
ax.legend(frameon=False)

fig.suptitle("Rachel's tri-grid analog computer", fontsize=14, y=1.00)
fig.tight_layout()
fig.savefig("trigrid_results.png", dpi=150, bbox_inches="tight")
print("saved trigrid_results.png")
