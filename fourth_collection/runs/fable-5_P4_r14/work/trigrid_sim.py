"""
Tri-grid (triangular) resistive network simulator.
Three wire families: a_i (i=0..N-1), b_j (j=0..N-1), c_k (k=0..2N-2),
with the triangular-lattice constraint: node (i,j) lies on a_i, b_j, c_{i+j}.

Device model ("delta" at each triple point): three pairwise conductances
  Gab[i,j] between a_i and b_j
  Gac[i,j] between a_i and c_{i+j}
  Gbc[i,j] between b_j and c_{i+j}
(A "star" of 2-3 devices to a shared via is equivalent by Y-Delta transform.)
"""
import numpy as np

np.random.seed(0)
N = 5
Nc = 2 * N - 1          # number of c-lines (anti-diagonals)
n_nodes = N + N + Nc    # wire-rail nodes: a:0..4, b:5..9, c:10..18

def build_laplacian(Gab, Gac, Gbc):
    L = np.zeros((n_nodes, n_nodes))
    def add(p, q, g):
        L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
    for i in range(N):
        for j in range(N):
            k = i + j
            add(i,     N + j,      Gab[i, j])
            add(i,     2*N + k,    Gac[i, j])
            add(N + j, 2*N + k,    Gbc[i, j])
    return L

def solve(L, Va, Vb=None, Vc=None):
    """Fixed rails get given voltages; rails passed as None float. Returns (V, I_inflow)."""
    V = np.zeros(n_nodes); fixed = np.zeros(n_nodes, bool)
    V[:N] = Va; fixed[:N] = True
    if Vb is not None: V[N:2*N] = Vb; fixed[N:2*N] = True
    if Vc is not None: V[2*N:]  = Vc; fixed[2*N:]  = True
    f = ~fixed
    if f.any():
        V[f] = np.linalg.solve(L[np.ix_(f, f)], -L[np.ix_(f, fixed)] @ V[fixed])
    I_in = -(L @ V)   # current flowing INTO each rail from the network
    return V, I_in

# random programmed conductances (arbitrary units)
Gab = np.random.uniform(0.1, 1.0, (N, N))
Gac = np.random.uniform(0.1, 1.0, (N, N))
Gbc = np.random.uniform(0.1, 1.0, (N, N))
L = build_laplacian(Gab, Gac, Gbc)
x = np.random.uniform(-1, 1, N)

print("=" * 70)
print("MODE 1: drive a with x; b and c at virtual ground -> DUAL READOUT")
V, I = solve(L, x, Vb=np.zeros(N), Vc=np.zeros(Nc))
Ib, Ic = I[N:2*N], I[2*N:]
y_pred = Gab.T @ x                                   # ordinary MVM on b-rails
z_pred = np.array([sum(Gac[i, k - i] * x[i] for i in range(N)
                       if 0 <= k - i < N) for k in range(Nc)])  # diagonal sums on c-rails
print("  I_b == A^T x        ?", np.allclose(Ib, y_pred))
print("  I_c == diag-sums(x) ?", np.allclose(Ic, z_pred))

print("=" * 70)
print("MODE 2: program Gac[i,j] = h[j]  ->  c-rails output CONVOLUTION x*h")
h = np.array([0.5, -0.2, 0.8, 0.1, -0.4])
Gac2 = np.tile(h, (N, 1))
L2 = build_laplacian(Gab, Gac2, Gbc)
V, I = solve(L2, x, Vb=np.zeros(N), Vc=np.zeros(Nc))
Ic2 = I[2*N:]
conv = np.convolve(x, h)
print("  I_c == np.convolve(x, h) ?", np.allclose(Ic2, conv))
print("  I_c  =", np.round(Ic2, 4))
print("  conv =", np.round(conv, 4))

