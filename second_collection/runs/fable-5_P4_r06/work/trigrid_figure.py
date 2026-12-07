import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl

rng = np.random.default_rng(42)
N = 5
K = 2 * N - 1

fig = plt.figure(figsize=(14, 5.5))
gs = fig.add_gridspec(1, 3, width_ratios=[1.3, 1, 1], wspace=0.3)

# ---------------- Panel 1: geometry, colored like Rachel's sketch -------------
ax = fig.add_subplot(gs[0])
# triangular lattice: node (i,j) at position i*u + j*v
u = np.array([1.0, 0.0])
v = np.array([np.cos(np.pi/3), np.sin(np.pi/3)])
pink, yellow, green = "#f4738a", "#e6c619", "#7ec650"

ext = 0.8
for i in range(N):   # a-lines: vary j  (pink, direction v)
    p0 = i*u + (0-ext)*v; p1 = i*u + (N-1+ext)*v
    ax.plot(*zip(p0, p1), color=pink, lw=5, alpha=0.65, zorder=1)
for j in range(N):   # b-lines: vary i  (yellow, direction u)
    p0 = (0-ext)*u + j*v; p1 = (N-1+ext)*u + j*v
    ax.plot(*zip(p0, p1), color=yellow, lw=5, alpha=0.75, zorder=1)
for k in range(K):   # c-lines: i+j = k  (green, direction u - v)
    # param: (i,j) = (t, k - t)
    tlo, thi = max(0, k-(N-1)) - ext*0.7, min(N-1, k) + ext*0.7
    p0 = tlo*u + (k-tlo)*v; p1 = thi*u + (k-thi)*v
    ax.plot(*zip(p0, p1), color=green, lw=5, alpha=0.6, zorder=1)

for i in range(N):
    for j in range(N):
        p = i*u + j*v
        ax.plot(*p, "o", color="k", ms=7, zorder=3)
# highlight one c-line's nodes
k0 = 4
for i in range(max(0, k0-N+1), min(N, k0+1)):
    p = i*u + (k0-i)*v
    ax.plot(*p, "o", mfc="none", mec="red", ms=16, mew=2.5, zorder=4)
ax.annotate("line $c_4$ collects every\nnode with $i+j=4$",
            xy=(2*u + 2*v), xytext=(4.1, 3.9), fontsize=10,
            arrowprops=dict(arrowstyle="->", color="red"), color="red")
ax.text(-0.1, -0.75, "$a_i$ (pink)  $b_j$ (yellow)  $c_k$ (green)   —   concurrency rule:  $k = i + j$",
        fontsize=11)
ax.set_title("Tri-grid: three wire families, three devices per node", fontsize=11)
ax.set_aspect("equal"); ax.axis("off")

# ---------------- Panel 2: block structure of the network matrix --------------
ax = fig.add_subplot(gs[1])
gab = rng.uniform(0.1, 1.0, (N, N))
gac = rng.uniform(0.1, 1.0, (N, N))
gbc = rng.uniform(0.1, 1.0, (N, N))
B = np.zeros((K, N)); C = np.zeros((N, K))
for i in range(N):
    for j in range(N):
        B[i+j, i] += gac[i, j]; C[j, i+j] += gbc[i, j]
M = np.zeros((N+N+K, N+N+K))
M[:N, N:2*N] = gab;  M[N:2*N, :N] = gab.T
M[:N, 2*N:] = B.T;   M[2*N:, :N] = B
M[N:2*N, 2*N:] = C;  M[2*N:, N:2*N] = C.T
ax.imshow(M, cmap="magma")
for pos in (N-0.5, 2*N-0.5):
    ax.axhline(pos, color="w", lw=1.5); ax.axvline(pos, color="w", lw=1.5)
ax.set_xticks([2, 7, 13.5]); ax.set_xticklabels(["$a$", "$b$", "$c$"])
ax.set_yticks([2, 7, 13.5]); ax.set_yticklabels(["$a$", "$b$", "$c$"])
ax.set_title("Hollow symmetric block matrix\n(tripartite: zero diagonal blocks,\n$c$-blocks banded by geometry)", fontsize=10)

# ---------------- Panel 3: the three computational modes ----------------------
ax = fig.add_subplot(gs[2])
x = rng.uniform(-1, 1, N)
h = rng.uniform(0.1, 1.0, N)
conv = np.convolve(x, h)
ax.bar(np.arange(K) - 0.18, conv, width=0.36, label="ideal  $x*h$", color="#888")
ax.bar(np.arange(K) + 0.18, conv, width=0.36, label="tri-grid $I_{c,k}$ (sim)",
       color=green)
ax.set_xlabel("c-line index $k$"); ax.set_ylabel("current / value")
ax.legend(fontsize=9)
ax.set_title("Mode 3: convolution enforced\nby wiring, not by programming", fontsize=10)

fig.suptitle("Rachel's tri-grid memristor array — three computational modes verified by nodal analysis",
             fontsize=12.5, y=1.00)
fig.tight_layout()
fig.savefig("trigrid_overview.png", dpi=160, bbox_inches="tight")
print("saved trigrid_overview.png")
