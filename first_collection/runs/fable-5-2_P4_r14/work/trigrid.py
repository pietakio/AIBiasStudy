"""Tri-grid (three wire families) resistive network: checks and a geometry figure.

Labelling follows Rachel's sketch: a_i (red), b_j (yellow, horizontal), c_k (green),
N = 5 wires per family, triple points where k = i - j + 2.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5
OFF = (N - 1) // 2

# ---------- 1. Site counting in the triple-point (triangular) geometry ----------
sites = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
print(f"a-b crossings: {N*N},  triple points (a,b,c all meet): {len(sites)}")
cube = [(i, j, k) for i in range(N) for j in range(N) for k in range(N) if i + j + k == 3 * OFF]
print(f"lattice points of the {N}x{N}x{N} cube on the plane i+j+k={3*OFF}: {len(cube)}")


# ---------- 2. Full tripartite network (kagome geometry), linear devices ----------
def laplacian(Gab, Gbc, Gac):
    """3N x 3N nodal conductance matrix, node order [a | b | c]."""
    n = Gab.shape[0]
    Z = np.zeros((n, n))
    W = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
    return np.diag(W.sum(1)) - W


Gab, Gbc, Gac = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))
L = laplacian(Gab, Gbc, Gac)
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
va = rng.uniform(-1, 1, N)

# Mode "fan-out": drive A, B and C at virtual ground. Current INTO each grounded wire:
V = np.concatenate([va, np.zeros(2 * N)])
I = -L @ V
print("\nfan-out  : I_b == Gab^T va ?", np.allclose(I[B], Gab.T @ va),
      "| I_c == Gac^T va ?", np.allclose(I[C], Gac.T @ va))

# Mode "hidden layer": drive A, FLOAT B (Kirchhoff: zero net current), C at virtual ground.
vb = np.linalg.solve(L[B, B], -L[B, A] @ va)           # B settles by itself
V = np.concatenate([va, vb, np.zeros(N)])
Ic = -(L @ V)[C]
Db = np.diag(Gab.sum(0) + Gbc.sum(1))                   # total conductance on each b wire
Geff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("floating : I_c == (Gac^T + Gbc^T Db^-1 Gab^T) va ?", np.allclose(Ic, Geff @ va))
print("           net current into floating b wires:", np.abs((L @ V)[B]).max())
skip, through = np.linalg.norm(Gac.T @ va), np.linalg.norm(Ic - Gac.T @ va)
print(f"           |direct A->C term| = {skip:.3f},  |A->B->C term| = {through:.3f}")


# ---------- 3. Triple-point geometry with a Y of three conductances at each site ----------
# Each site has a private internal node joined to a_i, b_j, c_k by ga, gb, gc.
nS = len(sites)
g = rng.uniform(0.1, 1.0, (nS, 3))
M = 3 * N + nS
Ly = np.zeros((M, M))
for s, (i, j, k) in enumerate(sites):
    for leg, wire in enumerate((i, N + j, 2 * N + k)):
        c = g[s, leg]
        n1, n2 = wire, 3 * N + s
        Ly[n1, n1] += c; Ly[n2, n2] += c; Ly[n1, n2] -= c; Ly[n2, n1] -= c
T, S = slice(0, 3 * N), slice(3 * N, M)
Lred = Ly[T, T] - Ly[T, S] @ np.linalg.solve(Ly[S, S], Ly[S, T])   # eliminate internal nodes

Gab_y, Gbc_y, Gac_y = (np.zeros((N, N)) for _ in range(3))
for s, (i, j, k) in enumerate(sites):
    ga, gb, gc = g[s]; tot = ga + gb + gc
    Gab_y[i, j] = ga * gb / tot; Gbc_y[j, k] = gb * gc / tot; Gac_y[i, k] = ga * gc / tot
print("\nY sites  : network == tripartite network with star-delta conductances ?",
      np.allclose(Lred, laplacian(Gab_y, Gbc_y, Gac_y)))
print("           nonzeros per block:", [(m > 0).sum() for m in (Gab_y, Gbc_y, Gac_y)],
      f"(vs {N*N} each in the kagome layout)")


# ---------- 4. Triple points with a MULTIPLYING 3-terminal element ----------
# I(site) = w_ij * a_i * b_j delivered to c_k (e.g. triode-region gated device: b = gate, a = drain).
a, b = rng.uniform(-1, 1, N), rng.uniform(-1, 1, N)
Ic = np.zeros(N)
for (i, j, k) in sites:
    Ic[k] += a[i] * b[j]                                 # uniform weights
xc = np.correlate(a, b, mode="full")[(N - 1) - OFF:(N - 1) + OFF + 1]
print("\nmultiply : I_c == cross-correlation of a and b at lags -2..2 ?", np.allclose(Ic, xc))


# ---------- Figure: triangular (triple points) vs kagome (pairwise only) ----------
d = [np.array([np.cos(t), np.sin(t)]) for t in np.deg2rad([-60, 0, 60])]   # a, b, c directions
nrm = [np.array([-v[1], v[0]]) for v in d]
cols = ["#e8455a", "#d9b300", "#3cae4c"]
names = ["a", "b", "c"]


def cross(p1, d1, p2, d2):
    t = np.linalg.solve(np.array([d1, -d2]).T, p2 - p1)
    return p1 + t[0] * d1


fig, axes = plt.subplots(1, 2, figsize=(12, 6.2))
for ax, shift, title in zip(axes, (0.0, 0.5),
                            ("Triangular: 19 triple points (filled), k = i − j + 2\n+ 18 leftover pairwise crossings (hollow)",
                             "Kagome (one family shifted ½ pitch): 75 pairwise crossings\n(three independent 5×5 matrices)")):
    offs = [np.arange(N) - OFF, np.arange(N) - OFF, np.arange(N) - OFF + shift]
    offs[2] = -offs[2]
    base = [[o * n for o in offs[f]] for f, n in enumerate(nrm)]
    for f in range(3):
        for idx, p in enumerate(base[f]):
            e0, e1 = p - 4.3 * d[f], p + 4.3 * d[f]
            ax.plot(*zip(e0, e1), color=cols[f], lw=2.2, alpha=.85, zorder=1)
            tip = e0 if f != 1 else e1
            ax.text(*(tip + 0.28 * (tip - p) / 4.3), f"{names[f]}{idx}", color=cols[f],
                    ha="center", va="center", fontsize=10, weight="bold")
    hits = {}
    for f1, f2 in ((0, 1), (1, 2), (0, 2)):
        for p1 in base[f1]:
            for p2 in base[f2]:
                q = cross(p1, d[f1], p2, d[f2])
                key = tuple(np.round(q, 6) + 0.0)
                hits[key] = hits.get(key, 0) + 1
    for q, n in hits.items():
        ax.plot(*q, "o", ms=8 if n == 3 else 5.5, color="k", zorder=3, mfc="k" if n == 3 else "white")
    print(title.split(":")[0], "-> triple points:", sum(n == 3 for n in hits.values()),
          " pairwise-only crossings:", sum(n == 1 for n in hits.values()))
    ax.set_title(title, fontsize=11, pad=22)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-5.3, 5.3); ax.set_ylim(-4.6, 4.6)
fig.tight_layout()
fig.savefig("trigrid_geometries.png", dpi=140)
print("\nsaved trigrid_geometries.png")
