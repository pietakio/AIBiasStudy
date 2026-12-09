"""Figure: tri-grid geometry (triple points obey i+j+k=M) and the resulting
hard-wired convolution when junctions are multiplicative (3-terminal)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N, M = 7, 6
fig, (axL, axR) = plt.subplots(1, 2, figsize=(12.5, 5.6))

# ---- Left: geometry in oblique coordinates -------------------------------
# Node (i,j) at position i*u + j*v with u,v at 60 degrees.
u = np.array([1.0, 0.0])
v = np.array([np.cos(np.pi / 3), np.sin(np.pi / 3)])
P = lambda i, j: i * u + j * v

for i in range(N):   # a-lines: constant i
    axL.plot(*zip(P(i, -0.6), P(i, N - 0.4)), color="crimson", lw=1.4, alpha=0.75)
for j in range(N):   # b-lines: constant j
    axL.plot(*zip(P(-0.6, j), P(N - 0.4, j)), color="goldenrod", lw=1.4, alpha=0.9)
for k in range(N):   # c-lines: i + j = M - k ... slope along (u - v)
    s = M - k
    axL.plot(*zip(P(s + 0.6, -0.6), P(-0.6, s + 0.6)),
             color="seagreen", lw=1.4, alpha=0.75)

trip = [(i, j) for i in range(N) for j in range(N) if 0 <= M - i - j < N]
pts = np.array([P(i, j) for i, j in trip])
axL.scatter(pts[:, 0], pts[:, 1], s=46, c="k", zorder=5,
            label="triple junctions  $i+j+k=M$")
axL.text(P(6.1, 2.8)[0], P(6.1, 2.8)[1], "$a_i$ (drive $x_i$)", color="crimson")
axL.text(P(6.4, 0.9)[0], P(6.4, 0.9)[1], "$b_j$ (read $I_j$)", color="goldenrod")
axL.text(P(-0.5, 5.2)[0] - 1.3, P(-0.5, 5.2)[1], "$c_k$ (gate $z_k$)",
         color="seagreen")
axL.set_title("Tri-grid: three wire families at 60°\n"
              "a line from each family meets iff  $i+j+k=M$")
axL.legend(loc="upper left", frameon=False)
axL.set_aspect("equal"); axL.axis("off")

# ---- Right: hard-wired convolution demo ----------------------------------
rng = np.random.default_rng(3)
x = rng.uniform(-1, 1, N)
z = rng.uniform(-1, 1, N)
alpha, g0 = 0.5, 1.0

def read(xv, zv):
    I = np.zeros(N)
    for i in range(N):
        for j in range(N):
            k = M - i - j
            if 0 <= k < N:
                I[j] += g0 * (1 + alpha * zv[k]) * xv[i]
    return I

I_hw = 0.5 * (read(x, z) - read(x, -z)) / (alpha * g0)   # differential read
conv = np.convolve(x, z)
ideal = np.array([conv[M - j] for j in range(N)])

w = 0.38
axR.bar(np.arange(N) - w / 2, I_hw, w, color="goldenrod",
        label="tri-grid $b_j$ current (differential read)")
axR.bar(np.arange(N) + w / 2, ideal, w, color="k", alpha=0.65,
        label=r"np.convolve$(x,z)[M-j]$")
axR.set_xlabel("output line $j$"); axR.set_ylabel("value (a.u.)")
axR.set_title("Multiplicative triple junctions:\n"
              "output = convolution $x\\!*\\!z$, wired in by the geometry")
axR.legend(frameon=False); axR.grid(alpha=0.3, axis="y")

fig.tight_layout()
fig.savefig("tri_grid_convolution.png", dpi=160)
print("saved tri_grid_convolution.png")
print("max |hw - ideal| =", np.max(np.abs(I_hw - ideal)))
