import numpy as np, itertools
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

n = 5
# Richard's labelling: i = a (red) index, j = b (yellow) index; the green line through R_ij is k = i - j + 2
V = [(i, j, i - j + 2) for i in range(n) for j in range(n) if 0 <= i - j + 2 < n]
print("vertices in hexagon:", len(V))

# Multiplicative (gated) junction: I = w * Vb_j * Vc_k, collected on a-line i
rng = np.random.default_rng(1)
x = rng.normal(size=n); z = rng.normal(size=n)
y = np.zeros(n)
for i, j, k in V:
    y[i] += x[j] * z[k]
full = np.convolve(x, z)
print("tri-grid output (a-lines):", np.round(y, 4))
print("np.convolve middle 5    :", np.round(full[2:7], 4))
print("match:", np.allclose(y, full[2:7]))

# Polynomial multiplication example (1+2t)(3+t) via rhombus layout (9 output lines)
p = np.array([1, 2, 0, 0, 0.]); q = np.array([3, 1, 0, 0, 0.])
yr = np.zeros(2 * n - 1)
for j in range(n):
    for k in range(n):
        yr[j + k] += p[j] * q[k]
print("rhombus layout, (1+2t)(3+t) coeffs:", yr[:4])

# cube-slice check: reverse b and c indices -> i + j' + k' = 6
print("all on plane i+(4-j)+(4-k)=6:", all(i + (4 - j) + (4 - k) == 6 for i, j, k in V))

# ---- figure ----
fig = plt.figure(figsize=(13, 6))
ax = fig.add_subplot(1, 2, 1)
s3 = np.sqrt(3)
def pos(i, j):  # b-lines horizontal (y = j), a-lines descend to the right
    return np.array([i - 0.5 * j, j * s3 / 2])  # simple affine triangular embedding
P = {(i, j): pos(i, j) for i, j, k in V}
cols = {'a': 'crimson', 'b': 'goldenrod', 'c': 'green'}
for i in range(n):
    pts = np.array([P[v[:2]] for v in V if v[0] == i]); ax.plot(*pts.T, color=cols['a'], lw=3, alpha=.6)
for j in range(n):
    pts = np.array([P[v[:2]] for v in V if v[1] == j]); ax.plot(*pts.T, color=cols['b'], lw=3, alpha=.6)
for k in range(n):
    pts = np.array([P[v[:2]] for v in V if v[2] == k]); ax.plot(*pts.T, color=cols['c'], lw=3, alpha=.6)
for i, j, k in V:
    p_ = P[(i, j)]; ax.plot(*p_, 'ko', ms=5)
    ax.text(p_[0] + .05, p_[1] + .08, f"{i}{j}\nk={k}", fontsize=7)
ax.set_title("Tri-grid: vertex (i,j) lies on c-line k = i - j + 2\n(19 vertices = hexagon)")
ax.set_aspect('equal'); ax.axis('off')

ax3 = fig.add_subplot(1, 2, 2, projection="3d", proj_type="ortho")
g = np.array(list(itertools.product(range(n), repeat=3)))
on = g.sum(1) == 6
ax3.scatter(*g[~on].T, s=6, c='lightgray', alpha=.4)
ax3.scatter(*g[on].T, s=40, c='purple')
ax3.view_init(elev=35.26, azim=45)  # look down the (1,1,1) diagonal
ax3.set_title("Same 19 points = slice i+j'+k'=6 of the 5x5x5 index cube\n(the hexagon is a cube seen down its diagonal)")
ax3.set_xlabel("i (a)"); ax3.set_ylabel("j' (b, reversed)"); ax3.set_zlabel("k' (c, reversed)")
plt.tight_layout(); plt.savefig("trigrid_geometry.png", dpi=140)
print("saved")
