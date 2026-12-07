"""Figure: tri-grid geometry + the four operating modes, colors per Rachel's sketch."""
import numpy as np
import matplotlib.pyplot as plt

N = 5
u = np.array([1.0, 0.0])                       # along b-lines (horizontal)
v = np.array([np.cos(np.pi/3), np.sin(np.pi/3)])  # along a-lines

def P(i, j):  # node position
    return i * u + j * v

PINK, YELL, GREEN = "#e8637f", "#d9b800", "#5aa14e"

fig, axes = plt.subplots(1, 4, figsize=(19, 5.2))

def grid(ax, roles, title, note):
    ext = 0.8
    w = u - v
    for i in range(N):  # pink a-lines
        ax.plot(*zip(P(i, 0) - ext * v, P(i, N - 1) + ext * v), color=PINK, lw=2.4, zorder=1)
    for j in range(N):  # yellow b-lines
        ax.plot(*zip(P(0, j) - ext * u, P(N - 1, j) + ext * u), color=YELL, lw=2.4, zorder=1)
    for k in range(2 * N - 1):  # green c-lines
        pts = [P(i, k - i) for i in range(N) if 0 <= k - i < N]
        lo = pts[0] - ext * w
        hi = pts[-1] + ext * w
        ax.plot(*zip(lo, hi), color=GREEN, lw=2.4, zorder=1)
    for i in range(N):
        for j in range(N):
            ax.plot(*P(i, j), "ko", ms=5.5, zorder=3)
    # role labels at the family ports, kept clear of the lattice
    ra, rb, rc = roles
    ax.text(*(P(2, N - 1) + 1.3 * v + np.array([0, 0.55])), f"A (pink): {ra}",
            color=PINK, ha="center", fontsize=11.5, fontweight="bold")
    ax.text(*(P(N - 1, 2) + np.array([1.5, 0])), f"B (yellow):\n{rb}",
            color="#a08800", ha="left", va="center", fontsize=11.5, fontweight="bold")
    ax.text(*(P(0, 0) + np.array([-0.4, -1.5])), f"C (green): {rc}",
            color=GREEN, ha="center", fontsize=11.5, fontweight="bold")
    ax.set_title(title, fontsize=13, fontweight="bold", pad=6)
    ax.text(0.5, -0.02, note, transform=ax.transAxes, ha="center", fontsize=10.5)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-2.6, 10.6); ax.set_ylim(-2.4, 6.6)

grid(axes[0], ("drive x", "read W1ᵀx", "read W2 x"),
     "Mode 1: fan-out", "one input, two matrices, simultaneously")
grid(axes[1], ("drive x", "drive y", "read W1x + W2y"),
     "Mode 2: fusion", "the RNN primitive Wx + Uh in one shot")
grid(axes[2], ("drive x", "read W_eff x", "FLOATING"),
     "Mode 3: floating relay", r"$W_{eff}=W_{skip}+W_2D^{-1}W_1$ — passive matrix product")
grid(axes[3], ("drive x", "gate with z", "read x⊛z"),
     "Mode 4: bilinear / convolution", r"$I_{c,k}=\sum_{i+j=k} T_{ij}\,x_i z_j$ = analog convolution")

fig.suptitle("Tri-grid analog computing — operating modes (colors as in Rachel's sketch)",
             fontsize=14.5, y=0.99)
fig.tight_layout(rect=[0, 0, 1, 0.97])
fig.savefig("trigrid_modes.png", dpi=150, bbox_inches="tight")
print("saved trigrid_modes.png")
