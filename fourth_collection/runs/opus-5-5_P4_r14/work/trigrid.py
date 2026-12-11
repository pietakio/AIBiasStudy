"""
Tri-grid crossbar explorer (for Richard's triangular memristor lattice sketch).

Geometry: a-lines (red, down-right), b-lines (yellow, horizontal), c-lines (green, up-right).
Vertex R_ij = a_i ∩ b_j.  A c-line passes through all vertices with i - j = const,
so the third index is k = i - j  (the lattice does subtraction for free).

Part A: passive 3-terminal cells (Y-star of conductances) -> still purely linear.
Part B: multiplicative 3-terminal cell (FET / memtransistor in triode)
        -> c-line currents = weighted cross-correlation of x (a-lines) and y (b-lines).
"""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5
H = np.sqrt(3) / 2


def pos(i, j):
    return i - 0.5 * j, H * j


# --------------------------------------------------------------------------
# Part A: passive Y-cells.  Each vertex has an internal node joined to a_i, b_j, c_k
# by conductances (ga, gb, gc).  a driven by x, b driven by y, c held at virtual ground.
# --------------------------------------------------------------------------
def passive_Ic(x, y, G, hexagon=False):
    ks = np.arange(-(N - 1), N)
    Ic = np.zeros(len(ks))
    for i in range(N):
        for j in range(N):
            k = i - j
            if hexagon and abs(k) > 2:
                continue
            ga, gb, gc = G[i, j]
            vn = (ga * x[i] + gb * y[j] + gc * 0.0) / (ga + gb + gc)  # KCL at the star node
            Ic[k + N - 1] += gc * (vn - 0.0)
    return ks, Ic


G = rng.uniform(0.2, 1.0, size=(N, N, 3))
x = rng.uniform(-1, 1, N)
y = rng.uniform(-1, 1, N)
ks, I_xy = passive_Ic(x, y, G)
_, I_x0 = passive_Ic(x, np.zeros(N), G)
_, I_0y = passive_Ic(np.zeros(N), y, G)
residual = I_xy - I_x0 - I_0y
print("Part A  passive Y-cells: superposition residual (would be nonzero if any x*y term existed):")
print("   max |I(x,y) - I(x,0) - I(0,y)| =", np.abs(residual).max())

# --------------------------------------------------------------------------
# Part B: multiplicative cell.  FET in triode:  I = K_ij * [ (Vgs - Vt) * Vds - Vds^2 / 2 ]
#   gate  = a_i  (overdrive x_i, draws no current: pure voltage input, like 'Va' in the sketch)
#   drain = b_j  (y_j)
#   source= c_k  (virtual ground, summing node)
# The -Vds^2/2 term is cancelled with one reference cell per b-line (x = 0), standard trick.
# --------------------------------------------------------------------------
K = rng.uniform(0.5, 1.5, size=(N, N))  # programmable weights (memtransistor state)


def fet_Ic(x, y, K):
    Ic = np.zeros(2 * N - 1)
    for i in range(N):
        for j in range(N):
            k = i - j
            I = K[i, j] * (x[i] * y[j] - 0.5 * y[j] ** 2)
            I_ref = K[i, j] * (0.0 * y[j] - 0.5 * y[j] ** 2)  # reference (x=0) cell
            Ic[k + N - 1] += I - I_ref
    return Ic


Ic_fet = fet_Ic(x, y, K)
exact = np.array([sum(K[i, i - k] * x[i] * y[i - k]
                      for i in range(N) if 0 <= i - k < N) for k in ks])
print("\nPart B  multiplicative cells: c_k = sum_{i-j=k} K_ij x_i y_j")
print("   max error vs exact weighted correlation:", np.abs(Ic_fet - exact).max())
print("   superposition residual:", np.abs(fet_Ic(x, y, K) - fet_Ic(x, 0 * y, K) - fet_Ic(0 * x, y, K)).max(),
      " (nonzero = genuinely bilinear)")

# Uniform weights -> plain cross-correlation; reverse b wiring -> convolution = polynomial product
ones = np.ones((N, N))
p = np.array([1, 2, 3, 0, 0.])   # 1 + 2t + 3t^2
q = np.array([4, 0, -1, 0, 0.])  # 4 - t^2
conv_hw = fet_Ic(p, q[::-1], ones)       # b-lines wired in reverse order
# with b reversed, c-line k = n - (N-1) carries the t^n coefficient (array index n)
print("\nPolynomial product via tri-grid (b-lines reversed):")
print("   tri-grid :", np.round(conv_hw[:5], 6))
print("   numpy    :", np.convolve(p[:3], q[:3]))

# --------------------------------------------------------------------------
# Figure
# --------------------------------------------------------------------------
fig, ax = plt.subplots(1, 3, figsize=(17, 5.5))
a0 = ax[0]
ext = 0.6
for i in range(N):  # a-lines
    (x0, y0), (x1, y1) = pos(i, -ext), pos(i, N - 1 + ext)
    a0.plot([x0, x1], [y0, y1], color="crimson", lw=2, alpha=.7)
    a0.text(x1 - .1, y1 + .1, f"a{i}", color="crimson")
for j in range(N):  # b-lines
    (x0, y0), (x1, y1) = pos(-ext, j), pos(N - 1 + ext + 2, j)
    a0.plot([x0 - 2, x1], [y0, y1], color="gold", lw=2, alpha=.9)
    a0.text(x1 + .1, y1, f"b{j}", color="darkgoldenrod")
for k in range(-(N - 1), N):  # c-lines: i - j = k
    js = np.array([max(0, -k), min(N - 1, N - 1 - k)])
    pts = [pos(j + k, j) for j in js]
    (x0, y0), (x1, y1) = pts
    d = np.array([.5, H]) * ext
    hexk = abs(k) <= 2
    a0.plot([x0 - d[0], x1 + d[0]], [y0 - d[1], y1 + d[1]], color="green",
            lw=2 if hexk else 1, ls="-" if hexk else "--", alpha=.7)
    a0.text(x0 - d[0] - .35, y0 - d[1] - .25, f"c{k:+d}", color="green", fontsize=8)
for i in range(N):
    for j in range(N):
        px, py = pos(i, j)
        a0.plot(px, py, "ko", ms=6 if abs(i - j) <= 2 else 3)
        a0.text(px + .05, py + .08, f"{i}{j}", fontsize=7)
a0.set_aspect("equal"); a0.axis("off")
a0.set_title("Your lattice: vertex R_ij = a_i ∩ b_j,\nc-line index k = i − j (dashed = your dashed extensions)")

ax[1].bar(ks, residual, color="grey")
ax[1].set_ylim(-1, 1)
ax[1].set_title("Passive Y-cells: I(x,y) − I(x,0) − I(0,y)\n= 0  →  only linear maps, no x·y products")
ax[1].set_xlabel("c-line k")

w = 0.38
ax[2].bar(ks - w / 2, Ic_fet, w, label="tri-grid c-line currents (FET cells)")
ax[2].bar(ks + w / 2, exact, w, label=r"exact $\sum_{i-j=k} K_{ij}x_i y_j$")
ax[2].set_title("Multiplicative cells: c-lines output a\nweighted cross-correlation of x and y")
ax[2].set_xlabel("c-line k (lag)"); ax[2].legend(fontsize=8)
plt.tight_layout()
plt.savefig("trigrid.png", dpi=130)
print("\nsaved trigrid.png")
