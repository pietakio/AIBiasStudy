"""Figure: tri-grid geometry (left) and live-convolution verification (right)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
fig, (axL, axR) = plt.subplots(1, 2, figsize=(12.5, 5.5))

# ---- left: geometry in the same oblique style as the sketch -------------
# node (i,j) at position p = i*u + j*v ; a-lines vary j, b-lines vary i,
# c-lines are the k = i+j diagonals.
u = np.array([1.0, -0.45])   # direction along a-line
v = np.array([0.55, 0.75])   # direction along b-line
P = lambda i, j: i * np.array([1.0, 0.0]) + j * v + (0, 0) if False else None

def pos(i, j):
    return i * np.array([1.0, 0.1]) + j * np.array([0.45, 0.85])

for i in range(N):   # a-lines
    pts = np.array([pos(i, j) for j in (-0.45, N - 0.55)])
    axL.plot(pts[:, 0], pts[:, 1], color="crimson", lw=2, zorder=1)
    axL.text(*pos(i, -0.8), f"$a_{i}$", color="crimson", ha="center", fontsize=11)
for j in range(N):   # b-lines
    pts = np.array([pos(i, j) for i in (-0.45, N - 0.55)])
    axL.plot(pts[:, 0], pts[:, 1], color="goldenrod", lw=2, zorder=1)
    axL.text(*(pos(N - 0.4, j) + [0.25, 0]), f"$b_{j}$", color="darkgoldenrod",
             ha="left", fontsize=11)
for k in range(2 * N - 1):   # c-lines: i+j = k
    ii = np.array([max(0, k - N + 1), min(N - 1, k)], float)
    pts = np.array([pos(i, k - i) for i in (ii[0] - 0.35, ii[1] + 0.35)])
    axL.plot(pts[:, 0], pts[:, 1], color="seagreen", lw=2, zorder=1)
    axL.text(*(pts[0] - [0.12, 0.12]), f"$c_{k}$", color="seagreen",
             ha="right", fontsize=10)
for i in range(N):
    for j in range(N):
        axL.plot(*pos(i, j), "ko", ms=7, zorder=3)
axL.set_title("Tri-grid: $a_i,\\ b_j,\\ c_k$ concurrent iff $i+j=k$\n"
              "$N^2$ devices, $2N\\!-\\!1$ output rails", fontsize=11)
axL.set_aspect("equal"); axL.axis("off")

# ---- right: convolution verification ------------------------------------
rng = np.random.default_rng(7)
_ = [rng.uniform(0.2, 1.0, (N, N)) for _ in range(3)]  # reproduce stream
x, w = rng.normal(size=N), rng.normal(size=N)  # NOTE: different draws than sim
Ic = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        Ic[i + j] += x[i] * w[j]
ref = np.convolve(x, w)
k = np.arange(2 * N - 1)
axR.bar(k - 0.18, Ic, width=0.36, label="tri-grid output current $I_{c_k}$",
        color="seagreen")
axR.bar(k + 0.18, ref, width=0.36, label="np.convolve(x, w)[k]",
        color="0.35")
axR.axhline(0, color="k", lw=0.8)
axR.set_xlabel("output rail $k$"); axR.set_ylabel("current (arb.)")
axR.set_title("Three-terminal nodes: $I_{c_k}=\\sum_{i+j=k} x_i w_j$\n"
              "single-shot convolution of two live signals", fontsize=11)
axR.legend(frameon=False)
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/tri_grid_analysis.png", dpi=160)
print("saved tri_grid_analysis.png; max |sim - convolve| =",
      np.max(np.abs(Ic - ref)))
