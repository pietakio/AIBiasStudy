import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N, m = 5, 2
cols = ["#1b9e77", "#d95f02", "#7570b3", "#e7298a", "#66a61e"]
fig, ax = plt.subplots(1, 2, figsize=(13, 6))

# left: lattice in the orientation of the drawing
ea, eb = np.array([1.0, 0.0]), np.array([-0.5, np.sqrt(3) / 2])   # step along i (a index), along j (b index)
P = lambda i, j: i * ea + j * eb
for i in range(N):   # a wires: fixed i, run along j
    p, q = P(i, -1.2), P(i, N + 0.2); ax[0].plot(*zip(p, q), color="#d62728", lw=2, alpha=.55)
    ax[0].text(*P(i, N + 0.45), f"a{i}", color="#d62728", ha="center", fontsize=11)
for j in range(N):   # b wires: fixed j, run along i
    p, q = P(-1.2, j), P(N + 0.2, j); ax[0].plot(*zip(p, q), color="#c9a800", lw=2, alpha=.7)
    ax[0].text(*P(N + 0.5, j), f"b{j}", color="#8a7300", va="center", fontsize=11)
for k in range(N):   # c wires: i - j = k - m
    pts = [P(i, i - (k - m)) for i in np.linspace(-1.5, N + .5, 2) ]
    ax[0].plot(*zip(*pts), color="#2ca02c", lw=2, alpha=.55)
    ax[0].text(*P(-1.8, -1.8 - (k - m)), f"c{k}", color="#2ca02c", ha="center", fontsize=11)
for i in range(N):
    for j in range(N):
        k = i - j + m
        x, y = P(i, j)
        if 0 <= k < N:
            ax[0].plot(x, y, "o", ms=17, color=cols[k], mec="k")
            ax[0].text(x, y, f"{i}{j}", ha="center", va="center", color="w", fontsize=8, weight="bold")
        else:
            ax[0].plot(x, y, "o", ms=17, color="w", mec="k")
            ax[0].text(x, y, f"{i}{j}", ha="center", va="center", fontsize=8)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("Wire picture: node ij sits on a_i and b_j;\ncolour = which c wire passes through (white = none)")

# right: the same thing as a matrix
ax[1].set_xlim(-.5, N - .5); ax[1].set_ylim(N - .5, -.5)
for i in range(N):
    for j in range(N):
        k = i - j + m
        ok = 0 <= k < N
        ax[1].add_patch(plt.Rectangle((j - .5, i - .5), 1, 1, fc=cols[k] if ok else "w", ec="k"))
        ax[1].text(j, i, f"c{k}" if ok else "–", ha="center", va="center", color="w" if ok else "k", fontsize=13, weight="bold")
ax[1].set_xticks(range(N)); ax[1].set_yticks(range(N))
ax[1].set_xlabel("j  (b wire)"); ax[1].set_ylabel("i  (a wire)")
ax[1].xaxis.tick_top(); ax[1].xaxis.set_label_position("top"); ax[1].set_aspect("equal")
ax[1].set_title("Matrix picture: each c wire is one diagonal, k = i − j + 2\n(c2 is the main diagonal; the hexagon is the band |i − j| ≤ 2)", y=-0.16)
plt.tight_layout(); plt.savefig("trigrid_index_structure.png", dpi=130)
