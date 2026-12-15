"""
Tri-grid analog crossbar: three families of lines (a, b, c) on a triangular lattice.
Geometry from Rachel's drawing: 5 a-lines (red, slope down-right), 5 b-lines (yellow,
horizontal), 5 c-lines (green, slope up-right). Triple junctions occur where
k = i - j + 2  (i = a-index, j = b-index, k = c-index), i.e. inside the hexagon |i-j| <= 2.
"""
import numpy as np
import matplotlib.pyplot as plt

N = 5
OFF = 2                       # k = i - j + OFF  (R00 sits on c2, R02 on c0, R20 on c4 -- matches drawing)
junctions = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
print(f"{len(junctions)} triple junctions (hexagon of side 3 -> 3*3*2+1 = 19)")

rng = np.random.default_rng(0)

# ---------- Model 1: passive two-terminal "delta" (memristor on each pair a-b, b-c, a-c) ----------
# This is just a graph Laplacian on 15 nodes with zero diagonal blocks -> three banded crossbars.
# ---------- Model 2: passive "star" (Y) junction: floating node + 3 memristors ----------
# Kron reduction (Y-Delta): G_ab_eff = ga*gb/(ga+gb+gc) etc. Still linear in V.
ga, gb, gc = rng.uniform(0.2, 1.0, 3)
s = ga + gb + gc
print("Star->Delta effective pair conductances:", ga*gb/s, gb*gc/s, ga*gc/s)

# ---------- Model 3: multiplicative 3-terminal junction (memtransistor-like) ----------
# Current injected into c-line k from junction (i,j):  I = w_ij * x_i * y_j
x = rng.normal(size=N)        # a-line inputs
y = rng.normal(size=N)        # b-line inputs
W = np.ones((N, N))           # uniform weights first

def c_readout(x, y, W):
    I = np.zeros(N)
    for i, j, k in junctions:
        I[k] += W[i, j] * x[i] * y[j]
    return I

Ic = c_readout(x, y, W)
# reference: cross-correlation (x * y)[lag], lag = i - j in [-2, 2]
full = np.correlate(x, y, mode="full")   # lags -(N-1)..(N-1)
lags = np.arange(-(N - 1), N)
ref = full[(lags >= -OFF) & (lags <= N - 1 - OFF)]
print("c-line currents :", np.round(Ic, 6))
print("np.correlate    :", np.round(ref, 6))
print("match:", np.allclose(Ic, ref))

# Flip b-line order (j -> N-1-j) and it's a convolution instead:
Ic_conv = c_readout(x, y[::-1], W)
conv = np.convolve(x, y)            # index n = i + j'
print("flipped b -> convolution match:", np.allclose(Ic_conv, conv[N-1-OFF: N-1-OFF+N]))

# Rotational symmetry: same hardware, choose which family is the output.
z = rng.normal(size=N)
W = rng.uniform(0.1, 1, (N, N))
T = np.zeros((N, N, N))
for i, j, k in junctions:
    T[i, j, k] = W[i, j]
f = np.einsum("ijk,i,j,k->", T, x, y, z)
out_c = np.einsum("ijk,i,j->k", T, x, y)   # drive a,b read c  (forward)
out_b = np.einsum("ijk,i,k->j", T, x, z)   # drive a,c read b
out_a = np.einsum("ijk,j,k->i", T, y, z)   # drive b,c read a
print("trilinear form consistent across all three rotations:",
      np.allclose([out_c @ z, out_b @ y, out_a @ x], f))
print("tensor fill:", np.count_nonzero(T), "of", N**3, "entries -- 'i - j - k = const' slice")

# ---------- figure ----------
fig, ax = plt.subplots(1, 2, figsize=(13, 6))
h = np.sqrt(3) / 2
def pos(i, j):  # b-line j at height j*h; a-line i shifts left by 0.5 per row
    return i - 0.5 * j + 1.0, j * h
for j in range(N):
    ax[0].plot([pos(0, j)[0] - 0.6, pos(N - 1, j)[0] + 0.6], [j*h]*2, color="gold", lw=3, alpha=.7)
for i in range(N):
    p0, p1 = pos(i, 0), pos(i, N - 1)
    ax[0].plot([p0[0], p1[0]], [p0[1], p1[1]], color="crimson", lw=3, alpha=.6)
for k in range(N):
    pts = [pos(i, j) for i, j, kk in junctions if kk == k]
    pts = sorted(pts, key=lambda p: p[1])
    ax[0].plot([pts[0][0], pts[-1][0]], [pts[0][1], pts[-1][1]], color="limegreen", lw=3, alpha=.7)
    ax[0].text(pts[0][0] - 0.25, pts[0][1] - 0.35, f"c{k}", color="green")
for i, j, k in junctions:
    p = pos(i, j)
    ax[0].plot(*p, "ko", ms=5)
    ax[0].text(p[0] + 0.05, p[1] + 0.08, f"{i}{j}", fontsize=7)
ax[0].set_title("Rachel's tri-grid: triple junctions where k = i − j + 2\n(the hexagon)")
ax[0].set_aspect("equal"); ax[0].axis("off")

M = np.full((N, N), np.nan)
for i, j, k in junctions:
    M[j, i] = k
ax[1].imshow(M, origin="lower", cmap="viridis")
for i, j, k in junctions:
    ax[1].text(i, j, f"c{k}", ha="center", va="center", color="w")
ax[1].set_xlabel("a-line index i"); ax[1].set_ylabel("b-line index j")
ax[1].set_title("Same junctions as an (a × b) matrix:\nc-lines read out its DIAGONALS → correlation / convolution")
plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
print("saved trigrid.png")
