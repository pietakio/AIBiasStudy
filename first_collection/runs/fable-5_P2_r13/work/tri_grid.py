"""
Tri-grid (triangular-lattice) memristive mesh: properties and demos.

Lattice: nodes (i,j), i,j = 0..N-1 (rhombic patch).
Three line families, matching the sketch:
  a-lines: i = const      (direction e2)
  b-lines: j = const      (direction e1)
  c-lines: i + j = const  (direction e1 - e2)
Edges along (1,0), (0,1), (1,-1) -> each interior node has 6 neighbours.
Physical coords: x = i + j/2, y = j*sqrt(3)/2  (unit edge length).
"""
import numpy as np

rng = np.random.default_rng(7)

def build_lattice(N):
    idx = {(i, j): k for k, (i, j) in enumerate((i, j) for i in range(N) for j in range(N))}
    edges = []
    for (i, j), k in idx.items():
        for di, dj in [(1, 0), (0, 1), (1, -1)]:
            if (i + di, j + dj) in idx:
                edges.append((k, idx[(i + di, j + dj)]))
    pos = np.array([[i + 0.5 * j, j * np.sqrt(3) / 2] for (i, j) in idx])
    boundary = [k for (i, j), k in idx.items() if i in (0, N - 1) or j in (0, N - 1)]
    return idx, np.array(edges), pos, np.array(boundary)

def laplacian(nnode, edges, g):
    K = np.zeros((nnode, nnode))
    for (u, v), ge in zip(edges, g):
        K[u, u] += ge; K[v, v] += ge
        K[u, v] -= ge; K[v, u] -= ge
    return K

# ---------------- Demo 1: Dirichlet-to-Neumann (response) matrix ----------------
N = 10
idx, edges, pos, bnd = build_lattice(N)
nnode = len(idx)
interior = np.setdiff1d(np.arange(nnode), bnd)
g = rng.uniform(0.5, 2.0, len(edges))          # random programmed conductances
K = laplacian(nnode, edges, g)

Kbb = K[np.ix_(bnd, bnd)]; Kbi = K[np.ix_(bnd, interior)]
Kii = K[np.ix_(interior, interior)]
Lam = Kbb - Kbi @ np.linalg.solve(Kii, Kbi.T)   # DtN map = Schur complement

offdiag = Lam - np.diag(np.diag(Lam))
print("=== Demo 1: DtN / response matrix Lambda (terminal behaviour) ===")
print(f"size of Lambda: {Lam.shape},  programmable edge conductances: {len(edges)}")
print(f"symmetry  ||Lam - Lam^T||_max      = {np.abs(Lam - Lam.T).max():.2e}  (reciprocity)")
print(f"row sums  max|sum_j Lam_ij|        = {np.abs(Lam.sum(1)).max():.2e}  (KCL)")
print(f"max off-diagonal entry             = {offdiag.max():.2e}  (<=0 sign structure)")
print(f"eigenvalues: min={np.linalg.eigvalsh(Lam)[0]:.2e} (one zero mode), PSD rest min={np.linalg.eigvalsh(Lam)[1]:.3f}")

# ---------------- Demo 2: one-shot Laplace (elliptic PDE) solve ----------------
print("\n=== Demo 2: mesh as analog Laplace solver ===")
for name, f in [("Re z^2 = x^2-y^2", lambda x, y: x**2 - y**2),
                ("Re z^3 = x^3-3xy^2", lambda x, y: x**3 - 3*x*y**2),
                ("Re z^4", lambda x, y: x**4 - 6*x**2*y**2 + y**4)]:
    Ku = laplacian(nnode, edges, np.ones(len(edges)))   # uniform mesh for PDE mode
    Vb = f(pos[bnd, 0], pos[bnd, 1])
    Vi = np.linalg.solve(Ku[np.ix_(interior, interior)], -Ku[np.ix_(interior, bnd)] @ Vb)
    err = np.abs(Vi - f(pos[interior, 0], pos[interior, 1])).max()
    scale = max(1.0, np.abs(f(pos[:, 0], pos[:, 1])).max())
    print(f"  harmonic {name:20s}: max rel. error of relaxed mesh = {err/scale:.2e}")

