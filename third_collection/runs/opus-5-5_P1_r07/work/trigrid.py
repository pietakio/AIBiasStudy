"""Tri-grid (triangular 3-family crossbar) exploration.
1) geometry: which (a_i, b_j) crossings also carry a c-line?
2) linear passive devices (star/Y or delta) -> network response
3) multiplicative 3-terminal device -> what the c-lines compute
"""
import numpy as np, itertools as it
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
rng = np.random.default_rng(0)
N = 5
s3 = np.sqrt(3)
# unit normals of the three families (b horizontal, a falls to the right, c rises to the right)
na, nb, nc = np.array([s3/2, .5]), np.array([0., 1.]), np.array([s3/2, -.5])
# offsets chosen to reproduce the sketch: R00 sits on c2, R02 on c0, R20 on c4
alpha = lambda i: i            # a_i : na.p = i
beta  = lambda j: j            # b_j : nb.p = j
gamma = lambda k: k - 2        # c_k : nc.p = k-2   (na - nc = nb  =>  i - (k-2) = j)
def meet(n1, o1, n2, o2): return np.linalg.solve(np.array([n1, n2]), [o1, o2])

triples, doubles = {}, []
for i, j in it.product(range(N), range(N)):
    p = meet(na, alpha(i), nb, beta(j))
    hits = [k for k in range(N) if abs(nc @ p - gamma(k)) < 1e-9]
    (triples.__setitem__((i, j), hits[0]) if hits else doubles.append((i, j)))
print("triple points:", len(triples), " a-b crossings with no c-line:", doubles)
assert all(k == i - j + 2 for (i, j), k in triples.items())
print("rule verified: c-index k = i - j + 2  (pairs need |i-j|<=2 -> banded)")

# ---------- 2) linear passive: star (Y) of 3 memristors at each triple point ----------
nodes = [f"a{i}" for i in range(N)] + [f"b{j}" for j in range(N)] + [f"c{k}" for k in range(N)]
idx = {n: m for m, n in enumerate(nodes)}
T = list(triples.items())
M = len(nodes) + len(T)                        # wires + floating star centres
Lfull = np.zeros((M, M))
def add(u, v, g):
    Lfull[u, u] += g; Lfull[v, v] += g; Lfull[u, v] -= g; Lfull[v, u] -= g
gY = {}
for t, ((i, j), k) in enumerate(T):
    ctr = len(nodes) + t
    g = rng.uniform(1e-5, 1e-4, 3); gY[(i, j)] = g
    add(idx[f"a{i}"], ctr, g[0]); add(idx[f"b{j}"], ctr, g[1]); add(idx[f"c{k}"], ctr, g[2])
# Kron-reduce away star centres -> 15x15 terminal response  I = L V
W, H = slice(0, len(nodes)), slice(len(nodes), M)
L = Lfull[W, W] - Lfull[W, H] @ np.linalg.solve(Lfull[H, H], Lfull[H, W])
print("\nlinear case: L symmetric:", np.allclose(L, L.T), "| rows sum to 0:", np.allclose(L.sum(1), 0),
      "| off-diagonals <= 0:", (L - np.diag(np.diag(L)) <= 1e-18).all())
# Y->Delta: pairwise conductances g_ab = ga*gb/(ga+gb+gc) reproduce the same L
Ld = np.zeros_like(L)
for (i, j), k in T:
    ga, gb, gc = gY[(i, j)]; S = ga + gb + gc
    for (u, v, g) in [(f"a{i}", f"b{j}", ga*gb/S), (f"a{i}", f"c{k}", ga*gc/S), (f"b{j}", f"c{k}", gb*gc/S)]:
        u, v = idx[u], idx[v]; Ld[u, u] += g; Ld[v, v] += g; Ld[u, v] -= g; Ld[v, u] -= g
print("star == delta (Y-Delta) :", np.allclose(L, Ld))
# read c-lines at virtual ground while driving a and b: I_c = -(L_ca Va + L_cb Vb)
Va, Vb = rng.uniform(0, .2, N), rng.uniform(0, .2, N)
V = np.r_[Va, Vb, np.zeros(N)]
Ic = (L @ V)[2*N:]
Ic2 = (L @ np.r_[2*Va, Vb, np.zeros(N)])[2*N:]
print("superposition holds (output linear in Va, no Va*Vb term):",
      np.allclose(Ic2 - Ic, (L @ np.r_[Va, 0*Vb, np.zeros(N)])[2*N:]))
print("band pattern of G_ab (1 = device exists):\n", (np.abs(L[:N, N:2*N]) > 0).astype(int))

# ---------- 3) multiplicative device: FET in triode, gate=a_i, drain=b_j, source=c_k ----------
# I ~ w_ij * (Va_i - Vth) * Vb_j   (Vth offset removable with a reference column)
def c_currents(x, y, w, tri):
    out = np.zeros(max(tri.values()) + 1)
    for (i, j), k in tri.items(): out[k] += w[i, j] * x[i] * y[j]
    return out
x, y = rng.normal(size=N), rng.normal(size=N)
# full rhombus (every a-b crossing is a triple point; needs 2N-1 c-lines)
rh = {(i, j): i - j + N - 1 for i in range(N) for j in range(N)}
print("\nmultiplicative, rhombus, w=1: c-lines == np.correlate(x, y, 'full'):",
      np.allclose(c_currents(x, y, np.ones((N, N)), rh), np.correlate(x, y, "full")))
print("  ...and with b-lines indexed in reverse it is convolution:",
      np.allclose(c_currents(x, y[::-1], np.ones((N, N)), rh), np.convolve(x, y)))
print("your hexagon, w=1: lags -2..+2 only ->", np.allclose(
      c_currents(x, y, np.ones((N, N)), triples), np.correlate(x, y, "full")[N-3:N+2]))

# ---------- figure ----------
fig, ax = plt.subplots(figsize=(7, 6.5))
t = np.linspace(-9, 9, 2)
for n, off, col, lab in [(na, alpha, "tab:red", "a"), (nb, beta, "gold", "b"), (nc, gamma, "tab:green", "c")]:
    d = np.array([-n[1], n[0]])
    for q in range(N):
        P = n * off(q) + np.outer(t, d); ax.plot(*P.T, color=col, lw=1.5, alpha=.8)
for (i, j), k in triples.items():
    p = meet(na, i, nb, j); ax.plot(*p, "ko", ms=6)
    ax.annotate(f"({i},{j},{k})", p, (4, 4), textcoords="offset points", fontsize=7)
for (i, j) in doubles:
    p = meet(na, i, nb, j); ax.plot(*p, "o", mfc="w", mec="k", ms=6)
ax.set_xlim(-3.5, 6.5); ax.set_ylim(-1.5, 5.5); ax.set_aspect("equal")
ax.set_title("Tri-grid: filled = triple point (i,j,k) with k=i-j+2; open = a-b only")
plt.tight_layout(); plt.savefig("trigrid_geometry.png", dpi=150)
