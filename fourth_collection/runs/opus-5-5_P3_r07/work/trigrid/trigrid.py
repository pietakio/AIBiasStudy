import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
n = 5; off = 2                      # from Richard's sketch: c-index k = i - j + 2
J = [(i, j, i-j+off) for i in range(n) for j in range(n) if 0 <= i-j+off < n]
print("triple junctions in hexagon:", len(J), "(3n^2-3n+1 for side 3 =", 3*9-9+1, ")")

# ---- (A) linear 2-terminal devices: whole thing is a graph Laplacian -> linear, pairwise only
rng = np.random.default_rng(0)
N = 3*n; idx = lambda fam, m: fam*n + m
L = np.zeros((N, N))
for i, j, k in J:
    for p, q in [(idx(0,i), idx(1,j)), (idx(1,j), idx(2,k)), (idx(2,k), idx(0,i))]:
        g = rng.uniform(0.1, 1); L[p,p]+=g; L[q,q]+=g; L[p,q]-=g; L[q,p]-=g
V = rng.normal(size=N)
I = L @ V
print("linearity check  L(2V) == 2 L(V):", np.allclose(L@(2*V), 2*I))
# floating c-lines -> effective a/b network = Schur complement (still linear)
ab, c = np.arange(2*n), np.arange(2*n, 3*n)
Leff = L[np.ix_(ab,ab)] - L[np.ix_(ab,c)] @ np.linalg.solve(L[np.ix_(c,c)], L[np.ix_(c,ab)])
print("Schur-complement Laplacian rows sum to 0:", np.allclose(Leff.sum(1), 0))

# ---- (B) gated (3-terminal) junctions: a_i -> c_k channel, gate on b_j
# memtransistor in linear regime: I = g_ij * (Vb_j - Vth) * Va_i, c-lines held at virtual ground
def tri_read(x, y, g, nc, off):
    Ic = np.zeros(nc)
    for i in range(len(x)):
        for j in range(len(y)):
            k = i - j + off
            if 0 <= k < nc: Ic[k] += g[i, j] * x[i] * y[j]
    return Ic
x, y = rng.normal(size=n), rng.normal(size=n)
# hexagon (5 c-lines): lags -2..2 only
hexa = tri_read(x, y, np.ones((n, n)), n, off)
full_corr = np.correlate(x, y, "full")            # lags -(n-1)..(n-1)
print("hexagon c-currents == central 5 lags of xcorr(x,y):", np.allclose(hexa, full_corr[n-1-off:n+off]))
# rhombus (all n^2 crossings, 2n-1 c-lines): full correlation; flip y -> polynomial multiplication
rh = tri_read(x, y[::-1], np.ones((n, n)), 2*n-1, n-1)
print("rhombus c-currents == full convolution (poly product):", np.allclose(rh[::-1], np.convolve(x, y)) or np.allclose(rh, np.convolve(x, y)))

# ---- figure of the geometry
fig, ax = plt.subplots(figsize=(7,6))
P = lambda i, j: np.array([i - 0.5*j, j*np.sqrt(3)/2])   # a_i, b_j crossing (triangular lattice)
for i, j, k in J:
    ax.plot(*P(i,j), "ko", ms=9)
    ax.annotate(f"{i}{j}\nk={k}", P(i,j)+[0.08,0.05], fontsize=7)
for m in range(n):
    s = np.array([P(m,j) for j in [-1, n]]); ax.plot(*s.T, color="tab:red", lw=2, alpha=.6)
    s = np.array([P(i,m) for i in [-1, n]]); ax.plot(*s.T, color="gold", lw=2, alpha=.8)
    s = np.array([P(i, i+off-m) for i in [-1, n+1]]); ax.plot(*s.T, color="tab:green", lw=2, alpha=.6)
ax.set_title("Tri-grid: red a_i, yellow b_j, green c_k with k = i - j + 2\n"
             "green lines = diagonals of the a×b matrix -> correlation readout")
ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(-3.5,5.5); ax.set_ylim(-1,4.5)
plt.savefig("trigrid_geometry.png", dpi=150, bbox_inches="tight")
