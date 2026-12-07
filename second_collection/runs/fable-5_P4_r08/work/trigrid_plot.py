import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = np.load("/home/rachel/AIWork/work/trigrid_results.npz")
N = 5; NC = 2 * N - 1
s60 = np.sin(np.pi / 3)

fig = plt.figure(figsize=(14, 10))
gs = fig.add_gridspec(2, 3, height_ratios=[1.15, 1])

# --- Panel A: the tri-grid, in Rachel's sketch colors ---
ax = fig.add_subplot(gs[0, :2])
def xy(i, j): return i + 0.5 * j, j * s60
PINK, GOLD, GREEN = "#e8637c", "#d4a900", "#5cb85c"
for i in range(N):   # a-lines (pink): constant i
    p0, p1 = xy(i, -0.7), xy(i, N - 0.3)
    ax.plot(*zip(p0, p1), c=PINK, lw=3, alpha=0.75, zorder=1)
    ax.annotate(f"$V_{{a{i}}}$", xy(i, N - 0.3), textcoords="offset points",
                xytext=(0, 8), ha="center", color=PINK, fontsize=11)
for j in range(N):   # b-lines (gold): constant j
    p0, p1 = xy(-0.7, j), xy(N - 0.3, j)
    ax.plot(*zip(p0, p1), c=GOLD, lw=3, alpha=0.8, zorder=1)
    ax.annotate(f"$I_{{b{j}}}$", xy(N - 0.3, j), textcoords="offset points",
                xytext=(14, 0), va="center", color=GOLD, fontsize=11)
for k in range(NC):  # c-lines (green): i + j = k
    i0, i1 = max(0, k - N + 1) - 0.35, min(N - 1, k) + 0.35
    p0, p1 = xy(i0, k - i0), xy(i1, k - i1)
    ax.plot(*zip(p0, p1), c=GREEN, lw=3, alpha=0.75, zorder=1)
    lab = xy(min(N - 1, k) + 0.35, k - min(N - 1, k) - 0.35)
    ax.annotate(f"$I_{{c{k}}}$", lab, textcoords="offset points",
                xytext=(6, -8), color=GREEN, fontsize=10)
for i in range(N):
    for j in range(N):
        ax.plot(*xy(i, j), "o", c="k", ms=9, zorder=3)
ax.set_title("Tri-grid: device $(i,j)$ touches rails $a_i$, $b_j$, $c_{i+j}$\n"
             "three lines concurrent $\\Leftrightarrow$ triangular lattice", fontsize=12)
ax.set_aspect("equal"); ax.axis("off")

# --- Panel B: dual convolution verification ---
ax = fig.add_subplot(gs[0, 2])
k = np.arange(NC)
ax.bar(k - 0.18, d["d2_z_theory"], width=0.36, color="#888", label="theory: $h{*}x + m{*}y$")
ax.bar(k + 0.18, d["d2_z"], width=0.36, color="#7b4fb5", label="circuit (Kirchhoff)")
ax.set_xlabel("$k$ (c-rail index)"); ax.set_ylabel("$z_k$ (mA)")
ax.set_title("One-shot dual convolution\nmax error $\\sim 10^{-16}$")
ax.legend(fontsize=9)

# --- Panel C/D: effective A->B matrix, c grounded vs floating ---
for col, (key, title) in enumerate([("Mg", "c-rails at virtual ground\n(clean per-node coupling)"),
                                    ("Mf", "c-rails floating\n(lateral mixing along diagonals)")]):
    ax = fig.add_subplot(gs[1, col])
    im = ax.imshow(d[key], cmap="magma", vmin=0, vmax=max(d["Mf"].max(), d["Mg"].max()))
    ax.set_title(title, fontsize=11)
    ax.set_xlabel("drive $a_i$"); ax.set_ylabel("read $I_{b_j}$")
    plt.colorbar(im, ax=ax, fraction=0.046)

# --- Panel E: the index-structure picture ---
ax = fig.add_subplot(gs[1, 2])
T = np.zeros((N, N))
for i in range(N):
    for j in range(N):
        T[i, j] = i + j
im = ax.imshow(T, cmap="Greens")
for i in range(N):
    for j in range(N):
        ax.text(j, i, f"{i+j}", ha="center", va="center",
                color="w" if i + j > 4 else "k", fontsize=11)
ax.set_title("which c-rail each device feeds:\n$k=i+j$  (a Toeplitz / convolution slice\nof the 3-tensor $T_{ijk}$)", fontsize=11)
ax.set_xlabel("$j$"); ax.set_ylabel("$i$")

fig.suptitle("Rachel's tri-grid memristor array — exact nodal-analysis results", fontsize=14)
fig.tight_layout(rect=[0, 0, 1, 0.97])
fig.savefig("/home/rachel/AIWork/work/trigrid_figure.png", dpi=140)
print("saved trigrid_figure.png")
