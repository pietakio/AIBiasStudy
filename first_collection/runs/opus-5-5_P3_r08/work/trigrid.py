"""
Tri-grid (triangular 3-family crossbar) exploration.

Geometry: three line families a_i, b_j, c_k (i,j,k = 0..N-1, N = 2n-1).
Every junction is a TRIPLE point satisfying  i + j + k = 2(n-1)  -> hexagon.

Part 1: geometry + counting
Part 2: passive star junction (3 memristors to a floating centre node):
        show it is purely LINEAR (superposition holds; no x_i*y_j term).
Part 3: 3-terminal (memtransistor-like) junction, triode model:
        gate=a, source=b, drain=c (virtual ground). With a 2-phase read,
        c-line currents = weighted convolution of two LIVE inputs x, y.
"""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(1)
n = 3                      # hexagon side (your drawing: n=3 -> 5 lines/family)
N = 2 * n - 1
S = 3 * (n - 1)

junctions = [(i, j, S - i - j) for i in range(N) for j in range(N)
             if 0 <= S - i - j < N]
print(f"N = {N} lines per family, {3*N} lines total, {len(junctions)} triple junctions")
print(f"(a full 3-tensor would need N^3 = {N**3}; tri-grid has 3n^2-3n+1 = {3*n*n-3*n+1})")
per_c = {k: sum(1 for (_, _, kk) in junctions if kk == k) for k in range(N)}
print("junctions per c-line:", per_c)

# ---------------------------------------------------------------- plot geometry
A = np.array([0.0, 1.0]); B = np.array([-np.sqrt(3)/2, -0.5]); C = np.array([np.sqrt(3)/2, -0.5])
pos = {(i, j, k): i*A + j*B + k*C for (i, j, k) in junctions}
fig, ax = plt.subplots(figsize=(6, 6))
for fam, col, idx in [("a", "crimson", 0), ("b", "goldenrod", 1), ("c", "green", 2)]:
    for m in range(N):
        pts = np.array([pos[J] for J in junctions if J[idx] == m])
        if len(pts) > 1:
            d = pts[-1] - pts[0]; u = d / np.linalg.norm(d)
            ax.plot(*np.c_[pts[0] - 0.6*u, pts[-1] + 0.6*u], color=col, lw=2.5, alpha=.7)
for J, p in pos.items():
    ax.plot(*p, "ko", ms=6)
    ax.text(p[0]+.08, p[1]+.08, "".join(map(str, J)), fontsize=8)
ax.set_aspect("equal"); ax.axis("off")
ax.set_title(f"Tri-grid hexagon, n={n}: junction label = (i,j,k), i+j+k={S}")
plt.savefig("trigrid_geometry.png", dpi=130, bbox_inches="tight")

# ------------------------------------------------- Part 2: passive star junction
g = {J: rng.uniform(0.2, 1.0, 3) for J in junctions}   # (g_a, g_b, g_c) per junction

def star_currents(x, y, z):
    """All lines driven by ideal sources. Return currents INTO each line."""
    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(N)
    for (i, j, k), (ga, gb, gc) in g.items():
        v = (ga*x[i] + gb*y[j] + gc*z[k]) / (ga + gb + gc)   # centre node
        Ia[i] += ga*(v - x[i]); Ib[j] += gb*(v - y[j]); Ic[k] += gc*(v - z[k])
    return Ia, Ib, Ic

x, y, z0 = rng.normal(size=N), rng.normal(size=N), np.zeros(N)
Ic_xy = star_currents(x, y, z0)[2]
Ic_x = star_currents(x, 0*y, z0)[2]
Ic_y = star_currents(0*x, y, z0)[2]
print("\nPassive star: max |I(x,y) - I(x,0) - I(0,y)| =",
      np.abs(Ic_xy - Ic_x - Ic_y).max(), " -> pure superposition, no products")

# ------------------------------------- Part 3: 3-terminal triode junction model
Vt, beta = 0.3, 1.0
w = {J: rng.uniform(0.2, 1.0) for J in junctions}       # programmable state

def triode_c_currents(xg, ys):
    """gate=a_i at xg, source=b_j at ys, drain=c_k at 0 V (TIA virtual ground)."""
    Ic = np.zeros(N)
    for (i, j, k), wij in w.items():
        Vgs, Vds = xg[i] - ys[j], -ys[j]
        # simple symmetric triode law (valid for small |Vds|, Vgs>Vt)
        Ic[k] += -beta*wij*((Vgs - Vt)*Vds - 0.5*Vds**2)    # current into drain line
    return Ic

x = rng.uniform(0.0, 0.5, N) + 1.0      # gate signals (biased above threshold)
y = rng.uniform(-0.05, 0.05, N)         # small source signals
ref = np.full(N, 1.0)                   # reference gate level
I2phase = triode_c_currents(x, y) - triode_c_currents(ref, y)

target = np.zeros(N)                    # weighted "diagonal" convolution
for (i, j, k), wij in w.items():
    target[k] += beta*wij*(x[i] - ref[i])*y[j]
print("\nTriode 2-phase read vs  sum_{i+j=S-k} w_ij*x'_i*y_j :")
print("  measured:", np.round(I2phase, 6))
print("  target  :", np.round(target, 6))
print("  max err :", np.abs(I2phase - target).max())

# with all w=1 it is literally polynomial multiplication / convolution
w = {J: 1.0 for J in junctions}
I2 = triode_c_currents(x, y) - triode_c_currents(ref, y)
full = np.convolve(x - ref, y)          # indices m = i+j = S-k
print("\nw=1: c-line readout vs numpy.convolve (only the window inside the hexagon):")
print("  tri-grid :", np.round(I2[::-1], 6))
print("  convolve :", np.round(full[n-1:n-1+N], 6))
