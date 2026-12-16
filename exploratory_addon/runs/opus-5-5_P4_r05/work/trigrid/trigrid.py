"""Tri-grid (triangular-lattice) memristor array -- exploratory model for Rachel's sketch.
Geometry read from the drawing: R_ij = crossing of a-line i and b-line j,
and the c-line through it is k = i - j + 2  (c lines run along the DIAGONALS of the a-b matrix).
"""
import numpy as np, matplotlib.pyplot as plt
rng = np.random.default_rng(1)
n = 5
# ---------- 1. geometry ----------
triple = [(i, j, i - j + 2) for i in range(n) for j in range(n) if 0 <= i - j + 2 < n]
print("a-b crossings:", n*n, " triple points (all three lines meet):", len(triple))
print("a-b crossings with NO c line:", [(i, j) for i in range(n) for j in range(n) if not 0 <= i-j+2 < n])

# ---------- 2. passive linear network: delta of 3 memristors per triple point ----------
# nodes: a0..a4, b0..b4, c0..c4
idx = lambda fam, m: {"a": 0, "b": n, "c": 2*n}[fam] + m
N = 3*n
Gab, Gbc, Gca = (np.zeros((n, n)) for _ in range(3))
for i in range(n):
    for j in range(n):
        Gab[i, j] = rng.uniform(1, 10)          # every a-b crossing has a device
for i, j, k in triple:
    Gbc[j, k] = rng.uniform(1, 10)
    Gca[k, i] = rng.uniform(1, 10)
L = np.zeros((N, N))
def edge(u, v, g):
    L[u, u] += g; L[v, v] += g; L[u, v] -= g; L[v, u] -= g
for i in range(n):
    for j in range(n): edge(idx("a", i), idx("b", j), Gab[i, j])
for i, j, k in triple:
    edge(idx("b", j), idx("c", k), Gbc[j, k]); edge(idx("c", k), idx("a", i), Gca[k, i])

# Drive a with x, hold b at virtual ground (0 V), let c FLOAT (no external current).
x = rng.uniform(0, 1, n)
A, B, C = range(0, n), range(n, 2*n), range(2*n, 3*n)
# Solve for floating c voltages: L_cc v_c = -(L_ca x + L_cb*0)
Lcc = L[np.ix_(C, C)]; Lca = L[np.ix_(C, A)]
vc = np.linalg.solve(Lcc, -Lca @ x)
v = np.zeros(N); v[list(A)] = x; v[list(C)] = vc
I_into_b = -(L @ v)[list(B)]   # current flowing out of b lines into virtual-ground amps
# Prediction: Kron reduction -> effective a->b matrix = Gab + Gac Dc^-1 Gcb
Gac = Gca.T; Gcb = Gbc.T
Dc = np.diag(Lcc.diagonal())
G_eff = Gab + Gac @ np.linalg.inv(Dc) @ Gcb
print("\nFloating c layer: measured b currents  ", np.round(I_into_b, 4))
print("Kron prediction  (Gab + Gac Dc^-1 Gcb)^T x", np.round(G_eff.T @ x, 4))
print("plain crossbar   Gab^T x               ", np.round(Gab.T @ x, 4))

# ---------- 3. multiplicative node (e.g. memtransistor, gate on one line) ----------
# I at node = G_ij * x_i * y_j, collected on c line k = i-j+2
y = rng.uniform(0, 1, n)
def read_c(G, x, y):
    z = np.zeros(n)
    for i, j, k in triple: z[k] += G[i, j] * x[i] * y[j]
    return z
z = read_c(np.ones((n, n)), x, y)
corr = np.array([sum(x[i]*y[i-(k-2)] for i in range(n) if 0 <= i-(k-2) < n) for k in range(n)])
print("\nMultiplicative nodes, G=1, read c:", np.round(z, 4))
print("cross-correlation lags -2..2     :", np.round(corr, 4))

# ---------- 4. figure ----------
fig, ax = plt.subplots(figsize=(7, 6.5))
s3 = np.sqrt(3)/2
# lattice coords: e1=(1,0) along b lines, e2=(-1/2, sqrt3/2) along a lines, so c lines (i-j const) run along e1+e2 at 60 deg
pos = lambda i, j: np.array([i - 0.5*j, s3*j])
for i in range(n):
    p = np.array([pos(i, j) for j in range(n)]); ax.plot(*p.T, color="crimson", lw=2, alpha=.7)
for j in range(n):
    p = np.array([pos(i, j) for i in range(n)]); ax.plot(*p.T, color="gold", lw=2, alpha=.9)
for k in range(n):
    p = np.array([pos(i, j) for i, j, kk in triple if kk == k]); ax.plot(*p.T, color="limegreen", lw=2, alpha=.8)
for i in range(n):
    for j in range(n):
        tp = 0 <= i - j + 2 < n
        ax.plot(*pos(i, j), "o", color="k" if tp else "w", mec="k", ms=9)
        ax.annotate(f"R{i}{j}", pos(i, j) + [0.07, 0.07], fontsize=8)
ax.set_title("Tri-grid: filled = triple point (a,b,c meet), hollow = a-b only\n"
             "red = a lines, yellow = b lines, green = c lines (k = i - j + 2)")
ax.set_aspect("equal"); ax.axis("off"); plt.tight_layout(); plt.savefig("trigrid_lattice.png", dpi=150)
print("\nsaved trigrid_lattice.png")
