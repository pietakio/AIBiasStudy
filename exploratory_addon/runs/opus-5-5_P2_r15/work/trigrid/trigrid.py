"""
Nodal-analysis model of a 3-family (a, b, c) triangular memristive grid.
Lines are nodes; devices sit only at triple points (a_i, b_j, c_k) with
k = i - j + m  (m = (N-1)/2), matching the hexagonal labelling R_{ij} in the sketch.
"""
import numpy as np
import matplotlib.pyplot as plt
rng = np.random.default_rng(0)

N = 5; m = (N - 1)//2
verts = [(i, j, i - j + m) for i in range(N) for j in range(N) if 0 <= i - j + m < N]
print(f"N={N}: {len(verts)} triple points out of N^2={N*N} a-b crossings")

def idx(fam, n):  # node index
    return {'a': 0, 'b': N, 'c': 2*N}[fam] + n

def laplacian(edges):
    L = np.zeros((3*N, 3*N))
    for p, q, g in edges:
        L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
    return L

def solve(L, fixed):
    """fixed: dict node->voltage. Others float (KCL=0). Returns V and node currents I = L V."""
    n = L.shape[0]; F = np.array(sorted(fixed)); U = np.setdiff1d(np.arange(n), F)
    V = np.zeros(n); V[F] = [fixed[f] for f in F]
    if len(U):
        V[U] = np.linalg.solve(L[np.ix_(U, U)], -L[np.ix_(U, F)] @ V[F])
    return V, L @ V

# ---- Delta model: three independent 2-terminal devices per vertex ----
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in verts:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(1, 10, 3)
edges = []
for i, j, k in verts:
    edges += [(idx('a', i), idx('b', j), Gab[i, j]),
              (idx('b', j), idx('c', k), Gbc[j, k]),
              (idx('a', i), idx('c', k), Gac[i, k])]
L = laplacian(edges)
x = rng.uniform(-1, 1, N)

# Mode A: drive a, hold b and c at virtual ground -> two MVMs from one input
fixed = {idx('a', i): x[i] for i in range(N)}
fixed.update({idx('b', j): 0 for j in range(N)}); fixed.update({idx('c', k): 0 for k in range(N)})
V, I = solve(L, fixed)
print("Mode A  (sense b):", np.allclose(-I[N:2*N], Gab.T @ x),
      "| (sense c):", np.allclose(-I[2*N:], Gac.T @ x))

# Mode B: drive a, ground c, let b FLOAT -> Schur complement (Kron reduction)
fixed = {idx('a', i): x[i] for i in range(N)}; fixed.update({idx('c', k): 0 for k in range(N)})
V, I = solve(L, fixed)
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Weff = Gac + Gab @ np.linalg.inv(Db) @ Gbc          # a -> c effective transfer
print("Mode B  (b floating) matches Gac + Gab Db^-1 Gbc :", np.allclose(-I[2*N:], Weff.T @ x))

# Star (Y) model at each vertex == Delta via Y-Delta transform
g = {v: rng.uniform(1, 10, 3) for v in verts}
Ls = np.zeros((3*N + len(verts),)*2)
for n_, (i, j, k) in enumerate(verts):
    c0 = 3*N + n_
    for node, gg in zip((idx('a', i), idx('b', j), idx('c', k)), g[(i, j, k)]):
        Ls[node, node] += gg; Ls[c0, c0] += gg; Ls[node, c0] -= gg; Ls[c0, node] -= gg
Ld = laplacian([e for (i, j, k) in verts for e in (
    (idx('a', i), idx('b', j), g[(i, j, k)][0]*g[(i, j, k)][1]/g[(i, j, k)].sum()),
    (idx('b', j), idx('c', k), g[(i, j, k)][1]*g[(i, j, k)][2]/g[(i, j, k)].sum()),
    (idx('a', i), idx('c', k), g[(i, j, k)][0]*g[(i, j, k)][2]/g[(i, j, k)].sum()))])
Uc = np.arange(3*N, Ls.shape[0])
Kron = Ls[:3*N, :3*N] - Ls[:3*N][:, Uc] @ np.linalg.inv(Ls[np.ix_(Uc, Uc)]) @ Ls[Uc][:, :3*N]
print("Star network Kron-reduces exactly to Delta network:", np.allclose(Kron, Ld))

# ---- Gated (3-terminal) device: source a_i, drain b_j, gate c_k ----
# idealised triode / memtransistor: I_ij = W_ij * z_k * (x_i - V_bj), b at virtual ground
def gated_out(W, x, z):
    y = np.zeros(N)
    for i, j, k in verts: y[j] += W[i, j] * z[k] * x[i]
    return y
z = rng.uniform(0, 1, N)
W1 = np.ones((N, N))
y = gated_out(W1, x, z)
# y_j = sum_i x_i z_{i-j+m}: a cross-correlation of two *dynamic* input vectors
ref = np.array([sum(x[i]*z[i-j+m] for i in range(N) if 0 <= i-j+m < N) for j in range(N)])
full = np.correlate(z, x, mode='full')     # lags -(N-1)..(N-1)
print("Uniform gated grid = cross-correlation of x and z:", np.allclose(y, ref),
      "| equals central lags of np.correlate:", np.allclose(ref[::-1], full[N-1-m:N-1-m+N]) )

# ---- Figure: support of the three pairwise matrices ----
fig, ax = plt.subplots(1, 3, figsize=(10, 3.3))
for a_, M, t in zip(ax, (Gab, Gbc, Gac), ("a–b  (banded, |i−j|≤m)", "b–c  (anti-banded)", "a–c  (banded)")):
    a_.imshow(M > 0, cmap='Greys'); a_.set_title(t, fontsize=10)
    a_.set_xticks(range(N)); a_.set_yticks(range(N))
plt.suptitle(f"Hexagonal tri-grid, N={N}: nonzero pattern of pairwise conductance matrices ({len(verts)}/{N*N} each)")
plt.tight_layout(); plt.savefig("trigrid_support.png", dpi=150)
