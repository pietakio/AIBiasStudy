import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N, OFF = 5, 2
s3 = np.sqrt(3) / 2
pos = lambda i, j: np.array([i - 0.5 * j, s3 * j])
ea, eb, ec = np.array([-0.5, s3]), np.array([1.0, 0.0]), np.array([0.5, s3])
RED, YEL, GRN = "#e8546b", "#e3c21c", "#4cb944"

fig, axes = plt.subplots(1, 2, figsize=(13.5, 6.4), gridspec_kw={"width_ratios": [1.25, 1]})

# ---------------------------------------------------------------- geometry
ax = axes[0]
ext = 1.6
for i in range(N):                                   # a wires (fixed i)
    js = [j for j in range(N)]
    p0, p1 = pos(i, 0) - ext * ea * 0.6, pos(i, N - 1) + ext * ea
    ax.plot(*zip(p0, p1), color=RED, lw=5, alpha=.55, solid_capstyle="round", zorder=1)
    ax.plot(*p1, "o", color="k", ms=7); ax.text(*(p1 + [-.05, .22]), f"$V_{{a{i}}}$", ha="center", fontsize=11)
for j in range(N):                                   # b wires (fixed j)
    p0, p1 = pos(0, j) - 0.6 * eb, pos(N - 1, j) + ext * eb + [0.5 * j, 0]
    ax.plot(*zip(p0, p1), color=YEL, lw=5, alpha=.65, solid_capstyle="round", zorder=1)
    ax.plot(*p1, "o", color="k", ms=7); ax.text(*(p1 + [.2, 0]), f"$V_{{b{j}}}$", va="center", fontsize=11)
for k in range(N):                                   # c wires (fixed i-j = k-OFF)
    pts = [pos(i, j) for i in range(N) for j in range(N) if i - j + OFF == k]
    p0, p1 = pts[0] - ext * ec, pts[-1] + 0.6 * ec
    ax.plot(*zip(p0, p1), color=GRN, lw=5, alpha=.6, solid_capstyle="round", zorder=1)
    ax.plot(*p0, "o", color="k", ms=7); ax.text(*(p0 + [-.1, -.3]), f"$V_{{c{k}}}$", ha="center", fontsize=11)
for i in range(N):
    for j in range(N):
        p = pos(i, j); k = i - j + OFF
        if 0 <= k < N:
            ax.plot(*p, "o", color="#3b2a66", ms=11, zorder=3)
            ax.text(*(p + [.13, .13]), f"$R_{{{i}{j}}}$", fontsize=8.5, zorder=4)
        else:
            ax.plot(*p, "o", mfc="white", mec="#3b2a66", ms=8, zorder=3)
            ax.text(*(p + [.13, .13]), f"$R_{{{i}{j}}}$", fontsize=8, color="gray", zorder=4)
ax.set_title("Tri-grid: 19 triple points (filled) + 6 a–b-only crossings (open)\n"
             r"wire $c_k$ sits on the diagonal $k = i - j + 2$", fontsize=11)
ax.set_aspect("equal"); ax.axis("off")

# ------------------------------------------------- correlation demonstration
ax = axes[1]
rng = np.random.default_rng(3)
x = np.array([0.2, 0.9, 1.0, 0.4, 0.1]); y = np.array([0.1, 0.3, 1.0, 0.8, 0.2])
out = np.zeros(N)
for i in range(N):
    for j in range(N):
        k = i - j + OFF
        if 0 <= k < N:
            out[k] += x[i] * y[j]
ref = np.correlate(x, y, "full")
lags = np.arange(-(N - 1), N)
ax.bar(lags, ref, color="#d9d4ea", label="full cross-correlation (needs 9 c-wires)")
ax.bar(np.arange(N) - OFF, out, width=0.45, color=GRN, label="currents on $c_0..c_4$ (hexagon)")
ax.set_xlabel("lag  $i-j$"); ax.set_ylabel(r"$I_{c}$  (arb.)")
ax.set_title("Multiplicative three-terminal site device:\n"
             r"$I_{c_k}=\sum_{i-j=k-2} x_i\,y_j$  = cross-correlation, in one shot", fontsize=11)
ax.legend(frameon=False, fontsize=9); ax.spines[["top", "right"]].set_visible(False)

plt.tight_layout()
plt.savefig("tri_grid.png", dpi=150)
print("saved")
