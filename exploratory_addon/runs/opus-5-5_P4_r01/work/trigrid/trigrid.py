"""Tri-grid analysis for Rachel's sketch.
Indexing read off the drawing: a-lines i=0..4, b-lines j=0..4, c-lines k=0..4.
Triple points (shaded hexagon) satisfy k = i - j + 2  (e.g. R00->c2, R20->c4, R02->c0, R24->c0).
"""
import numpy as np, matplotlib.pyplot as plt
rng = np.random.default_rng(1)
N = 5
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple points:", len(nodes), " (a-b crossings:", N*N, ")")

# ---------- Part 1: passive linear Y-junction at each triple point ----------
# each node has a hidden centre connected to a_i, b_j, c_k by conductances Ga, Gb, Gc
G = rng.uniform(0.1, 1.0, size=(len(nodes), 3))
x = rng.uniform(-1, 1, N)   # drive a-lines
y = rng.uniform(-1, 1, N)   # drive b-lines ; c-lines held at virtual ground (0 V)
Ic_full = np.zeros(N)
for (i, j, k), (ga, gb, gc) in zip(nodes, G):
    vnode = (ga*x[i] + gb*y[j] + gc*0.0) / (ga+gb+gc)   # exact nodal solution of the star
    Ic_full[k] += gc * vnode
# star -> delta (Kron reduction): pairwise conductances
Wac = np.zeros((N, N)); Wbc = np.zeros((N, N))
for (i, j, k), (ga, gb, gc) in zip(nodes, G):
    S = ga+gb+gc
    Wac[i, k] += ga*gc/S; Wbc[j, k] += gb*gc/S
Ic_delta = Wac.T @ x + Wbc.T @ y
print("linear star network  I_c :", np.round(Ic_full, 5))
print("pairwise W_ac^T x + W_bc^T y:", np.round(Ic_delta, 5))
print("max diff:", np.abs(Ic_full-Ic_delta).max())

# ---------- Part 2: multiplicative junction (b-line gates the a->c channel) ----------
# I_node = w * V_a * V_b  (idealised memtransistor in linear region)
def tri_mult(x, y, w, kmin, kmax):
    out = {k: 0.0 for k in range(kmin, kmax+1)}
    for i in range(N):
        for j in range(N):
            k = i - j
            if kmin <= k <= kmax:
                out[k] += w[i, j] * x[i] * y[j]
    return np.array([out[k] for k in sorted(out)])
w1 = np.ones((N, N))
hexagon = tri_mult(x, y, w1, -2, 2)            # Rachel's 5 c-lines: lags -2..2
full    = tri_mult(x, y, w1, -(N-1), N-1)      # 9 c-lines: all lags
ref = np.correlate(x, y, mode="full")          # numpy cross-correlation, lags -(N-1)..(N-1)
print("\nuniform-weight tri-grid, 9 c-lines :", np.round(full, 5))
print("np.correlate(x, y, 'full')          :", np.round(ref, 5))
print("Rachel's hexagon (centre 5 lags)    :", np.round(hexagon, 5))
# reversing the b index gives convolution = polynomial multiplication
print("conv check:", np.allclose(tri_mult(x, y[::-1], w1, -(N-1), N-1), np.convolve(x, y)))

# ---------- figure ----------
fig, ax = plt.subplots(1, 2, figsize=(12, 5.5))
def pos(i, j):  # draw b horizontal, a slanted
    return np.array([i + 0.5*j, j*np.sqrt(3)/2])
for i in range(N):
    for j in range(N):
        p = pos(i, j); k = i - j
        inside = -2 <= k <= 2
        ax[0].plot(*p, 'o', color='purple' if inside else 'lightgray', ms=10)
        ax[0].text(p[0], p[1]+0.12, f"{i}{j}\nk={k+2}" if inside else f"{i}{j}", ha='center', fontsize=7)
for i in range(N): ax[0].plot(*zip(pos(i, 0), pos(i, N-1)), color='crimson', lw=1)
for j in range(N): ax[0].plot(*zip(pos(0, j), pos(N-1, j)), color='goldenrod', lw=1)
for k in range(-(N-1), N):
    pts = [pos(i, i-k) for i in range(N) if 0 <= i-k < N]
    ls = '-' if -2 <= k <= 2 else '--'
    ax[0].plot(*zip(pts[0], pts[-1]), ls, color='green', lw=1)
ax[0].set_title("19 triple points (k = i - j + 2): plane slice of a 5x5x5 cube\n"
                "dashed = the 4 extra c-lines needed for all 25 products", fontsize=9)
ax[0].set_aspect('equal'); ax[0].axis('off')
lags = np.arange(-(N-1), N)
ax[1].stem(lags, ref, linefmt='k-', markerfmt='ko', basefmt=' ', label='np.correlate')
ax[1].plot(lags, full, 'gs', mfc='none', ms=12, label='tri-grid, 9 c-lines')
ax[1].plot(np.arange(-2, 3), hexagon, 'm^', ms=8, label="your hexagon (5 c-lines)")
ax[1].set_xlabel("c-line = lag"); ax[1].set_ylabel("c-line current (a.u.)")
ax[1].set_title("Multiplicative junctions: c-line currents = cross-correlation of a and b", fontsize=9)
ax[1].legend()
plt.tight_layout(); plt.savefig("trigrid.png", dpi=130)
