"""Tri-grid analysis following Rachel's sketch.
Lines: a_i (red), b_j (yellow), c_k (green), i,j,k in 0..N-1.
Triple points in her drawing: vertex (i,j) also lies on c-line k = i - j + 2.
"""
import numpy as np
import matplotlib.pyplot as plt
rng = np.random.default_rng(1)
N = 5
off = (N - 1) // 2

# 1. Geometry: which (a,b) crossings are also on a c-line?
triple = [(i, j, i - j + off) for i in range(N) for j in range(N) if 0 <= i - j + off < N]
print(f"a-b crossings: {N*N}, triple points (hexagon): {len(triple)}")
print("triple points missing from the a-b parallelogram:",
      sorted((i, j) for i in range(N) for j in range(N) if not 0 <= i - j + off < N))

# 2. Two-terminal memristors in a Y at each vertex (floating centre node).
#    Hold every line at a set voltage and solve for the centre nodes; currents into lines.
def y_network_currents(V, G):            # V: dict line->volt, G: per-vertex (ga,gb,gc)
    I = {}
    for (i, j, k), (ga, gb, gc) in zip(triple, G):
        lines = [('a', i), ('b', j), ('c', k)]; g = [ga, gb, gc]
        vn = sum(gx * V[l] for gx, l in zip(g, lines)) / sum(g)
        for gx, l in zip(g, lines):
            I[l] = I.get(l, 0) + gx * (vn - V[l])  # current INTO line l
    return I
G = rng.uniform(0.1, 1.0, (len(triple), 3))
names = [(f, n) for f in 'abc' for n in range(N)]
V1 = {l: rng.normal() for l in names}; V2 = {l: rng.normal() for l in names}
Vs = {l: V1[l] + 2 * V2[l] for l in names}
I1, I2, Is = (y_network_currents(v, G) for v in (V1, V2, Vs))
print("Y network linear in the voltages (superposition holds):",
      all(np.isclose(Is[l], I1[l] + 2 * I2[l]) for l in names))
# Equivalent conductance matrix of the lines (a weighted-graph Laplacian)
L = np.zeros((3 * N, 3 * N)); idx = {l: n for n, l in enumerate(names)}
for (i, j, k), (ga, gb, gc) in zip(triple, G):
    S = ga + gb + gc; ls = [idx[('a', i)], idx[('b', j)], idx[('c', k)]]; g = [ga, gb, gc]
    for p in range(3):
        for q in range(3):
            if p != q:
                L[ls[p], ls[q]] -= g[p] * g[q] / S; L[ls[p], ls[p]] += g[p] * g[q] / S
v = np.array([V1[l] for l in names])
print("Y network == delta network / graph Laplacian (I = -L V):",
      np.allclose(-L @ v, [I1[l] for l in names]))
print("a-b coupling block nonzeros (band |i-j|<=2):\n", (np.abs(L[:N, N:2*N]) > 0).astype(int))

# 3. Three-terminal device at each vertex: c line acts as a gate.
#    I(a_i -> b_j) = w_ij * (g0 + beta*V_c,k) * (V_a,i - V_b,j), b at virtual ground.
g0, beta = 1.0, 0.3
x = rng.normal(size=N); z = rng.normal(size=N)
def gated_readout(x, z, w):
    y = np.zeros(N)
    for (i, j, k) in triple:
        y[j] += w[i, j] * (g0 + beta * z[k]) * x[i]
    return y
w = np.ones((N, N))
y_on, y_off = gated_readout(x, z, w), gated_readout(x, np.zeros(N), w)
y = (y_on - y_off) / beta                      # remove the gate-independent part
ref = np.correlate(x, z, 'full')[N - 1 - off: N - 1 - off + N]
print("gated tri-grid, uniform weights  ->", np.round(y, 4))
print("np.correlate(x, z, 'same')      ->", np.round(ref, 4))
print("matches cross-correlation:", np.allclose(y, ref))

# 4. Plot: lattice and the tensor support
fig, ax = plt.subplots(1, 2, figsize=(11, 5))
pos = lambda i, j: np.array([i - 0.5 * j, j * np.sqrt(3) / 2])
for i in range(N):
    for j in range(N):
        p = pos(i, j); t = 0 <= i - j + off < N
        ax[0].plot(*p, 'o', color='purple' if t else 'lightgray', ms=10 if t else 6)
        if t: ax[0].annotate(f"{i}{j}{i-j+off}", p + [0.08, 0.08], fontsize=7)
ax[0].set_title(f"Triple points (purple, {len(triple)}) vs a-b-only crossings (grey)\nlabels = a b c indices")
ax[0].set_aspect('equal'); ax[0].axis('off')
ax2 = fig.add_subplot(1, 2, 2, projection='3d'); ax[1].remove()
I_, J_, K_ = np.array(triple).T
ax2.scatter(I_, J_, K_, c='purple', s=40)
ax2.set_xlabel('a index i'); ax2.set_ylabel('b index j'); ax2.set_zlabel('c index k')
ax2.set_title("Tensor support: a plane k = i - j + 2\n(the convolution / correlation tensor)")
plt.tight_layout(); plt.savefig('/home/rachel/AIWork/work/trigrid_analysis.png', dpi=130)
print("saved figure")