print("=" * 70)
print("MODE 3: drive a with x AND c with z; read b -> FUSED  y = A^T x + B z")
z = np.random.uniform(-1, 1, Nc)
V, I = solve(L, x, Vb=np.zeros(N), Vc=z)
Ib3 = I[N:2*N]
y3_pred = Gab.T @ x + np.array([sum(Gbc[i, j] * z[i + j] for i in range(N))
                                for j in range(N)])
print("  I_b == A^T x + B z ?", np.allclose(Ib3, y3_pred))

print("=" * 70)
print("MODE 4: c-rails FLOATING -> lateral coupling along diagonals")
V, I = solve(L, x, Vb=np.zeros(N), Vc=None)
Ib4 = I[N:2*N]
Vc_float = V[2*N:]
# closed form: each floating c_k settles to the conductance-weighted mean of
# the inputs on its diagonal, then feeds back into b through Gbc:
Vc_pred = np.array([
    sum(Gac[i, k - i] * x[i] for i in range(N) if 0 <= k - i < N) /
    sum(Gac[i, k - i] + Gbc[i, k - i] for i in range(N) if 0 <= k - i < N)
    for k in range(Nc)])
y4_pred = Gab.T @ x + np.array([sum(Gbc[i, j] * Vc_pred[i + j] for i in range(N))
                                for j in range(N)])
print("  V_c(float) == weighted diagonal pooling of x ?", np.allclose(Vc_float, Vc_pred))
print("  I_b == A^T x + (diag-pooled feedback)        ?", np.allclose(Ib4, y4_pred))

# ---------------------------------------------------------------- figure
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.2))

# left: the lattice, in Richard's highlighter colors
u = np.array([0.5, -np.sqrt(3) / 2])   # step in i
v = np.array([1.0, 0.0])               # step in j
P = {(i, j): i * u + j * v for i in range(N) for j in range(N)}
for i in range(N):   # a-lines (red/pink)
    pts = np.array([P[(i, 0)], P[(i, N - 1)]])
    ax1.plot(pts[:, 0], pts[:, 1], color="#ff6b81", lw=5, alpha=0.6, zorder=1)
for j in range(N):   # b-lines (yellow)
    pts = np.array([P[(0, j)], P[(N - 1, j)]])
    ax1.plot(pts[:, 0], pts[:, 1], color="#f7c948", lw=5, alpha=0.8, zorder=1)
for k in range(Nc):  # c-lines (green)
    nodes = [(i, k - i) for i in range(N) if 0 <= k - i < N]
    pts = np.array([P[t] for t in [nodes[0], nodes[-1]]])
    lw, al = (6, 0.9) if k == 4 else (4, 0.45)
    ax1.plot(pts[:, 0], pts[:, 1], color="#52c462", lw=lw, alpha=al, zorder=2)
for (i, j), p in P.items():
    ax1.plot(*p, "ko", ms=7, zorder=3)
ax1.annotate("c-line k=4 reads the\nanti-diagonal  i+j=4", xy=P[(2, 2)],
             xytext=(2.6, -0.4), fontsize=10,
             arrowprops=dict(arrowstyle="->"))
ax1.set_title("Tri-grid: every crossing is a TRIPLE point\n(a$_i$, b$_j$, c$_k$ meet iff  i+j = k)")
ax1.set_aspect("equal"); ax1.axis("off")

# right: convolution readout check
kk = np.arange(Nc)
ax2.bar(kk - 0.18, Ic2, width=0.36, label="tri-grid c-rail currents (KCL solve)",
        color="#52c462")
ax2.bar(kk + 0.18, conv, width=0.36, label="np.convolve(x, h)", color="#555")
ax2.set_xlabel("c-line index k"); ax2.set_ylabel("current / value")
ax2.set_title("Mode 2: the third wire family computes x ∗ h natively")
ax2.legend(); ax2.grid(alpha=0.3)

fig.tight_layout()
fig.savefig("/home/richard/AIWork/work/trigrid_modes.png", dpi=140)
print("saved figure: trigrid_modes.png")
