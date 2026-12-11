"""Tri-grid (three wire families a, b, c on a triangular lattice) -- quick checks.

Geometry taken from Richard's sketch: N=5 wires per family, triple points at
sites (i, j) = (a index, b index), and the c wire through that site is
k = i - j + (N-1)/2.  The hexagon is exactly the set |i - j| <= (N-1)/2.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5
H = (N - 1) // 2
sites = [(i, j) for i in range(N) for j in range(N) if abs(i - j) <= H]
kof = lambda i, j: i - j + H
print(f"triple points in hexagon: {len(sites)}  (full a-b grid would be {N*N})")

# ---------- 1. linear two-terminal memristors between every pair at each site
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j in sites:
    k = kof(i, j)
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)

def laplacian(Gab, Gbc, Gac):
    Z = np.zeros((N, N))
    A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
    return np.diag(A.sum(1)) - A          # currents injected = Y @ V

Y = laplacian(Gab, Gbc, Gac)
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
Va = rng.normal(size=N)

# (i) drive a, hold b and c at virtual ground: two mat-vecs at once
V = np.zeros(3 * N); V[a] = Va
I = Y @ V
print("grounded b,c:  I_b == -Gab^T Va :", np.allclose(I[b], -Gab.T @ Va),
      "| I_c == -Gac^T Va :", np.allclose(I[c], -Gac.T @ Va))

# (ii) drive a, FLOAT b (no net current), read c at virtual ground
Vb = np.linalg.solve(Y[b, b], -Y[b, a] @ Va)          # KCL on floating wires
V[b] = Vb
Ic = (Y @ V)[c]
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
pred = -(Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va
print("floating b:    I_c == -(Gac^T + Gbc^T Db^-1 Gab^T) Va :", np.allclose(Ic, pred))
print("               max |KCL residual| on b:", np.abs((Y @ V)[b]).max())

# ---------- 2. multiplicative three-terminal node: gate=a, drain=b, source=c
x = rng.normal(size=N); y = rng.normal(size=N)
z = np.zeros(N)
for i, j in sites:
    z[kof(i, j)] += x[i] * y[j]
full = np.correlate(x, y, mode="full")        # lags -(N-1)..(N-1)
central = full[(N - 1) - H:(N - 1) + H + 1]
print("ideal bilinear nodes: c currents == cross-correlation, central lags:",
      np.allclose(z, central))

# ---------- 3. same thing with a square-law FET in triode, incl. offsets
kn, Vt, V0 = 1.0, 0.5, 1.2                     # V0 = gate bias
def fet(vg, vd, vs=0.0):
    vds = vd - vs
    return kn * ((vg - vs - Vt) * vds - 0.5 * vds ** 2)
def c_currents(xs, ys, amp_g=0.2, amp_d=0.1):
    out = np.zeros(N)
    for i, j in sites:
        out[kof(i, j)] += fet(V0 + amp_g * xs[i], amp_d * ys[j])
    return out
xn, yn = x / np.abs(x).max(), y / np.abs(y).max()
single = c_currents(xn, yn)
diff = c_currents(xn, yn) - c_currents(-xn, yn)        # two-phase readout
ideal = np.zeros(N)
for i, j in sites:
    ideal[kof(i, j)] += xn[i] * yn[j]
scale = 2 * kn * 0.2 * 0.1
print("FET single-shot  rel. error:", np.linalg.norm(single / (scale / 2) - ideal) / np.linalg.norm(ideal))
print("FET differential rel. error:", np.linalg.norm(diff / scale - ideal) / np.linalg.norm(ideal))

# ---------- 4. figure
fig, ax = plt.subplots(1, 2, figsize=(12, 5.2))
e_b = np.array([1.0, 0.0]); e_a = np.array([0.5, np.sqrt(3) / 2])   # lattice basis
pos = {(i, j): i * e_b + j * (e_a - e_b) + j * 0 for i, j in sites}
pos = {(i, j): np.array([i - 0.5 * j, j * np.sqrt(3) / 2]) for i, j in sites}
cols = plt.cm.viridis(np.linspace(0.05, 0.95, N))
def line(pts, **kw):
    pts = np.array(sorted(pts, key=lambda p: (p[1], p[0])))
    d = pts[-1] - pts[0]; d = d / np.linalg.norm(d)
    p0, p1 = pts[0] - 0.9 * d, pts[-1] + 0.9 * d
    ax[0].plot([p0[0], p1[0]], [p0[1], p1[1]], **kw); return p0, p1
for i in range(N):
    p0, p1 = line([pos[s] for s in sites if s[0] == i], color="#e0506a", lw=2, alpha=.8, zorder=1)
    ax[0].text(*(p1 + [-.1, .12]), f"$a_{i}$", color="#e0506a", fontsize=11, ha="center")
for j in range(N):
    p0, p1 = line([pos[s] for s in sites if s[1] == j], color="#c9a500", lw=2, alpha=.8, zorder=1)
    ax[0].text(*(p1 + [.22, -.05]), f"$b_{j}$", color="#a08400", fontsize=11, ha="center")
for k in range(N):
    p0, p1 = line([pos[s] for s in sites if kof(*s) == k], color="#3aa655", lw=2, alpha=.8, zorder=1)
    ax[0].text(*(p0 + [-.1, -.22]), f"$c_{k}$", color="#3aa655", fontsize=11, ha="center")
for (i, j), p in pos.items():
    ax[0].scatter(*p, s=420, color=cols[kof(i, j)], edgecolor="k", zorder=3)
    ax[0].text(*p, f"{i}{j}", ha="center", va="center", fontsize=8, color="w", zorder=4, weight="bold")
ax[0].set_title("Site (i, j) sits on c-wire  k = i − j + 2\n(node colour = which c wire collects it)")
ax[0].set_aspect("equal"); ax[0].axis("off")

lags = np.arange(-(N - 1), N)
ax[1].bar(lags, full, color="#cccccc", label="full cross-correlation of x and y (numpy)")
ax[1].plot(np.arange(-H, H + 1), z, "o", ms=11, color="#3aa655", label="tri-grid c-wire currents (ideal product nodes)")
ax[1].plot(np.arange(-H, H + 1), diff / scale * np.abs(x).max() * np.abs(y).max(), "x", ms=11, mew=2.5,
           color="k", label="triode-FET nodes, two-phase differential readout")
ax[1].axhline(0, color="k", lw=.6); ax[1].set_xlabel("lag  i − j"); ax[1].set_ylabel("output")
ax[1].set_title("Hexagon = central lags of the correlation"); ax[1].legend(fontsize=8.5, loc="best")
plt.tight_layout(); plt.savefig("tri_grid.png", dpi=140)
print("saved tri_grid.png")