# ---------------- Demo 3: training the mesh (physical learning) ----------------
print("\n=== Demo 3: gradient training of edge conductances ===")
# teacher: hidden random conductances; student: uniform init, learns from I/O pairs only
N3 = 8
idx3, e3, pos3, bnd3 = build_lattice(N3)
n3 = len(idx3)
# input terminals: ends of a-lines on j=0 edge; outputs: ends on j=N-1 edge
ins  = np.array([idx3[(i, 0)]      for i in range(N3)])
outs = np.array([idx3[(i, N3 - 1)] for i in range(N3)])
free = np.setdiff1d(np.arange(n3), ins)            # everything not voltage-clamped
out_in_free = np.searchsorted(free, outs)

def forward(gvec, Vin):
    K = laplacian(n3, e3, gvec)
    Vf = np.linalg.solve(K[np.ix_(free, free)], -K[np.ix_(free, ins)] @ Vin)
    return Vf, K

def loss_and_grad(gvec, Vin, target):
    Vf, K = forward(gvec, Vin)
    out = Vf[out_in_free]
    r = out - target
    L = 0.5 * np.dot(r, r)
    dLdVf = np.zeros(len(free)); dLdVf[out_in_free] = r
    lam_f = np.linalg.solve(K[np.ix_(free, free)], dLdVf)   # adjoint (K symmetric)
    lam = np.zeros(n3); lam[free] = lam_f
    V = np.zeros(n3); V[ins] = Vin; V[free] = Vf
    gradE = -(lam[e3[:, 0]] - lam[e3[:, 1]]) * (V[e3[:, 0]] - V[e3[:, 1]])
    return L, gradE

g_teacher = rng.uniform(0.3, 3.0, len(e3))
Xs = [rng.normal(size=len(ins)) for _ in range(12)]          # 12 training patterns
Ts = []
for X in Xs:
    K = laplacian(n3, e3, g_teacher)
    Vf = np.linalg.solve(K[np.ix_(free, free)], -K[np.ix_(free, ins)] @ X)
    Ts.append(Vf[out_in_free])

g_s = np.ones(len(e3))
lr, hist = 2.0, []
for epoch in range(4000):
    Ltot = 0.0; Gtot = np.zeros(len(e3))
    for X, T in zip(Xs, Ts):
        L, G = loss_and_grad(g_s, X, T)
        Ltot += L; Gtot += G
    g_s = np.clip(g_s - lr * Gtot, 0.05, 10.0)
    hist.append(Ltot)
print(f"  loss: start {hist[0]:.3e} -> end {hist[-1]:.3e}  (factor {hist[0]/hist[-1]:.0f}x)")

# generalisation on unseen inputs
test_err = []
for _ in range(50):
    X = rng.normal(size=len(ins))
    K = laplacian(n3, e3, g_teacher)
    T = np.linalg.solve(K[np.ix_(free, free)], -K[np.ix_(free, ins)] @ X)[out_in_free]
    O, _ = forward(g_s, X)
    test_err.append(np.linalg.norm(O[out_in_free] - T) / np.linalg.norm(T))
print(f"  generalisation: median rel. error on 50 unseen inputs = {np.median(test_err):.3f}")

# ---------------- Figure ----------------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.tri as mtri

fig, ax = plt.subplots(1, 2, figsize=(11, 4.4))
f = lambda x, y: x**3 - 3*x*y**2
V = f(pos[:, 0], pos[:, 1]).copy()
Vb = f(pos[bnd, 0], pos[bnd, 1])
Ku = laplacian(nnode, edges, np.ones(len(edges)))
V[interior] = np.linalg.solve(Ku[np.ix_(interior, interior)], -Ku[np.ix_(interior, bnd)] @ Vb)
tri = mtri.Triangulation(pos[:, 0], pos[:, 1])
tc = ax[0].tripcolor(tri, V, cmap="RdBu_r", shading="gouraud")
for (u, v) in edges:
    ax[0].plot(pos[[u, v], 0], pos[[u, v], 1], color="k", lw=0.3, alpha=0.35)
ax[0].set_title("Tri-grid relaxes to the harmonic solution\n(boundary drive = Re $z^3$; mesh solves Laplace)")
ax[0].set_aspect("equal"); fig.colorbar(tc, ax=ax[0], label="node potential")
ax[1].semilogy(hist)
ax[1].set_xlabel("epoch"); ax[1].set_ylabel("total squared error")
ax[1].set_title("Training edge memristances to imitate\na hidden target network (12 I/O patterns)")
ax[1].grid(alpha=0.3)
fig.tight_layout()
fig.savefig("tri_grid_demo.png", dpi=150)
print("\nFigure saved: tri_grid_demo.png")
