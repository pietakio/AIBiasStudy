"""Tri-grid (three wire families on a triangular lattice) -- sanity checks.
Indexing follows Rachel's drawing: node R[a,b] sits on c-wire  c = a - b + (N-1)/2.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5; off = (N - 1) // 2

# ---------- 1. geometry ----------
nodes = [(a, b, a - b + off) for a in range(N) for b in range(N) if 0 <= a - b + off < N]
print("triple points:", len(nodes), " (a-b crossings total:", N * N, ")")
print("c-wires needed to cover every a-b crossing:", len({a - b for a in range(N) for b in range(N)}))
# cube-slice check: with b' = N-1-b, c' = N-1-c the nodes satisfy a+b'+c' = const
print("a + b' + c' values:", {a + (N - 1 - b) + (N - 1 - c) for a, b, c in nodes})

# ---------- 2. passive linear model, pairwise (delta) devices at each triple point ----------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for a, b, c in nodes:
    Gab[a, b], Gbc[b, c], Gac[a, c] = rng.uniform(0.1, 1, 3)
Da, Db, Dc = (np.diag(Gab.sum(1) + Gac.sum(1)), np.diag(Gab.sum(0) + Gbc.sum(1)),
              np.diag(Gbc.sum(0) + Gac.sum(0)))
L = np.block([[Da, -Gab, -Gac], [-Gab.T, Db, -Gbc], [-Gac.T, -Gbc.T, Dc]])
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)

# mode i: drive A and B, read C at virtual ground -> two MVMs summed on one wire
va, vb = rng.normal(size=N), rng.normal(size=N)
V = np.concatenate([va, vb, np.zeros(N)])
Ic = (L @ V)[C]
print("fused  I_c = -(Gac^T va + Gbc^T vb):", np.allclose(Ic, -(Gac.T @ va + Gbc.T @ vb)))

# mode ii: drive A, FLOAT B, read C at ground -> direct path + normalised two-hop path
# solve KCL at floating B nodes by brute force, compare to closed form
Vb_float = np.linalg.solve(L[B, B], -L[B, A] @ va)
V = np.concatenate([va, Vb_float, np.zeros(N)])
Ic = (L @ V)[C]
Geff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("float  I_c = -(Gac^T + Gbc^T Db^-1 Gab^T) va:", np.allclose(Ic, -Geff @ va))
P = np.linalg.inv(Db) @ Gab.T
print("floating V_b = P va, P>=0, row sums (<1, leak to C):", np.round(P.sum(1), 2))

# mode iii: drive some A wires, float everything else -> passive Laplacian solve
drive = [0, 4]; fl = [i for i in range(3 * N) if i not in drive]
Vd = np.array([1.0, 0.0])
Vf = np.linalg.solve(L[np.ix_(fl, fl)], -L[np.ix_(fl, drive)] @ Vd)
print("harmonic solve: floating voltages all within [0,1]:", Vf.min() >= 0 and Vf.max() <= 1)

# ---------- 3. star node (island + 3 memristors) == delta node (Y-Delta) ----------
M = len(nodes); Ls = np.zeros((3 * N + M, 3 * N + M)); Gab2 = np.zeros((N, N)); Gbc2 = Gab2.copy(); Gac2 = Gab2.copy()
for n, (a, b, c) in enumerate(nodes):
    ga, gb, gc = rng.uniform(0.1, 1, 3); s = ga + gb + gc
    for w, g in ((a, ga), (N + b, gb), (2 * N + c, gc)):
        Ls[w, w] += g; Ls[3 * N + n, 3 * N + n] += g; Ls[w, 3 * N + n] -= g; Ls[3 * N + n, w] -= g
    Gab2[a, b], Gbc2[b, c], Gac2[a, c] = ga * gb / s, gb * gc / s, ga * gc / s
W, I = slice(0, 3 * N), slice(3 * N, None)
Lk = Ls[W, W] - Ls[W, I] @ np.linalg.inv(Ls[I, I]) @ Ls[I, W]      # eliminate islands
Ld = np.block([[np.diag(Gab2.sum(1) + Gac2.sum(1)), -Gab2, -Gac2],
               [-Gab2.T, np.diag(Gab2.sum(0) + Gbc2.sum(1)), -Gbc2],
               [-Gac2.T, -Gbc2.T, np.diag(Gbc2.sum(0) + Gac2.sum(0))]])
print("star network == delta network:", np.allclose(Lk, Ld))

# ---------- 4. multiplicative 3-terminal node: I_c[k] = sum_{a-b=k-off} W[a,b] x[a] y[b] ----------
x, y = rng.normal(size=N), rng.normal(size=N)
def trigrid_bilinear(Wt, x, y, full=False):
    ks = range(-(N - 1), N) if full else range(-off, off + 1)
    return np.array([sum(Wt[a, a - d] * x[a] * y[a - d] for a in range(N) if 0 <= a - d < N) for d in ks])
ones = np.ones((N, N))
print("uniform W, 5 c-wires  == np.correlate(x,y,'same'):", np.allclose(trigrid_bilinear(ones, x, y), np.correlate(x, y, 'same')))
print("uniform W, 9 c-wires  == np.correlate(x,y,'full'):", np.allclose(trigrid_bilinear(ones, x, y, True), np.correlate(x, y, 'full')))
# translation equivariance: shift x by one wire -> output shifts by one wire (interior lags)
xs = np.roll(x, 1); xs[0] = 0
f0, f1 = trigrid_bilinear(ones, x, y, True), trigrid_bilinear(ones, xs, y, True)
xz = x.copy(); xz[-1] = 0
print("shift-equivariant:", np.allclose(trigrid_bilinear(ones, xz, y, True)[:-1], f1[1:]))
# a 2-layer crossbar storing the same kernel needs one copy per shift:
print("devices holding ONE kernel tap in a 2-layer crossbar:", N, " | wires holding it in tri-grid: 1")
