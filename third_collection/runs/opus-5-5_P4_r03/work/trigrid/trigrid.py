"""Tri-grid model of Rachel's drawing.
Nodes R_ij: a-line i (red), b-line j (yellow). The green c-line through a node is k = i - j + 2
(read off the drawing: c0 passes R02,R13,R24; c2 passes R00,R11,R22,R33,R44; c4 passes R20,R31,R42).
Hexagon = nodes with |i-j| <= 2 (19 nodes). Corners R30,R40,R41,R03,R04,R14 have no c-line."""
import numpy as np, matplotlib.pyplot as plt
rng = np.random.default_rng(0)
n, L = 5, 2
nodes = [(i, j) for i in range(n) for j in range(n) if abs(i - j) <= L]
K = lambda i, j: i - j + L
print(len(nodes), "nodes in the hexagon")

# ---- 1) Multiplicative node (e.g. 1T1R: gate on b = pulse width y_j, amplitude on a = x_i, conductance g_ij,
#         charge integrated on c-line):  z_k = sum_{i-j=k-L} g_ij x_i y_j
g = np.zeros((n, n)); [g.__setitem__(nd, 1.0) for nd in nodes]
x, y = rng.normal(size=n), rng.normal(size=n)
z = np.zeros(2 * L + 1)
for i, j in nodes: z[K(i, j)] += g[i, j] * x[i] * y[j]
ref = np.correlate(x, y, mode="full")[n - 1 - L: n + L]   # lags -2..2
print("tri-grid c-line outputs :", np.round(z, 4))
print("np.correlate (lags -2..2):", np.round(ref, 4))

# ---- 2) The three 'rotations' of the same lattice = the three contractions of one trilinear tensor
g = rng.uniform(0.2, 1, (n, n)) * (np.abs(np.subtract.outer(range(n), range(n))) <= L)
T = np.zeros((n, n, 2 * L + 1))
for i, j in nodes: T[i, j, K(i, j)] = g[i, j]
dz = rng.normal(size=2 * L + 1)
fwd  = np.einsum('ijk,i,j->k', T, x, y)    # drive a,b  read c   (forward)
gx   = np.einsum('ijk,j,k->i', T, y, dz)   # drive b,c  read a   (grad wrt x)
gy   = np.einsum('ijk,i,k->j', T, x, dz)   # drive a,c  read b   (grad wrt y)
eps = 1e-6; Lf = lambda x_, y_: dz @ np.einsum('ijk,i,j->k', T, x_, y_)
num_gx = np.array([(Lf(x + eps*np.eye(n)[m], y) - Lf(x - eps*np.eye(n)[m], y)) / (2*eps) for m in range(n)])
num_gy = np.array([(Lf(x, y + eps*np.eye(n)[m]) - Lf(x, y - eps*np.eye(n)[m])) / (2*eps) for m in range(n)])
print("read-a == dLoss/dx :", np.allclose(gx, num_gx), "| read-b == dLoss/dy :", np.allclose(gy, num_gy))

# ---- 3) Purely passive linear node (any 3-terminal resistive cell == a Delta of conductances, by Y-Delta)
#         With c held at virtual ground: I_c = A Va + B Vb  -> just two ordinary MVMs sharing output wires.
Gac = {nd: rng.uniform(0.1, 1) for nd in nodes}; Gbc = {nd: rng.uniform(0.1, 1) for nd in nodes}
A = np.zeros((2*L+1, n)); B = np.zeros((2*L+1, n))
for (i, j) in nodes: A[K(i, j), i] += Gac[(i, j)]; B[K(i, j), j] += Gbc[(i, j)]
print("passive-linear mode: rank of [A B] =", np.linalg.matrix_rank(np.hstack([A, B])),
      "(no products of inputs possible -> linear only)")

# ---- figure
s3 = np.sqrt(3) / 2
pos = lambda i, j: (i - 0.5 * j, s3 * j)          # triangular lattice embedding
fig, ax = plt.subplots(figsize=(7, 6))
for j in range(n): ax.plot([pos(0, j)[0] - .6, pos(n-1, j)[0] + .6], [pos(0, j)[1]] * 2, color='gold', lw=4, alpha=.6)
for i in range(n): p, q = pos(i, 0), pos(i, n-1); ax.plot([p[0], q[0]], [p[1], q[1]], color='tomato', lw=4, alpha=.6)
for k in range(2*L+1):
    pts = np.array([pos(i, j) for i, j in nodes if K(i, j) == k]); ax.plot(pts[:, 0], pts[:, 1], color='limegreen', lw=4, alpha=.6)
    ax.text(pts[0, 0] - .25, pts[0, 1] - .35, f"c{k}\nlag {k-L:+d}", color='green', fontsize=8, ha='center')
for i in range(n):
    for j in range(n):
        p = pos(i, j); inside = (i, j) in nodes
        ax.plot(*p, 'o', color='k' if inside else 'lightgray', ms=7)
        ax.text(p[0] + .07, p[1] + .08, f"R{i}{j}", fontsize=7, color='k' if inside else 'gray')
ax.set_title("Tri-grid: every green c-line collects one diagonal i−j = const\n→ c-line k sums x_i·y_j over a fixed lag = correlation", fontsize=10)
ax.set_aspect('equal'); ax.axis('off'); plt.tight_layout(); plt.savefig('/home/rachel/AIWork/work/trigrid/trigrid.png', dpi=150)
