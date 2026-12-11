"""Tri-grid crossbar: index structure + what it computes (toy models)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

n = 5
# Read off Richard's sketch: R_ij sits on wires a_i and b_j; wire c_k passes through when k = i - j + 2
sites = [(i, j, i - j + 2) for i in range(n) for j in range(n) if 0 <= i - j + 2 < n]
print("triple points:", len(sites), "of", n * n, "a-b crossings")

rng = np.random.default_rng(0)
a, b, c = rng.normal(size=(3, n))

# --- Model 1: linear Y device (3 memristors meeting at a floating centre node) ---
g = rng.uniform(0.5, 2.0, size=(len(sites), 3))
def I_b_linear(a, c):                      # b wires held at virtual ground
    I = np.zeros(n)
    for (i, j, k), (ga, gb, gc) in zip(sites, g):
        vc = (ga * a[i] + gc * c[k]) / (ga + gb + gc)   # centre node voltage
        I[j] += gb * vc
    return I
# --- Model 2: multiplicative device (c acts as a gate on the a-b channel) ---
T = np.ones((n, n))
def I_b_gated(a, c, T=T):
    I = np.zeros(n)
    for i, j, k in sites:
        I[j] += T[i, j] * a[i] * c[k]
    return I
def I_a_gated(b, c, T=T):
    I = np.zeros(n)
    for i, j, k in sites:
        I[i] += T[i, j] * b[j] * c[k]
    return I

# is there a genuine a*c cross term?  f(a,c) - f(a,0) - f(0,c) + f(0,0)
z = np.zeros(n)
for name, f in [("linear Y", I_b_linear), ("gated", I_b_gated)]:
    cross = f(a, c) - f(a, z) - f(z, c) + f(z, z)
    print(f"{name:9s} cross-term norm: {np.linalg.norm(cross):.3e}")

# with uniform weights, compare to numpy
print("read on b == correlate(a,c,'same'):", np.allclose(I_b_gated(a, c), np.correlate(a, c, "same")))
print("read on a == convolve(b,c,'same') :", np.allclose(I_a_gated(b, c), np.convolve(b, c, "same")))

# general weights: c modulates the stored matrix diagonal by diagonal
T2 = rng.normal(size=(n, n))
M = np.zeros((n, n))
for i, j, k in sites:
    M[i, j] = T2[i, j] * c[k]
print("general T: I_b == (T o Toeplitz(c))^T a:", np.allclose(I_b_gated(a, c, T2), M.T @ a))

# --- figure ---
fig, ax = plt.subplots(1, 2, figsize=(11, 5))
cm = plt.get_cmap("viridis", n)
for i, j, k in sites:
    x, y = i - j / 2, j * np.sqrt(3) / 2
    ax[0].scatter(x, y, s=600, color=cm(k), zorder=3, edgecolor="k")
    ax[0].text(x, y, f"{i}{j}", ha="center", va="center", color="w", fontsize=9, zorder=4)
for t in range(n):
    ax[0].plot([-1.7, 4.7], [t * np.sqrt(3) / 2] * 2, color="gold", lw=2, zorder=1)          # b_t
    ys = np.array([-0.6, 4.6]) * np.sqrt(3) / 2; js = np.array([-0.6, 4.6])
    ax[0].plot(t - js / 2, ys, color="salmon", lw=2, zorder=1)                                 # a_t
    ax[0].plot((t - 2) + js / 2, ys, color="limegreen", lw=2, zorder=1)                        # c_t
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("tri-grid: label = (i,j) on wires a_i, b_j\ncolour = which c wire passes through")
K = np.full((n, n), np.nan)
for i, j, k in sites: K[j, i] = k
im = ax[1].imshow(K, origin="lower", cmap=cm, vmin=-0.5, vmax=n - 0.5)
for i, j, k in sites: ax[1].text(i, j, f"c{k}", ha="center", va="center", color="w")
ax[1].set_xlabel("a index i"); ax[1].set_ylabel("b index j")
ax[1].set_title("same thing as a 5x5 matrix:\neach c wire owns one diagonal (2 corners have no c wire)")
plt.tight_layout(); plt.savefig("trigrid_index_map.png", dpi=130)
