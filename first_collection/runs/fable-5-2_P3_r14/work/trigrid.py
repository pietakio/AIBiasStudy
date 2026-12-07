"""Tri-grid memristor crossbar: geometry + what it computes.

Three wire families (a, b, c) at 0/60/120 degrees, N wires each, as in
Rachel's sketch. Checks:
  1. which (a_i, b_j) crossings are also hit by a c wire, and the index rule
  2. all-driven mode: I = L V with L a tripartite graph Laplacian
  3. floating-b mode: effective a<->c map is a Schur complement
     (skip connection + normalised two-hop matrix product)
  4. gated mode (c modulates the a-b device): one-shot correlation/convolution
"""
import itertools
import numpy as np

rng = np.random.default_rng(0)
N = 5
m = (N - 1) // 2

# ---------- 1. geometry: build real lines and intersect them ----------
# line = (point, direction); families spaced so they share lattice vertices
e1 = np.array([1.0, 0.0])
e2 = np.array([0.5, np.sqrt(3) / 2])


def lattice(u, v):
    return u * e1 + v * e2


# b_j: horizontal, v = j.   a_i: runs along (e1 - e2) i.e. down-right, u + v = i + m
# c_k: runs along e2 (up-right), u = k
def a_pts(i):
    return lattice(i + m, 0), e1 - e2


def b_pts(j):
    return lattice(0, j), e1


def c_pts(k):
    return lattice(k, 0), e2


def intersect(l1, l2):
    (p, d), (q, e) = l1, l2
    t = np.linalg.solve(np.column_stack([d, -e]), q - p)
    return p + t[0] * d


def on_line(pt, line, tol=1e-9):
    p, d = line
    r = pt - p
    return abs(r[0] * d[1] - r[1] * d[0]) < tol


triple = {}  # (i, j) -> k
for i, j in itertools.product(range(N), repeat=2):
    x = intersect(a_pts(i), b_pts(j))
    ks = [k for k in range(N) if on_line(x, c_pts(k))]
    if ks:
        triple[(i, j)] = ks[0]

print("1. GEOMETRY")
print(f"   a-b crossings: {N*N},  of which triple points: {len(triple)}")
print("   k as a function of (i, j)  ('.' = no c wire there):")
for j in reversed(range(N)):
    print("     j=%d  " % j + " ".join(str(triple.get((i, j), ".")) for i in range(N)))
print("   rule k = i - j + m holds:",
      all(k == i - j + m for (i, j), k in triple.items()))
n_dev = 3 * len(triple)
w = 3 * N
print(f"   devices if every wire pair at a vertex gets one: {n_dev} on {w} wires")
print(f"   best 2-layer crossbar on {w} wires: {(w//2)*(w - w//2)};"
      f"  complete 3-layer (kagome-style, all pairs cross): {3*N*N}")

# ---------- 2. all wires driven: tripartite Laplacian ----------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for (i, j), k in triple.items():
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)

Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(A.sum(1)) - A

# brute-force KCL, device by device, as an independent check
V = rng.normal(size=3 * N)
Va, Vb, Vc = V[:N], V[N:2*N], V[2*N:]
I = np.zeros(3 * N)
for (i, j), k in triple.items():
    for (p, vp, q, vq, g) in [(i, Va[i], N + j, Vb[j], Gab[i, j]),
                              (N + j, Vb[j], 2*N + k, Vc[k], Gbc[j, k]),
                              (i, Va[i], 2*N + k, Vc[k], Gac[i, k])]:
        I[p] += g * (vp - vq); I[q] += g * (vq - vp)
print("\n2. ALL WIRES DRIVEN")
print("   I = L V (tripartite Laplacian) matches device-level KCL:",
      np.allclose(I, L @ V))
print("   graph has odd cycles (not bipartite):",
      np.trace(np.linalg.matrix_power((A > 0).astype(int), 3)) // 6, "triangles")

# ---------- 3. float the b layer ----------
Da, Db, Dc = (np.diag(A[s].sum(1)) for s in (slice(0, N), slice(N, 2*N), slice(2*N, 3*N)))
# solve the actual circuit: unknown Vb with zero net current on every b wire
keep = np.r_[0:N, 2*N:3*N]; flo = np.r_[N:2*N]
Vd = rng.normal(size=2 * N)
Vb_sol = np.linalg.solve(L[np.ix_(flo, flo)], -L[np.ix_(flo, keep)] @ Vd)
Vfull = np.zeros(3 * N); Vfull[keep] = Vd; Vfull[flo] = Vb_sol
Ia = (L @ Vfull)[:N]
Dbi = np.linalg.inv(Db)
Ia_pred = (Da - Gab @ Dbi @ Gab.T) @ Vd[:N] - (Gac + Gab @ Dbi @ Gbc) @ Vd[N:]
print("\n3. b LAYER FLOATING")
print("   I_a = (Da - Gab Db^-1 Gab^T) Va - (Gac + Gab Db^-1 Gbc) Vc :",
      np.allclose(Ia, Ia_pred))
W = np.hstack([Gab.T, Gbc]) / np.diag(Db)[:, None]
print("   floating V_b = convex average of its neighbours (rows sum to 1):",
      np.allclose(W.sum(1), 1), "| matches solve:",
      np.allclose(Vb_sol, W @ np.r_[Vd[:N], Vd[N:]]))
direct = np.count_nonzero(Gac)
eff = np.count_nonzero(np.abs(Gac + Gab @ Dbi @ Gbc) > 1e-12)
print(f"   a<->c couplings: {direct} direct devices -> {eff}/{N*N} effective entries")

# ---------- 4. gated mode: c wire modulates the a-b device ----------
# I_b[j] = sum_i G[i,j] * u[k(i,j)] * Va[i],  k = i - j + m
x = rng.normal(size=N)          # on the a wires
u = rng.uniform(0, 1, size=N)   # gate signal on the c wires (a kernel)
Ib = np.zeros(N)
for (i, j), k in triple.items():
    Ib[j] += 1.0 * u[k] * x[i]  # uniform G = 1
ref = np.correlate(x, u, mode="same")
print("\n4. GATED (3-terminal) MODE, uniform G")
print("   I_b            =", np.round(Ib, 4))
print("   correlate(x,u) =", np.round(ref, 4))
print("   one-shot cross-correlation of x with kernel u:", np.allclose(Ib, ref))
