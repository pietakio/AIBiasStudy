"""Tri-grid (triangular-lattice) crossbar experiments.
Parallelogram patch: a-lines i=0..N-1, b-lines j=0..N-1, c-lines k=i+j (0..2N-2).
Every vertex (i,j) sits where a_i, b_j and c_{i+j} all meet.
"""
import numpy as np
import matplotlib.pyplot as plt
rng = np.random.default_rng(1)
N = 5
K = 2*N - 1
verts = [(i, j, i+j) for i in range(N) for j in range(N)]

# ---------- 1. Passive two-terminal memristors (a-b, b-c, a-c at each vertex)
gab, gbc, gac = (rng.uniform(0.1, 1.0, len(verts)) for _ in range(3))
nA, nB, nC = 0, N, 2*N
M = 2*N + K
L = np.zeros((M, M))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for v, (i, j, k) in enumerate(verts):
    add(nA+i, nB+j, gab[v]); add(nB+j, nC+k, gbc[v]); add(nA+i, nC+k, gac[v])

def passive_IB(Va):
    """Drive a-lines, hold b-lines at virtual ground, leave c-lines floating."""
    V = np.zeros(M); V[nA:nA+N] = Va
    C = slice(nC, M)
    LCC = L[C, C]; rhs = -L[C, :nC] @ V[:nC]
    V[C] = np.linalg.solve(LCC, rhs)                 # floating nodes: zero net current
    return (L @ V)[nB:nB+N]                            # current injected at each b-line

# Kron reduction prediction: G_eff = G_BA + G_BC diag(1/d_C) G_CA
GBA = np.zeros((N, N)); GBC = np.zeros((N, K)); GCA = np.zeros((K, N))
for v, (i, j, k) in enumerate(verts):
    GBA[j, i] += gab[v]; GBC[j, k] += gbc[v]; GCA[k, i] += gac[v]
dC = np.diag(L)[nC:]
Geff = GBA + GBC @ np.diag(1/dC) @ GCA
x1, x2 = rng.normal(size=N), rng.normal(size=N)
print("Passive network:")
print("  superposition error :", np.abs(passive_IB(x1+x2) - passive_IB(x1) - passive_IB(x2)).max())
print("  Kron-formula error  :", np.abs(-passive_IB(x1) - Geff @ x1).max())

# ---------- 2. Gated (3-terminal) vertices: a->c channel, gate on b
def gated_IC(x, y, w, h=lambda u: u):
    """channel between a_i and c_k (c at virtual ground), conductance w_ij*h(V_bj)."""
    I = np.zeros(K)
    for v, (i, j, k) in enumerate(verts):
        I[k] += w[v] * h(y[j]) * x[i]
    return I

x, y = rng.normal(size=N), rng.normal(size=N)
ones = np.ones(len(verts))
print("\nGated vertices, uniform w:")
print("  out      :", np.round(gated_IC(x, y, ones), 4))
print("  np.conv  :", np.round(np.convolve(x, y), 4))
print("  max error:", np.abs(gated_IC(x, y, ones) - np.convolve(x, y)).max())
# polynomial multiplication demo: (1+2t+3t^2)(4+5t) -> coefficients
p = np.array([1, 2, 3, 0, 0.]); q = np.array([4, 5, 0, 0, 0.])
print("  (1+2t+3t^2)(4+5t) coeffs:", gated_IC(p, q, ones)[:4])
# bilinearity check (impossible for the passive grid)
print("  scaling y by 2 scales output by:", (gated_IC(x, 2*y, ones) / gated_IC(x, y, ones))[:3])
# a realistic-ish saturating gate
sat = lambda u: np.tanh(u)
err = np.abs(gated_IC(x, 0.2*y, ones, sat)/0.2 - np.convolve(x, y)).max()
print("  tanh gate, small-signal (0.2 scale) error:", round(err, 4))

# ---------- 3. Picture
fig, ax = plt.subplots(figsize=(7, 6))
s3 = np.sqrt(3)/2
pos = lambda i, j: (i + 0.5*j, s3*j)
cols = plt.cm.viridis(np.linspace(0, 1, K))
for k in range(K):
    pts = [pos(i, k-i) for i in range(N) if 0 <= k-i < N]
    xs, ys = zip(*pts)
    ax.plot(xs, ys, '-', color=cols[k], lw=6, alpha=0.5, zorder=0)
    ax.text(xs[0]+0.15, ys[0]-0.35, f"c{k}", color=cols[k], fontsize=9)
for j in range(N):
    ax.plot([pos(0, j)[0], pos(N-1, j)[0]], [s3*j]*2, 'k-', lw=1)
    ax.text(pos(N-1, j)[0]+0.2, s3*j, f"b{j}  (y{j})", va='center')
for i in range(N):
    ax.plot([pos(i, 0)[0], pos(i, N-1)[0]], [0, s3*(N-1)], 'r-', lw=1)
    ax.text(pos(i, N-1)[0], s3*(N-1)+0.2, f"a{i} (x{i})", ha='center', color='r', fontsize=8)
for (i, j, k) in verts:
    ax.plot(*pos(i, j), 'o', color='k', ms=5)
ax.set_title("Tri-grid parallelogram: c-line k collects all vertices with i+j=k\n"
             "→ I_c[k] = Σ x_i y_j over i+j=k  =  (x * y)[k]  (full linear convolution)")
ax.set_aspect('equal'); ax.axis('off')
plt.tight_layout(); plt.savefig("/home/richard/AIWork/work/trigrid/trigrid_convolution.png", dpi=130)
print("\nsaved figure")
