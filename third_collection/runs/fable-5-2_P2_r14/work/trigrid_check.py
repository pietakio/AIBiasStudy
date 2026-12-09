"""Numerical checks for the tri-grid (three wire families a, b, c) memristor array.

Index convention read off the drawing: node R_ij sits on wires a_i and b_j;
wire c_k passes through it when k = i - j + 2 and 0 <= k <= 4.
Ideal (zero-resistance) wires are assumed throughout.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5
OFF = (N - 1) // 2
triples = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
pair_only = [(i, j) for i in range(N) for j in range(N) if not 0 <= i - j + OFF < N]
print(f"triple points: {len(triples)}, a-b-only crossings: {len(pair_only)}")

A, B, C = 0, N, 2 * N  # offsets of the wire families in the 15-terminal vector


def laplacian(edges, n):
    L = np.zeros((n, n))
    for p, q, g in edges:
        L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
    return L


def kron_reduce(L, keep):
    """Eliminate floating nodes (zero net current): Schur complement."""
    drop = [n for n in range(L.shape[0]) if n not in keep]
    return L[np.ix_(keep, keep)] - L[np.ix_(keep, drop)] @ np.linalg.solve(
        L[np.ix_(drop, drop)], L[np.ix_(drop, keep)])


# ---- 1. Delta nodes: three independent two-terminal devices per triple point
Gab = np.zeros((N, N)); Gac = np.zeros((N, N)); Gbc = np.zeros((N, N))
for i, j, k in triples:
    Gab[i, j], Gac[i, k], Gbc[j, k] = rng.uniform(0.1, 1.0, 3)
edges = []
for i, j, k in triples:
    edges += [(A + i, B + j, Gab[i, j]), (A + i, C + k, Gac[i, k]), (B + j, C + k, Gbc[j, k])]
Y = laplacian(edges, 3 * N)
ia, ib, ic = [list(range(o, o + N)) for o in (A, B, C)]

x, y = rng.normal(size=N), rng.normal(size=N)

V = np.zeros(3 * N); V[ia] = x                      # drive a; b, c at virtual ground
I = Y @ V
print("fan-out   I_b = Gab^T x and I_c = Gac^T x :",
      np.allclose(-I[ib], Gab.T @ x), np.allclose(-I[ic], Gac.T @ x))

V = np.zeros(3 * N); V[ia] = x; V[ib] = y           # drive a and b; read c
I = Y @ V
print("fan-in    I_c = Gac^T x + Gbc^T y          :", np.allclose(-I[ic], Gac.T @ x + Gbc.T @ y))

Yred = kron_reduce(Y, ia + ic)                       # float b
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Teff = Gac.T + Gbc.T @ np.linalg.solve(Db, Gab.T)
print("b floating  I_c = (Gac^T + Gbc^T Db^-1 Gab^T) x :", np.allclose(-Yred[N:, :N], Teff))

# feedback solver: c wires are amplifier summing nodes, amplifier outputs drive b
yb = -np.linalg.solve(Gbc.T, Gac.T @ x)
print("feedback  Gac^T x + Gbc^T V_b = 0 solved, cond(Gbc) = %.1f, eig(Gbc^T) real parts: %s"
      % (np.linalg.cond(Gbc), np.round(np.linalg.eigvals(Gbc.T).real, 3)))

# ---- 2. Star nodes: three arms to a floating centre node; Y-Delta equivalence
ga, gb, gc = (rng.uniform(0.1, 1.0, len(triples)) for _ in range(3))
edges_star, edges_delta = [], []
for n, (i, j, k) in enumerate(triples):
    ctr = 3 * N + n
    edges_star += [(A + i, ctr, ga[n]), (B + j, ctr, gb[n]), (C + k, ctr, gc[n])]
    s = ga[n] + gb[n] + gc[n]
    edges_delta += [(A + i, B + j, ga[n] * gb[n] / s), (A + i, C + k, ga[n] * gc[n] / s),
                    (B + j, C + k, gb[n] * gc[n] / s)]
Ystar = kron_reduce(laplacian(edges_star, 3 * N + len(triples)), list(range(3 * N)))
print("star nodes reduce to the delta network       :", np.allclose(Ystar, laplacian(edges_delta, 3 * N)))

# ---- 3. One state variable per node (symmetric star): c wires read diagonals
G = np.zeros((N, N))
for i, j, k in triples:
    G[i, j] = rng.uniform(0.1, 1.0)
edges_sym = []
for i, j, k in triples:
    edges_sym += [(A + i, B + j, G[i, j] / 3), (A + i, C + k, G[i, j] / 3), (B + j, C + k, G[i, j] / 3)]
Ysym = laplacian(edges_sym, 3 * N)
V = np.zeros(3 * N); V[ia] = 1.0; V[ib] = 1.0        # all a, b at 1 V; c at ground
Ic = -(Ysym @ V)[ic]
diag_sums = np.array([np.trace(G, offset=-(k - OFF)) for k in range(N)])
print("I_c[k] = (2/3) * (sum of k-th diagonal of G)  :", np.allclose(Ic, 2 / 3 * diag_sums),
      "| c_2 reads trace(G):", np.isclose(Ic[OFF], 2 / 3 * np.trace(G)))

# rank of the one-shot 'projection' measurements of the 19 node values
P = np.zeros((3 * N, len(triples)))
for n, (i, j, k) in enumerate(triples):
    P[A + i, n] = P[B + j, n] = P[C + k, n] = 1
print("independent projections: 2 families -> %d, 3 families -> %d (of %d unknowns)"
      % (np.linalg.matrix_rank(P[:2 * N]), np.linalg.matrix_rank(P), len(triples)))

# ---- 4. Multiplicative three-terminal node: I(node) = w_ij * x_i * y_j into c_k
Ic = np.zeros(N)
for i, j, k in triples:
    Ic[k] += x[i] * y[j]
full = np.correlate(x, y, mode="full")               # lags -(N-1) .. N-1
print("bilinear node -> I_c = cross-correlation(x, y), lags -2..2 :",
      np.allclose(Ic, full[(N - 1) - OFF:(N - 1) + OFF + 1]))

# cyclic wiring k = (i + j) mod N -> circular convolution, all N^2 pairs used
Icyc = np.zeros(N)
for i in range(N):
    for j in range(N):
        Icyc[(i + j) % N] += x[i] * y[j]
print("cyclic wiring -> circular convolution (FFT check)           :",
      np.allclose(Icyc, np.fft.ifft(np.fft.fft(x) * np.fft.fft(y)).real))

# ---- figure: index structure
h = np.sqrt(3) / 2
pos = lambda i, j: (i - j / 2, j * h)
fig, ax = plt.subplots(figsize=(8, 7))
ext = 1.6
for i in range(N):   # a wires, direction (-1/2, h)
    p0, p1 = np.array(pos(i, 0)), np.array(pos(i, N - 1))
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    ax.plot(*zip(p0 - ext * d, p1 + ext * d), color="crimson", lw=2, zorder=1)
    ax.text(*(p1 + (ext + 0.25) * d), f"$a_{i}$", color="crimson", ha="center", fontsize=12)
for j in range(N):   # b wires, horizontal
    p0, p1 = np.array(pos(0, j)), np.array(pos(N - 1, j))
    ax.plot([p0[0] - 0.6, p1[0] + ext], [p0[1], p1[1]], color="goldenrod", lw=2, zorder=1)
    ax.text(p1[0] + ext + 0.25, p1[1], f"$b_{j}$", color="darkgoldenrod", va="center", fontsize=12)
for k in range(N):   # c wires, direction (1/2, h)
    pts = [pos(i, j) for i, j, kk in triples if kk == k]
    p0, p1 = np.array(min(pts, key=lambda p: p[1])), np.array(max(pts, key=lambda p: p[1]))
    d = np.array([0.5, h])
    ax.plot(*zip(p0 - ext * d, p1 + 0.6 * d), color="seagreen", lw=2, zorder=1)
    ax.text(*(p0 - (ext + 0.25) * d), f"$c_{k}$", color="seagreen", ha="center", va="center", fontsize=12)
for i, j, k in triples:
    ax.plot(*pos(i, j), "o", color="black", ms=17, zorder=2)
    ax.text(*pos(i, j), f"{i}{j}{k}", color="white", ha="center", va="center", fontsize=7, zorder=3)
for i, j in pair_only:
    ax.plot(*pos(i, j), "o", mfc="white", mec="black", ms=17, zorder=2)
    ax.text(*pos(i, j), f"{i}{j}", ha="center", va="center", fontsize=7, zorder=3)
ax.set_title("Tri-grid index structure: node label = (i j k), with k = i - j + 2\n"
             "filled: triple points (19); open: a-b-only crossings (6)", fontsize=11)
ax.set_aspect("equal"); ax.axis("off")
fig.savefig("/home/rachel/AIWork/work/trigrid_indices.png", dpi=150, bbox_inches="tight")
