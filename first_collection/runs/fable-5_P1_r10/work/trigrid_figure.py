"""Figure: tri-grid geometry + the three effective operators it realizes."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

W = np.load("trigrid_W.npy"); H = np.load("trigrid_H.npy"); M = np.load("trigrid_M.npy")
N = W.shape[0]

fig, axs = plt.subplots(1, 4, figsize=(17, 4.2))

# ---- panel 1: geometry ----
ax = axs[0]
e1 = np.array([1.0, 0.0])                 # b-direction
e2 = np.array([0.5, np.sqrt(3) / 2])      # a-direction
pos = lambda i, j: i * e2 + j * e1
n = 5
for i in range(n):   # a-lines (constant i): vary j
    p0, p1 = pos(i, -0.6), pos(i, n - 0.4)
    ax.plot(*zip(p0, p1), color="crimson", lw=2.2, alpha=0.75)
for j in range(n):   # b-lines (constant j): vary i
    p0, p1 = pos(-0.6, j), pos(n - 0.4, j)
    ax.plot(*zip(p0, p1), color="goldenrod", lw=2.2, alpha=0.9)
for k in range(2 * n - 1):  # c-lines (i+j = k)
    i0, i1 = max(0, k - n + 1), min(n - 1, k)
    p0 = pos(i0 - 0.45, k - i0 + 0.45); p1 = pos(i1 + 0.45, k - i1 - 0.45)
    ax.plot(*zip(p0, p1), color="forestgreen", lw=2.2, alpha=0.75)
for i in range(n):
    for j in range(n):
        ax.plot(*pos(i, j), "ko", ms=5)
ax.text(pos(n-1, n-0.2)[0], pos(n-1, n-0.2)[1], r"$a_i$", color="crimson", fontsize=13)
ax.text(pos(n-0.2, 0)[0]+0.2, pos(n-0.2, 0)[1], r"$b_j$", color="goldenrod", fontsize=13)
ax.text(pos(-0.8, 1.1)[0], pos(-0.8, 1.1)[1], r"$c_{k=i+j}$", color="forestgreen", fontsize=13)
ax.set_title("tri-grid: $a_i,\\ b_j,\\ c_{i+j}$ meet at node $(i,j)$")
ax.set_aspect("equal"); ax.axis("off")

# ---- panel 2: Mode 1 operator ----
im = axs[1].imshow(W.T, cmap="viridis")
axs[1].set_title("Mode 1: drive $a$, ground $c$, read $b$\n"
                 r"$W_{ij}=\frac{g^a g^b}{g^a+g^b+g^c}$ (normalized MVM)")
axs[1].set_xlabel("input $i$"); axs[1].set_ylabel("output $j$")
plt.colorbar(im, ax=axs[1], fraction=0.046)

# ---- panel 3: Hankel operator from geometry ----
im = axs[2].imshow(H, cmap="magma")
axs[2].set_title("Mode 2: extra term $H\\,V_c$, $H_{jk}\\neq 0$ iff $k-j\\in[0,N)$\n"
                 "anti-diagonal (Hankel/convolution) support from geometry")
axs[2].set_xlabel("c-line $k$"); axs[2].set_ylabel("output $j$")
plt.colorbar(im, ax=axs[2], fraction=0.046)

# ---- panel 4: floating-c dense operator ----
im = axs[3].imshow(M - W.T, cmap="cividis")
axs[3].set_title("Mode 3: $c$ floating $\\Rightarrow$ $M = W^{T}+\\sum_k h_k p_k^{T}$\n"
                 "dense correction, rank-1 per c-line (implicit solve)")
axs[3].set_xlabel("input $i$"); axs[3].set_ylabel("output $j$")
plt.colorbar(im, ax=axs[3], fraction=0.046)

fig.tight_layout()
fig.savefig("trigrid_modes.png", dpi=150, bbox_inches="tight")
print("saved trigrid_modes.png")
