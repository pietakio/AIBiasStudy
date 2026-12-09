import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
N, off = 5, 2
ea = np.array([1.0, 0.0]); eb = np.array([-0.5, np.sqrt(3) / 2])   # R_ij = i*ea + j*eb
P = lambda i, j: i * ea + j * eb
fig, ax = plt.subplots(figsize=(8, 7))
ext = 1.6
for i in range(N):   # a_i: fixed i, runs along eb
    p, q = P(i, -ext), P(i, N - 1 + ext); ax.plot(*zip(p, q), color="#e8556b", lw=2.5, zorder=1)
    ax.text(*(q + [-0.1, 0.15]), f"$a_{i}$", color="#c0304a", fontsize=13, ha="center")
for j in range(N):   # b_j: fixed j, runs along ea
    p, q = P(-ext, j), P(N - 1 + ext, j); ax.plot(*zip(p, q), color="#e0b800", lw=2.5, zorder=1)
    ax.text(*(q + [0.25, -0.05]), f"$b_{j}$", color="#a08400", fontsize=13)
for k in range(N):   # c_k: i - j = k - off, runs along ea+eb
    pts = [P(i, i - (k - off)) for i in (-ext, N - 1 + ext)]
    pts = [P(t + max(0, k - off), t + max(0, off - k)) for t in (-ext, N - 1 - abs(k - off) + ext)]
    ax.plot(*zip(*pts), color="#49b84f", lw=2.5, zorder=1)
    ax.text(*(pts[0] + [-0.15, -0.3]), f"$c_{k}$", color="#2c8a33", fontsize=13, ha="center")
for i in range(N):
    for j in range(N):
        k = i - j + off; x, y = P(i, j)
        if 0 <= k < N:
            ax.scatter(x, y, s=330, color="white", edgecolor="k", zorder=3)
            ax.text(x, y, f"{i}{j}{k}", ha="center", va="center", fontsize=8, zorder=4)
        else:
            ax.scatter(x, y, s=60, color="0.6", zorder=3)
ax.set_title("Tri-grid from the sketch: triple point label = (i j k),  k = i − j + 2\n"
             "19 triple points (white), 6 a–b-only crossings (grey)", fontsize=11)
ax.set_aspect("equal"); ax.axis("off"); plt.tight_layout(); plt.savefig("trigrid_geometry.png", dpi=130)
