"""Tri-grid memristive lattice — model of Rachel's drawing.
a-lines (red) slant down-right, b-lines (yellow) horizontal, c-lines (green) slant up-right.
Junction R_ij = a_i ∩ b_j.  The c-line through it has index k = i - j + 2 (read off the drawing).
"""
import numpy as np, matplotlib.pyplot as plt
n = 5
pts = [(i, j) for i in range(n) for j in range(n)]
k_of = lambda i, j: i - j + (n - 1) // 2
triple = [(i, j) for i, j in pts if 0 <= k_of(i, j) < n]
print("triple points (all three lines meet):", len(triple), "of", n*n, "a-b crossings")
for k in range(n):
    print(f"  c{k} passes through", [f"R{i}{j}" for i, j in triple if k_of(i, j) == k])

rng = np.random.default_rng(0)
x, y = rng.normal(size=n), rng.normal(size=n)

# --- Gated mode: drain=a (x), gate=b (y), source=c (virtual ground, read current)
# triode transistor: I ≈ w * V_gate * V_drain
def gated_readout(support, kfun, nk, w):
    I = np.zeros(nk)
    for i, j in support:
        I[kfun(i, j)] += w[i, j] * x[i] * y[j]
    return I

ones = np.ones((n, n))
full_corr = np.correlate(x, y, mode="full")          # lags -(n-1)..(n-1)
# (1) hexagon, 5 c-lines -> central lags of the correlation
I_hex = gated_readout(triple, k_of, n, ones)
print("\nhexagon, w=1 :", np.round(I_hex, 4))
print("np.correlate central lags:", np.round(full_corr[n-1-2:n+2], 4))
# (2) full rhombus with 2n-1 c-lines (your dashed lines!) -> full correlation
I_rh = gated_readout(pts, lambda i, j: i - j + n - 1, 2*n - 1, ones)
print("rhombus, 9 c-lines match full correlation:", np.allclose(I_rh, full_corr))
# (3) torus (lines wrap) -> circular correlation, every pair of lines meets exactly once
I_tor = gated_readout(pts, lambda i, j: (i - j) % n, n, ones)
circ = np.array([sum(x[(j + k) % n] * y[j] for j in range(n)) for k in range(n)])
print("torus matches circular correlation:", np.allclose(I_tor, circ))
# sum over all c-lines with general weights = full bilinear form x^T W y
W = rng.normal(size=(n, n))
print("sum of c-currents == x^T W y :", np.isclose(gated_readout(pts, lambda i,j: i-j+n-1, 2*n-1, W).sum(), x @ W @ y))

# --- plot the lattice
pos = lambda i, j: (i - 0.5*j, j*np.sqrt(3)/2)
fig, ax = plt.subplots(figsize=(7, 6))
for i in range(n): ax.plot(*zip(pos(i, -0.6), pos(i, n-0.4)), color="crimson", lw=1.5)
for j in range(n): ax.plot(*zip(pos(-0.8 + 0.5*j - 0.5*j, j), pos(n, j)), color="gold", lw=2)
for k in range(-(n-1), n):   # c-lines: i - j = const
    i0 = k; line = [pos(i0 + t, t) for t in (-0.6, n - 0.4)]
    solid = 0 <= k + 2 < n
    ax.plot(*zip(*line), color="limegreen", lw=1.5 if solid else 1, ls="-" if solid else "--")
for i, j in pts:
    tri = (i, j) in triple
    ax.plot(*pos(i, j), "o", color="k" if tri else "grey", ms=8 if tri else 5)
    ax.annotate(f"R{i}{j}", pos(i, j), xytext=(4, 4), textcoords="offset points", fontsize=7)
ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Tri-grid: 19 triple junctions (black) in the hexagon;\n"
             "dashed green = extra c-lines that complete the rhombus")
plt.savefig("/home/rachel/AIWork/work/trigrid/trigrid_lattice.png", dpi=150, bbox_inches="tight")
