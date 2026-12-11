"""
Tri-grid (three line families on a triangular lattice) -- numerical exploration.

Geometry from the sketch: N = 2m-1 lines per family (a, b, c).
Triple points (i, j, k) satisfy  k = i - j + (m-1),  0 <= i,j,k < N.
For N = 5 that gives the 19-node hexagon in the drawing.

Case A: passive two-terminal memristors at each triple point (delta or star)
        -> the whole thing is a resistor network: I = L V (graph Laplacian).
Case B: three-terminal multiplicative device (memtransistor / FeFET),
        channel a->b, gate on c:  I_ab = beta * V_c * V_a  (idealised)
        -> output on b is a weighted cross-correlation of V_a and V_c.
"""
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
m = 3
N = 2 * m - 1


def triple_points(N, m):
    return [(i, j, i - j + m - 1) for i in range(N) for j in range(N)
            if 0 <= i - j + m - 1 < N]


nodes = triple_points(N, m)
print(f"N = {N} lines per family, {len(nodes)} triple points "
      f"(formula (3N^2+1)/4 = {(3*N**2+1)//4}; plain crossbar has N^2 = {N**2})")

# ---------------------------------------------------------------- Case A
# line index in the 3N-vector:  a_i -> i, b_j -> N+j, c_k -> 2N+k
A, B, C = (lambda i: i), (lambda j: N + j), (lambda k: 2 * N + k)
Gab, Gac, Gbc = np.zeros((N, N)), np.zeros((N, N)), np.zeros((N, N))
L = np.zeros((3 * N, 3 * N))


