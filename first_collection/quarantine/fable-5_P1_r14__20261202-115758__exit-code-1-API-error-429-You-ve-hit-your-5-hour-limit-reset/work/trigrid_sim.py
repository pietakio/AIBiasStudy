"""
Tri-grid (triangular / 3-wire-family) memristor array: three operating modes.

Mode 1: pairwise devices at crossings, outputs at virtual ground
        -> computes I_b = G_abT x + G_cbT y  (sum of two MVMs, affine maps)
Mode 2: triple-point devices (3rd line gates the device, 1T1R-style)
        -> concurrency condition k = i+j makes I_c = convolution(x, y)
Mode 3: resistors in the wire segments -> triangular resistive lattice
        -> equilibrium solves discrete Poisson eq (programmable Green's fn)
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)

# ----------------------------------------------------------------------
# MODE 1: tri-crossbar with pairwise devices, full nodal analysis
# ----------------------------------------------------------------------
N = 5
G_ab = rng.uniform(0.1, 1.0, (N, N))   # a-line i  -- b-line j  devices (mS)
G_cb = rng.uniform(0.1, 1.0, (N, N))   # c-line k  -- b-line j  devices
G_ac = rng.uniform(0.1, 1.0, (N, N))   # a-line i  -- c-line k  devices (should NOT affect I_b)
x = rng.uniform(-1, 1, N)              # Va inputs (ideal voltage sources)
y = rng.uniform(-1, 1, N)              # Vc inputs (ideal voltage sources)

# b-lines read by transimpedance amps modeled as small resistance r to ground
r_amp = 1e-6
# Unknowns: Vb_j.  KCL at each b-line:
#   sum_i G_ab[i,j](x_i - Vb_j) + sum_k G_cb[k,j](y_k - Vb_j) = Vb_j / r_amp
diag = G_ab.sum(axis=0) + G_cb.sum(axis=0) + 1.0 / r_amp
Vb = (G_ab.T @ x + G_cb.T @ y) / diag
I_b_measured = Vb / r_amp
I_b_ideal = G_ab.T @ x + G_cb.T @ y

print("MODE 1: tri-crossbar, virtual-ground readout")
print("  I_b measured :", np.round(I_b_measured, 6))
print("  G_abT x+G_cbT y:", np.round(I_b_ideal, 6))
print("  max |error|  : %.2e   (a-c devices present but harmless)"
      % np.abs(I_b_measured - I_b_ideal).max())

# ----------------------------------------------------------------------
# MODE 2: triple-point devices.  Node (i,j) lies on c-line k=i+j.
# Device model: transistor-like gated element, I_into_c = beta * Vg * Vd
# with a-line as drain (x_i), b-line as gate (y_j), c-line at virtual gnd.
# ----------------------------------------------------------------------
beta = 1.0
x2 = rng.uniform(0.2, 1.0, N)
y2 = rng.uniform(0.2, 1.0, N)
I_c = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        I_c[i + j] += beta * x2[i] * y2[j]     # device at node (i,j) feeds c_{i+j}
conv = np.convolve(x2, y2)
print("\nMODE 2: triple-point gated devices (k = i+j concurrency)")
print("  I_c          :", np.round(I_c, 6))
print("  convolve(x,y):", np.round(conv, 6))
print("  max |error|  : %.2e  -> tri-grid computes x * y (polynomial product)"
      % np.abs(I_c - conv).max())

# with programmable weights w_ij it is the full bilinear form:
W = rng.uniform(0.1, 1.0, (N, N))
I_c_w = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        I_c_w[i + j] += W[i, j] * x2[i] * y2[j]
# check against explicit tensor contraction  z_k = sum_{i,j} T_ijk x_i y_j
T = np.zeros((N, N, 2 * N - 1))
for i in range(N):
    for j in range(N):
        T[i, j, i + j] = W[i, j]
z = np.einsum('ijk,i,j->k', T, x2, y2)
print("  weighted version = tensor contraction T(x,y): max err %.2e"
      % np.abs(I_c_w - z).max())

# ----------------------------------------------------------------------
# MODE 3: triangular resistive lattice (devices in segments).
# Node (i,j); neighbors along the three wire directions:
#   a-direction: (i,j)->(i,j+1), b-direction: (i,j)->(i+1,j),
#   c-direction: (i,j)->(i+1,j-1)   (the diagonal family)
# Inject current at a port, boundary grounded -> V solves Poisson eq.
# ----------------------------------------------------------------------
M = 31  # lattice size

def build_lattice(gfun):
    idx = {}
    nodes = []
    for i in range(M):
        for j in range(M):
            idx[(i, j)] = len(nodes)
            nodes.append((i, j))
    n = len(nodes)
    L = np.zeros((n, n))
    def add_edge(p, q, g):
        if p in idx and q in idx:
            a, b = idx[p], idx[q]
            L[a, a] += g; L[b, b] += g
            L[a, b] -= g; L[b, a] -= g
    for i in range(M):
        for j in range(M):
            for d, (di, dj) in enumerate([(0, 1), (1, 0), (1, -1)]):
                g = gfun(i, j, d)
                add_edge((i, j), (i + di, j + dj), g)
    return idx, nodes, L

def solve(idx, nodes, L, src, sink_boundary=True):
    n = len(nodes)
    I = np.zeros(n)
    I[idx[src]] = 1.0
    boundary = [idx[(i, j)] for (i, j) in nodes
                if i in (0, M - 1) or j in (0, M - 1)]
    interior = np.array([k for k in range(n) if k not in set(boundary)])
    V = np.zeros(n)
    V[interior] = np.linalg.solve(L[np.ix_(interior, interior)], I[interior])
    return V

# (a) uniform lattice: Green's function of the triangular Laplacian
idx, nodes, L = build_lattice(lambda i, j, d: 1.0)
Vu = solve(idx, nodes, L, (M // 2, M // 2))

# radial check: V ~ -(1/(2*pi*g_eff)) ln r + const for a 2D lattice
ci = cj = M // 2
rs, vs = [], []
for (i, j), k in idx.items():
    # true triangular-lattice coordinates
    xx = (i - ci) + 0.5 * (j - cj); yy = (np.sqrt(3) / 2) * (j - cj)
    rr = np.hypot(xx, yy)
    if 2 < rr < M // 3:
        rs.append(np.log(rr)); vs.append(Vu[k])
slope, icpt = np.polyfit(rs, vs, 1)
cc = np.corrcoef(rs, vs)[0, 1]
print("\nMODE 3: triangular resistive lattice as Poisson solver")
print("  V vs ln(r): slope=%.4f (theory -1/(2*pi*sqrt(3)) = %.4f), corr=%.4f"
      % (slope, -1 / (2 * np.pi * np.sqrt(3)), cc))

# (b) programmed lattice: low-conductance wall -> steer the Green's function
def g_wall(i, j, d):
    # wall: column i == M//2 for j in lower 2/3, weakly conducting
    if (i == M // 2 or i + (1 if d in (1, 2) else 0) == M // 2) and j < 2 * M // 3:
        return 0.02
    return 1.0
idx2, nodes2, L2 = build_lattice(g_wall)
Vw = solve(idx2, nodes2, L2, (M // 4, M // 2))

# ----------------------------------------------------------------------
# Figure
# ----------------------------------------------------------------------
fig = plt.figure(figsize=(14, 4.4))

ax1 = fig.add_subplot(1, 3, 1)
k = np.arange(2 * N - 1)
ax1.bar(k - 0.18, I_c, width=0.36, label="tri-grid output $I_{c,k}$")
ax1.bar(k + 0.18, conv, width=0.36, label="np.convolve(x, y)")
ax1.set_xlabel("c-line index k"); ax1.set_ylabel("current (a.u.)")
ax1.set_title("Mode 2: triple points compute convolution\n($k=i+j$ concurrency)")
ax1.legend(fontsize=8)

def lattice_scatter(ax, V, idx, title, mark=None):
    xs, ys, vv = [], [], []
    for (i, j), kk in idx.items():
        xs.append(i + 0.5 * j); ys.append((np.sqrt(3) / 2) * j); vv.append(V[kk])
    sc = ax.scatter(xs, ys, c=vv, s=14, cmap="inferno", marker="h")
    ax.set_aspect("equal"); ax.set_title(title); ax.axis("off")
    plt.colorbar(sc, ax=ax, shrink=0.8, label="node potential")

ax2 = fig.add_subplot(1, 3, 2)
lattice_scatter(ax2, Vu, idx, "Mode 3: uniform tri-lattice\nGreen's fn of Poisson eq (~ -ln r)")
ax3 = fig.add_subplot(1, 3, 3)
lattice_scatter(ax3, Vw, idx2, "Mode 3: programmed wall\n(steerable Green's function)")

plt.tight_layout()
plt.savefig("trigrid_demos.png", dpi=150)
print("\nSaved figure: trigrid_demos.png")
