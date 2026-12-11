import numpy as np, itertools
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5

# ---------- 1. Geometry: which (i,j,k) meet at a point? ----------
# three line families with unit normals at 120 degrees (they sum to zero)
ang = {'a': np.deg2rad(30), 'b': np.deg2rad(90), 'c': np.deg2rad(-30)}
u = np.array([1.0, 0.0]); v = np.array([-0.5, np.sqrt(3)/2])   # step along b-line, step along a-line
def P(i, j): return i*u + j*v
# c-lines run along u+v, so they are level sets of (i-j); Richard's labelling puts c2 on the long diagonal
triples = [(i, j, i-j+2) for i in range(N) for j in range(N) if 0 <= i-j+2 < N]
pairs_only = [(i, j) for i in range(N) for j in range(N) if not 0 <= i-j+2 < N]
print("triple points:", len(triples), " a-b crossings with no c wire:", pairs_only)

# ---------- 2. Linear two-terminal devices: stack a | M | b | M | c ----------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N))
for i, j, k in triples:
    Gab[i, j] = rng.uniform(0.1, 1); Gbc[j, k] = rng.uniform(0.1, 1)
# full nodal analysis on 15 wire nodes, order [a, b, c]
A = np.zeros((3*N, 3*N))
A[:N, N:2*N] = Gab; A[N:2*N, 2*N:] = Gbc; A = A + A.T
L = np.diag(A.sum(1)) - A
Va = rng.normal(size=N)
# drive a, ground c, float b
Lbb = L[N:2*N, N:2*N]; Lba = L[N:2*N, :N]
Vb = np.linalg.solve(Lbb, -Lba @ Va)
Ic_nodal = -(L[2*N:, N:2*N] @ Vb)                 # current arriving at grounded c wires
D = np.diag(Gab.sum(0) + Gbc.sum(1))
Ic_formula = Gbc.T @ np.linalg.inv(D) @ Gab.T @ Va
print("floating-b: nodal vs  Gcb D^-1 Gba Va  max err:", np.abs(Ic_nodal - Ic_formula).max())
print("rank of effective a->c matrix:", np.linalg.matrix_rank(Gbc.T @ np.linalg.inv(D) @ Gab.T))

# ---------- 3. Three-terminal (multiplying) node: current a<->b gated by c ----------
W = np.zeros((N, N))
for i, j, k in triples: W[i, j] = 1.0
b = rng.normal(size=N); c = rng.normal(size=N)
Ia = np.array([sum(W[i, j]*c[i-j+2]*b[j] for j in range(N) if 0 <= i-j+2 < N) for i in range(N)])
print("gated tri-grid vs np.convolve(b,c,'same') max err:", np.abs(Ia - np.convolve(b, c, 'same')).max())

# effective matrix seen by b is Toeplitz: G_ij = c[i-j+2]
G = np.array([[c[i-j+2] if 0 <= i-j+2 < N else 0 for j in range(N)] for i in range(N)])
print("Toeplitz (constant along diagonals):", all(np.allclose(np.diag(G, d), np.diag(G, d)[0]) for d in range(-2, 3)))

# one trilinear form, three computations
T = np.zeros((N, N, N))
for i, j, k in triples: T[i, j, k] = 1
a = rng.normal(size=N)
fwd  = np.einsum('ijk,j,k->i', T, b, c)   # conv output
back = np.einsum('ijk,i,k->j', T, a, c)   # transpose conv (backprop to input)
grad = np.einsum('ijk,i,j->k', T, a, b)   # kernel gradient
print("backprop = correlate:", np.allclose(back, np.correlate(a, c, 'same')),
      "| kernel grad = correlate:", np.allclose(grad, np.correlate(a, b, 'same')))

# full parallelogram (2N-1 c-lines): polynomial multiplication
p = rng.integers(-3, 4, N); q = rng.integers(-3, 4, N)
out = np.zeros(2*N-1)
for i in range(N):
    for j in range(N): out[i + j] += p[i]*q[j]      # node (i, N-1-j) sits on c-line i+j
print("poly multiply matches:", np.allclose(out, np.convolve(p, q)))

# ---------- figure ----------
fig, ax = plt.subplots(figsize=(8, 7))
ext = 2.2
da, db, dc = v, u, u+v
for i in range(N):
    p0 = P(i, -ext); p1 = P(i, N-1+ext); ax.plot(*zip(p0, p1), color='crimson', lw=2, zorder=1)
    ax.text(*(p1 + [-.1, .15]), f"a{i}", color='crimson', ha='center', fontsize=11)
for j in range(N):
    p0 = P(-ext, j) ; p1 = P(N-1+ext, j); ax.plot(*zip(p0, p1), color='goldenrod', lw=2, zorder=1)
    ax.text(*(p1 + [.25, 0]), f"b{j}", color='darkgoldenrod', va='center', fontsize=11)
for k in range(N):
    d = k-2                                    # i-j = d
    base = P(d, 0) if d >= 0 else P(0, -d)
    p0 = base - (ext)*dc ; p1 = base + (N-1-abs(d)+ext)*dc
    ax.plot(*zip(p0, p1), color='seagreen', lw=2, zorder=1)
    ax.text(*(p0 + [-.15, -.25]), f"c{k}", color='seagreen', ha='center', fontsize=11)
cmap = plt.cm.viridis
for i, j, k in triples:
    x, y = P(i, j); ax.scatter(x, y, s=520, color=cmap(k/4), edgecolor='k', zorder=3)
    ax.text(x, y, f"{i}{j}{k}", ha='center', va='center', color='w' if k < 3 else 'k', fontsize=9, zorder=4)
for i, j in pairs_only:
    x, y = P(i, j); ax.scatter(x, y, s=260, facecolor='white', edgecolor='gray', zorder=3)
    ax.text(x, y, f"{i}{j}", ha='center', va='center', color='gray', fontsize=8, zorder=4)
ax.set_aspect('equal'); ax.axis('off')
ax.set_title("Tri-grid node indices (i j k):  k = i − j + 2\nfilled = triple points (19), hollow = a–b crossings with no c wire (6)")
plt.tight_layout(); plt.savefig("trigrid_indices.png", dpi=140)