def add_edge(L, p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g


for (i, j, k) in nodes:
    gab, gac, gbc = rng.uniform(1e-6, 1e-4, 3)       # siemens
    Gab[i, j], Gac[i, k], Gbc[j, k] = gab, gac, gbc
    add_edge(L, A(i), B(j), gab)
    add_edge(L, A(i), C(k), gac)
    add_edge(L, B(j), C(k), gbc)


def solve(L, fixed, Vfixed):
    """fixed: indices held at given voltages (sources / virtual grounds);
    all other lines float (zero net current). Returns full V and I."""
    free = np.setdiff1d(np.arange(L.shape[0]), fixed)
    V = np.zeros(L.shape[0]); V[fixed] = Vfixed
    if len(free):
        V[free] = np.linalg.solve(L[np.ix_(free, free)],
                                  -L[np.ix_(free, fixed)] @ Vfixed)
    return V, L @ V          # I = current injected into each line


Va = rng.uniform(-0.2, 0.2, N)
a_idx, b_idx, c_idx = np.arange(N), N + np.arange(N), 2 * N + np.arange(N)

# A1: drive a, hold b and c at virtual ground -> two banded MVMs at once
V, I = solve(L, np.r_[a_idx, b_idx, c_idx], np.r_[Va, np.zeros(2 * N)])
print("\nA1  a driven, b & c grounded:")
print("    I_b == -Gab^T Va ?", np.allclose(I[b_idx], -Gab.T @ Va))
print("    I_c == -Gac^T Va ?", np.allclose(I[c_idx], -Gac.T @ Va))

# A2: drive a, ground b, let c FLOAT -> Schur complement (Kron reduction)
V, I = solve(L, np.r_[a_idx, b_idx], np.r_[Va, np.zeros(N)])
Dc = np.diag(Gac.sum(0) + Gbc.sum(0))
Geff = Gab + Gac @ np.linalg.inv(Dc) @ Gbc.T
print("\nA2  a driven, b grounded, c floating:")
print("    I_b == -(Gab + Gac Dc^-1 Gbc^T)^T Va ?",
      np.allclose(I[b_idx], -Geff.T @ Va))
print("    floating c voltages are conductance-weighted averages:",
      np.round(V[c_idx], 4))

# A3: star (Y) node of three memristors == delta with product conductances
ga, gb, gc = rng.uniform(1e-6, 1e-4, 3)
Ly = np.zeros((4, 4))
for p, g in zip(range(3), (ga, gb, gc)):
    add_edge(Ly, p, 3, g)
Vt = rng.uniform(-1, 1, 3)
_, Iy = solve(Ly, np.arange(3), Vt)
S = ga + gb + gc
Ld = np.zeros((3, 3))
add_edge(Ld, 0, 1, ga * gb / S); add_edge(Ld, 0, 2, ga * gc / S)
add_edge(Ld, 1, 2, gb * gc / S)
print("\nA3  star node == delta with G_xy = g_x g_y / (g_a+g_b+g_c) ?",
      np.allclose(Iy[:3], Ld @ Vt))

# ---------------------------------------------------------------- Case B
# gated node: current a_i -> b_j equals beta_ij * V_c[k] * V_a[i]
x = rng.uniform(-1, 1, N)     # on a-lines
y = rng.uniform(-1, 1, N)     # on c-lines (gates draw no DC current)
beta = np.ones((N, N))
Ib = np.zeros(N)
for (i, j, k) in nodes:
    Ib[j] += beta[i, j] * x[i] * y[k]
# reference: cross-correlation sum_i x_i y_{i+lag}, lag = (m-1) - j
full = np.correlate(y, x, mode="full")          # lags -(N-1)..(N-1)
lags = np.arange(-(N - 1), N)
ref = np.array([full[lags == (m - 1) - j][0] for j in range(N)])
print("\nB   gated tri-grid, beta = 1:")
print("    I_b == cross-correlation of (V_a, V_c) at lags",
      [(m - 1) - j for j in range(N)], "?", np.allclose(Ib, ref))

# full parallelogram variant: N x N a-b crossings + (2N-1) c-lines
y2 = rng.uniform(-1, 1, 2 * N - 1)
Ib2 = np.array([sum(x[i] * y2[i - j + N - 1] for i in range(N))
                for j in range(N)])
ref2 = np.correlate(y2, x, mode="valid")[::-1]
print("    parallelogram (N^2 nodes, 2N-1 gate lines) == 'valid' 1-D conv "
      "layer with a *dynamic* kernel ?", np.allclose(Ib2, ref2))

# ---------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 4, figsize=(17, 4.4))
# triangular-lattice position of the a_i / b_j crossing
P ={(i, j): np.array([i - 0.5 * j, np.sqrt(3) / 2 * j]) for i in range(N) for j in range(N)}
for i in range(N):
    p = np.array([P[(i, j)] for j in range(N)])
    ax[0].plot(p[:, 0], p[:, 1], color="tab:red", lw=1.5, alpha=.7)
for j in range(N):
    p = np.array([P[(i, j)] for i in range(N)])
    ax[0].plot(p[:, 0], p[:, 1], color="goldenrod", lw=1.5, alpha=.8)
for k in range(N):
    p = np.array([P[(i, j)] for (i, j, kk) in nodes if kk == k])
    p = p[np.argsort(p[:, 1])]
    ax[0].plot(p[:, 0], p[:, 1], color="tab:green", lw=1.5, alpha=.7)
for (i, j, k) in nodes:
    ax[0].plot(*P[(i, j)], "ko", ms=5)
    ax[0].annotate(f"{i}{j}{k}", P[(i, j)], xytext=(3, 3),
                   textcoords="offset points", fontsize=7)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title(f"{len(nodes)} triple points (i,j,k): k = i - j + {m-1}\n"
                "red=a, yellow=b, green=c")
for axx, G, t in zip(ax[1:], (Gab, Gac, Gbc),
                     ("G_ab support (band |i-j|<=2)",
                      "G_ac support (band)", "G_bc support (anti-band)")):
    axx.imshow(G > 0, cmap="Greys"); axx.set_title(t)
    axx.set_xticks(range(N)); axx.set_yticks(range(N))
plt.tight_layout()
plt.savefig("trigrid_structure.png", dpi=140)
print("\nsaved trigrid_structure.png")
