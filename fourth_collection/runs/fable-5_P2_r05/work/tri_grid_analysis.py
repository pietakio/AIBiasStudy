"""
Analysis of a three-direction ("tri-grid") resistive array on a triangular lattice.

Interpretation A (devices at junctions): at each lattice point (i,j), three
conductances g_a, g_b, g_c form a star connecting the a-line (index i), the
b-line (index j), and the c-line (index k = i+j) to a common internal node.
a-lines and c-lines are driven with voltages; b-lines are held at virtual
ground by TIAs and their currents are read out.

Interpretation B (devices on lattice edges): programmable resistors sit on the
edges of a triangular mesh -> analog elliptic-PDE (Poisson) solver. We compare
the isotropy of the triangular mesh against a square mesh.

Outputs: console summary + tri_grid_analysis.png
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)

# ----------------------------------------------------------------------
# generic linear resistive network solver (dense, small networks)
# ----------------------------------------------------------------------
def solve_network(nnodes, edges, fixed):
    """edges: list of (n1, n2, g); fixed: dict node -> voltage.
    Returns node voltage vector V and conductance matrix G."""
    G = np.zeros((nnodes, nnodes))
    for a, b, g in edges:
        G[a, a] += g; G[b, b] += g
        G[a, b] -= g; G[b, a] -= g
    free = np.array([n for n in range(nnodes) if n not in fixed], dtype=int)
    fx   = np.array(list(fixed), dtype=int)
    Vf   = np.array([fixed[n] for n in fx])
    V = np.empty(nnodes)
    V[free] = np.linalg.solve(G[np.ix_(free, free)], -G[np.ix_(free, fx)] @ Vf)
    V[fx] = Vf
    return V, G

# ----------------------------------------------------------------------
# Part A: tri-grid with star junctions
# ----------------------------------------------------------------------
N  = 5                 # a-lines and b-lines
NC = 2 * N - 1         # c-lines (k = i + j = 0 .. 8)

class TriGrid:
    def __init__(self, ga, gb, gc, r_wire=1e-9):
        self.ga, self.gb, self.gc = ga, gb, gc
        gw = 1.0 / r_wire
        self.nodes = {}
        def nid(*key):
            if key not in self.nodes:
                self.nodes[key] = len(self.nodes)
            return self.nodes[key]
        edges = []
        # junction stars
        for i in range(N):
            for j in range(N):
                P = nid('P', i, j)
                edges.append((P, nid('A', i, j), ga[i, j]))   # a-line i, pos j
                edges.append((P, nid('B', j, i), gb[i, j]))   # b-line j, pos i
                edges.append((P, nid('C', i + j, i), gc[i, j]))  # c-line k, pos i
        # wire chains along each line
        for i in range(N):                       # a-lines
            for j in range(N - 1):
                edges.append((nid('A', i, j), nid('A', i, j + 1), gw))
        for j in range(N):                       # b-lines
            for i in range(N - 1):
                edges.append((nid('B', j, i), nid('B', j, i + 1), gw))
        for k in range(NC):                      # c-lines
            irange = range(max(0, k - N + 1), min(k, N - 1) + 1)
            il = list(irange)
            for t in range(len(il) - 1):
                edges.append((nid('C', k, il[t]), nid('C', k, il[t + 1]), gw))
        self.edges = edges
        # terminal nodes: drivers at one end, TIAs at far end of b-lines
        self.a_term = [self.nodes[('A', i, 0)] for i in range(N)]
        self.b_term = [self.nodes[('B', j, N - 1)] for j in range(N)]
        self.c_term = [self.nodes[('C', k, max(0, k - N + 1))] for k in range(NC)]

    def run(self, Va, Vc):
        fixed = {}
        for i in range(N):  fixed[self.a_term[i]] = Va[i]
        for j in range(N):  fixed[self.b_term[j]] = 0.0
        for k in range(NC): fixed[self.c_term[k]] = Vc[k]
        V, G = solve_network(len(self.nodes), self.edges, fixed)
        # current flowing into each TIA (virtual ground) from the network
        Ib = np.array([-(G @ V)[self.b_term[j]] for j in range(N)])
        return Ib

def extract_MN(grid):
    """probe with unit vectors to get Ib = M Va + Ncpl Vc"""
    M = np.zeros((N, N)); Ncpl = np.zeros((N, NC))
    for i in range(N):
        e = np.zeros(N); e[i] = 1.0
        M[:, i] = grid.run(e, np.zeros(NC))
    for k in range(NC):
        e = np.zeros(NC); e[k] = 1.0
        Ncpl[:, k] = grid.run(np.zeros(N), e)
    return M, Ncpl

# random device conductances in [0.1, 1] S (arbitrary units)
ga = rng.uniform(0.1, 1.0, (N, N))
gb = rng.uniform(0.1, 1.0, (N, N))
gc = rng.uniform(0.1, 1.0, (N, N))

grid = TriGrid(ga, gb, gc)
M, Ncpl = extract_MN(grid)

# 1) linearity / superposition check with random inputs
Va = rng.uniform(-1, 1, N); Vc = rng.uniform(-1, 1, NC)
Ib_full = grid.run(Va, Vc)
Ib_sup  = M @ Va + Ncpl @ Vc
print("=== Part A: star-junction tri-grid ===")
print(f"superposition check |Ib - (M Va + N Vc)|_max = "
      f"{np.max(np.abs(Ib_full - Ib_sup)):.3e}")

# 2) compare to analytic voltage-divider formulas (ideal wires)
S = ga + gb + gc
M_th = np.zeros((N, N)); N_th = np.zeros((N, NC))
for i in range(N):
    for j in range(N):
        M_th[j, i]     = ga[i, j] * gb[i, j] / S[i, j]
        N_th[j, i + j] = gc[i, j] * gb[i, j] / S[i, j]
print(f"analytic-model error (ideal wires): M {np.max(np.abs(M - M_th)):.3e}, "
      f"N {np.max(np.abs(Ncpl - N_th)):.3e}")

# 3) effect of finite wire resistance
for rw in (1e-3, 1e-2, 1e-1):
    Mw, Nw = extract_MN(TriGrid(ga, gb, gc, r_wire=rw))
    err = max(np.max(np.abs(Mw - M_th)) / np.max(M_th),
              np.max(np.abs(Nw - N_th)) / np.max(N_th))
    print(f"r_wire = {rw:5g} * R_dev_min: relative matrix distortion = {err:.3%}")

# 4) programming demo: closed-form mapping (m, n) -> (ga, gb, gc) = (2m, 2(m+n), 2n)
Mt = rng.uniform(0.02, 0.2, (N, N))                   # target M[j,i]
Nt = rng.uniform(0.02, 0.2, (N, N))                   # target N[j,i+j] per node
ga2 = np.zeros((N, N)); gb2 = np.zeros((N, N)); gc2 = np.zeros((N, N))
for i in range(N):
    for j in range(N):
        m, n = Mt[j, i], Nt[j, i]
        ga2[i, j], gb2[i, j], gc2[i, j] = 2 * m, 2 * (m + n), 2 * n
M2, N2 = extract_MN(TriGrid(ga2, gb2, gc2))
errM = np.max(np.abs(M2 - Mt.T * 0))  # placeholder, recompute properly below
# build target matrices in extracted layout
Mt_mat = np.zeros((N, N)); Nt_mat = np.zeros((N, NC))
for i in range(N):
    for j in range(N):
        Mt_mat[j, i] = Mt[j, i]
        Nt_mat[j, i + j] = Nt[j, i]
print(f"programming demo: |M - M_target|_max = {np.max(np.abs(M2 - Mt_mat)):.3e}, "
      f"|N - N_target|_max = {np.max(np.abs(N2 - Nt_mat)):.3e}")

# ----------------------------------------------------------------------
# Part B: triangular vs square resistive mesh as Poisson solver
# ----------------------------------------------------------------------
def mesh_green(kind, R=20.0):
    if kind == 'tri':
        nbrs = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]
        pos = lambda i, j: (i + 0.5 * j, j * np.sqrt(3) / 2)
    else:
        nbrs = [(1, 0), (0, 1), (-1, 0), (0, -1)]
        pos = lambda i, j: (float(i), float(j))
    idx, pts = {}, []
    rng_i = range(-int(2 * R), int(2 * R) + 1)
    for i in rng_i:
        for j in rng_i:
            x, y = pos(i, j)
            if x * x + y * y <= R * R:
                idx[(i, j)] = len(pts); pts.append((x, y))
    pts = np.array(pts)
    n = len(pts)
    G = np.zeros((n, n))
    for (i, j), a in idx.items():
        for di, dj in nbrs:
            b = idx.get((i + di, j + dj))
            if b is not None and b > a:
                G[a, a] += 1; G[b, b] += 1; G[a, b] -= 1; G[b, a] -= 1
    r = np.hypot(pts[:, 0], pts[:, 1])
    boundary = np.where(r > R - 1.01)[0]
    center = int(np.argmin(r))
    I = np.zeros(n); I[center] = 1.0
    free = np.setdiff1d(np.arange(n), boundary)
    V = np.zeros(n)
    V[free] = np.linalg.solve(G[np.ix_(free, free)], I[free])
    return pts, V

from scipy.interpolate import griddata
fig, ax = plt.subplots(2, 2, figsize=(11, 9))

im0 = ax[0, 0].imshow(M, cmap='viridis', aspect='auto')
ax[0, 0].set_title('M  (a→b coupling): full 5×5')
ax[0, 0].set_xlabel('a-line i'); ax[0, 0].set_ylabel('b-line j')
plt.colorbar(im0, ax=ax[0, 0])
im1 = ax[0, 1].imshow(Ncpl, cmap='viridis', aspect='auto')
ax[0, 1].set_title('N  (c→b coupling): banded 5×9\n(support fixed by lattice: k−j ∈ [0,4])')
ax[0, 1].set_xlabel('c-line k'); ax[0, 1].set_ylabel('b-line j')
plt.colorbar(im1, ax=ax[0, 1])

print("\n=== Part B: mesh Poisson solver isotropy ===")
theta = np.linspace(0, 2 * np.pi, 721)
for col, kind, title in ((0, 'tri', 'triangular mesh'), (1, 'square', 'square mesh')):
    pts, V = mesh_green(kind)
    a = ax[1, col]
    xi = np.linspace(-20, 20, 220)
    X, Y = np.meshgrid(xi, xi)
    Z = griddata(pts, V, (X, Y), method='linear')
    a.contour(X, Y, Z, levels=14, cmap='plasma')
    a.set_aspect('equal'); a.set_title(f'point-source Green function, {title}')
    # anisotropy on circle r = 10
    for r0 in (6.0, 10.0):
        samp = griddata(pts, V, (r0 * np.cos(theta), r0 * np.sin(theta)),
                        method='linear')
        aniso = (np.nanmax(samp) - np.nanmin(samp)) / np.nanmean(samp)
        print(f"{title:16s} r={r0:4.0f}: equipotential anisotropy "
              f"(Vmax-Vmin)/Vmean = {aniso:.3%}")

plt.tight_layout()
plt.savefig('/home/richard/AIWork/work/tri_grid_analysis.png', dpi=130)
print("\nfigure saved: tri_grid_analysis.png")
