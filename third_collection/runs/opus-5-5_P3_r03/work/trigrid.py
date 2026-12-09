"""
Tri-grid (triangular-lattice) crossbar explorations.

Three families of wires: a (down-right diagonals), b (horizontal), c (up-right diagonals).
In a triangular lattice the three families are concurrent: every crossing of an a-line
and a b-line also has exactly one c-line through it, with index
        c = a - b + k        (k = offset; k=(N-1)/2 gives Rachel's hexagonal patch)

Model L (linear): each vertex has three ordinary 2-terminal memristors in a "delta":
    G_ab between a and b, G_bc between b and c, G_ca between c and a.
Model M (multiplicative): each vertex has a gate-tunable 3-terminal device
    (memtransistor-like) whose a->b conductance is W_ab * g(V_c), g linear.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(1)
N = 5
k = (N - 1) // 2

# ---------- geometry ----------
verts = [(a, b, a - b + k) for a in range(N) for b in range(N) if 0 <= a - b + k < N]
print(f"N={N} lines per family, hexagonal patch -> {len(verts)} triple-junctions "
      f"(a square N x N crossbar would have {N*N})")

# ---------- Model L: linear delta network, nodal analysis ----------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gca = np.zeros((N, N))
for a, b, c in verts:
    Gab[a, b] = rng.uniform(1, 10)   # microsiemens, arbitrary
    Gbc[b, c] = rng.uniform(1, 10)
    Gca[c, a] = rng.uniform(1, 10)

# Full 3N x 3N conductance Laplacian, node order [a0..aN-1, b0.., c0..]
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
Adj = np.zeros((3 * N, 3 * N))
Adj[A, B] = Gab; Adj[B, C] = Gbc; Adj[C, A] = Gca
Adj = Adj + Adj.T
Lap = np.diag(Adj.sum(1)) - Adj

x = rng.uniform(-1, 1, N)            # input voltages on a-lines

# (1) everything clamped: a driven, b and c at virtual ground (TIAs)
V = np.concatenate([x, np.zeros(N), np.zeros(N)])
I = -(Lap @ V)                        # current flowing INTO each TIA
print("\n(1) a driven, b & c virtual ground:")
print("   I_b == Gab^T x ?", np.allclose(I[B], Gab.T @ x))
print("   I_c == Gca   x ?", np.allclose(I[C], Gca @ x))

# (2) c-lines left floating: physics solves KCL on c for free
#     Schur complement -> effective a->b map = Gab^T + Gbc Dc^-1 Gca
known = np.r_[0:2 * N]; free = np.r_[2 * N:3 * N]
Vk = np.concatenate([x, np.zeros(N)])
Vc = np.linalg.solve(Lap[np.ix_(free, free)], -Lap[np.ix_(free, known)] @ Vk)
Vfull = np.concatenate([Vk, Vc])
Ib_float = -(Lap @ Vfull)[B]
Dc = np.diag(Gbc.sum(0) + Gca.sum(1))
pred = Gab.T @ x + Gbc @ np.linalg.solve(Dc, Gca @ x)
print("\n(2) c floating:")
print("   I_b == (Gab^T + Gbc Dc^-1 Gca) x ?", np.allclose(Ib_float, pred))

# ---------- Model M: gated 3-terminal devices ----------
W = np.zeros((N, N))
for a, b, c in verts:
    W[a, b] = rng.uniform(0.2, 1.0)
z = rng.uniform(0, 1, N)              # gate voltages on c-lines (normalised)

# (3) drive a with x, gate with z on c, read b at virtual ground
Ib = np.zeros(N)
for a, b, c in verts:
    Ib[b] += W[a, b] * z[c] * x[a]
T = np.zeros((N, N, N))               # the equivalent 3-tensor
for a, b, c in verts:
    T[a, b, c] = W[a, b]
print("\n(3) gated device: I_b = sum_a W_ab x_a z_(a-b+k)")
print("   equals einsum('abc,a,c->b', T, x, z)?", np.allclose(Ib, np.einsum('abc,a,c->b', T, x, z)))
print(f"   tensor has {np.count_nonzero(T)} nonzeros out of {N**3}  (a 'plane' through the cube)")

# (4) uniform weights + product-type device feeding c: c-lines sum the diagonals
#     of the outer product x y^T  ->  cross-correlation (convolution if c=a+b)
Nr = 5; kk = Nr - 1                   # rhombus patch so every (a,b) exists
xr, yr = rng.uniform(-1, 1, Nr), rng.uniform(-1, 1, Nr)
Ic = np.zeros(2 * Nr - 1)
for a in range(Nr):
    for b in range(Nr):
        Ic[a - b + kk] += xr[a] * yr[b]
print("\n(4) rhombus patch, product device, read c-lines:")
print("   I_c == np.correlate(x, y, 'full') ?", np.allclose(Ic, np.correlate(xr, yr, "full")))

# ---------- figure ----------
fig, ax = plt.subplots(1, 4, figsize=(17, 4.4))
s3 = np.sqrt(3) / 2
def pos(a, b):                        # a-lines go down-right, b horizontal
    return np.array([a - 0.5 * b, s3 * b])
for a, b, c in verts:
    p = pos(a, b)
    ax[0].plot(*p, "ko", ms=5)
    ax[0].annotate(f"{a}{b}|{c}", p + [0.05, 0.08], fontsize=7)
for i in range(N):
    pa = np.array([pos(i, b) for b in range(N) if 0 <= i - b + k < N])
    ax[0].plot(pa[:, 0], pa[:, 1], color="tab:red", lw=2, alpha=.5)
    pb = np.array([pos(a, i) for a in range(N) if 0 <= a - i + k < N])
    ax[0].plot(pb[:, 0], pb[:, 1], color="gold", lw=2, alpha=.7)
    pc = np.array([pos(a, b) for a, b, c in verts if c == i])
    ax[0].plot(pc[:, 0], pc[:, 1], color="tab:green", lw=2, alpha=.5)
ax[0].set_title("hexagonal tri-grid: labels 'ab|c'\nc = a - b + 2 at every junction")
ax[0].set_aspect("equal"); ax[0].axis("off")
for axi, M, t in [(ax[1], Gab, "G_ab (a×b)"), (ax[2], Gca.T, "G_ac (a×c)"), (ax[3], Gbc, "G_bc (b×c)")]:
    axi.imshow(M > 0, cmap="Purples")
    axi.set_title(t + "\nbanded support in a hexagon")
    axi.set_xticks(range(N)); axi.set_yticks(range(N))
plt.tight_layout()
plt.savefig("trigrid_structure.png", dpi=130)
print("\nsaved trigrid_structure.png")
