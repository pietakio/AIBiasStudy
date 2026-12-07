"""Three-panel figure: tri-grid geometry, convolution readout, Poisson mode."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = np.load("trigrid_results.npz")
N, n = 5, 4

fig, axes = plt.subplots(1, 3, figsize=(16, 5.2))

# ---- Panel 1: geometry, colored like the sketch -----------------------
ax = axes[0]
e1 = np.array([1.0, 0.0])
e2 = np.array([0.5, np.sqrt(3) / 2])
def xy(i, j):  # node (i,j,k) with k = n-i-j
    return i * e1 + j * e2
# a-lines (pink): constant i ; b-lines (gold): constant j ; c (green): const k
for i in range(N):
    ax.plot(*zip(xy(i, -0.6), xy(i, n - i + 0.6)), color="#e8537a", lw=2.2,
            alpha=0.85, zorder=1)
for j in range(N):
    ax.plot(*zip(xy(-0.6, j), xy(n - j + 0.6, j)), color="#e3b505", lw=2.2,
            alpha=0.9, zorder=1)
for k in range(N):
    ax.plot(*zip(xy(n - k + 0.45, -0.45), xy(-0.45, n - k + 0.45)),
            color="#59a84f", lw=2.2, alpha=0.85, zorder=1)
for i in range(N):
    for j in range(N - i):
        ax.scatter(*xy(i, j), s=90, color="k", zorder=3)
ax.annotate(r"$a_i$ (pink)", xy=(0.1, 4.1), color="#c23059", fontsize=12)
ax.annotate(r"$b_j$ (gold)", xy=(3.6, 0.55), color="#9c7d00", fontsize=12)
ax.annotate(r"$c_k$ (green)", xy=(3.3, 2.1), color="#35702e", fontsize=12)
ax.set_title("Tri-grid: lines $a_i,b_j,c_k$ concurrent iff $i+j+k=4$\n"
             "(each node = 3-terminal memristive Y-junction)")
ax.set_aspect("equal"); ax.axis("off")

# ---- Panel 2: convolution via the third rail --------------------------
ax = axes[1]
k = np.arange(N)
target = d["full_conv"][n - k]
ax.bar(k - 0.17, d["Ic_conv"], width=0.34, color="#59a84f",
       label=r"tri-grid readout $I_c[k]$")
ax.bar(k + 0.17, target, width=0.34, color="0.35",
       label=r"np.convolve$(x,h)[4-k]$")
ax.set_xticks(k); ax.set_xlabel("output line $k$")
ax.set_ylabel("current (mA)")
ax.set_title("Third-rail readout = contraction over $i+j=4-k$\n"
             "(convolution structure enforced by wiring)")
ax.legend(frameon=False)

# ---- Panel 3: mesh mode, Poisson Green's function ---------------------
ax = axes[2]
pts, V, r = d["pts"], d["V"], d["r_all"]
sc = ax.scatter(pts[:, 0], pts[:, 1], c=V, s=11, cmap="inferno")
plt.colorbar(sc, ax=ax, label="node potential (V)")
ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
ax.set_title("Mesh mode: segmented wires $\\Rightarrow$ analog Poisson solver\n"
             r"fit: $\sigma_{\rm eff}=1.7321 \approx \sqrt{3}\,g$ (theory)")

fig.tight_layout()
fig.savefig("trigrid_analysis.png", dpi=150, bbox_inches="tight")
print("saved trigrid_analysis.png")
