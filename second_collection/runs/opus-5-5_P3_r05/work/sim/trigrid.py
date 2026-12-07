"""Tri-grid memristor network: geometry + circuit checks.
Lines: a_i, b_j, c_k (N each). In a regular triangular lattice the three
families meet at the same points, with k fixed by (i, j): k = i - j + (N-1)//2.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5
off = (N - 1) // 2

# ---------- 1. Geometry: which (i,j) pairs are triple points? ----------
triple = [(i, j, i - j + off) for i in range(N) for j in range(N) if 0 <= i - j + off < N]
print(f"N={N}: {N*N} a-b crossings, {len(triple)} triple points, "
      f"{N**3} entries a general 3-tensor would need")

# ---------- 2. Build the network as a Laplacian on 3N wire nodes ----------
# Delta config: one memristor per pair at each triple point.
A = lambda i: i; B = lambda j: N + j; C = lambda k: 2 * N + k
def laplacian(edges, n=3 * N):
    L = np.zeros((n, n))
    for u, v, g in edges:
        L[u, u] += g; L[v, v] += g; L[u, v] -= g; L[v, u] -= g
    return L

g = {t: rng.uniform(0.1, 1.0, 3) for t in triple}   # (g_ab, g_bc, g_ac) in mS
edges = []
for (i, j, k), (gab, gbc, gac) in g.items():
    edges += [(A(i), B(j), gab), (B(j), C(k), gbc), (A(i), C(k), gac)]
L = laplacian(edges)

# Pull out the three "virtual crossbars"
Wab = -L[:N, N:2*N]; Wbc = -L[N:2*N, 2*N:]; Wac = -L[:N, 2*N:]
print("\nW_ab sparsity pattern (1 = memristor present):\n", (Wab > 0).astype(int))

# ---------- 3. Mode A: drive a, ground b and c (virtual ground) ----------
x = rng.uniform(-0.2, 0.2, N)
V = np.concatenate([x, np.zeros(2 * N)])
I = L @ V                       # current injected into each wire node
I_b, I_c = -I[N:2*N], -I[2*N:]  # current flowing out to the sense amps
print("\nMode A, one input, two MVMs at once:",
      np.allclose(I_b, Wab.T @ x), np.allclose(I_c, Wac.T @ x))

# ---------- 4. Mode C: float the c-layer (Kron reduction / Schur complement) ----------
# Remove direct a-b devices to isolate the path a -> c -> b
L2 = laplacian([e for e in edges if not (e[0] < N and N <= e[1] < 2*N)])
keep, fl = np.arange(2 * N), np.arange(2 * N, 3 * N)
Leff = L2[np.ix_(keep, keep)] - L2[np.ix_(keep, fl)] @ np.linalg.solve(
    L2[np.ix_(fl, fl)], L2[np.ix_(fl, keep)])
Dc = np.diag(L2[np.ix_(fl, fl)]).copy()
Wac2 = -L2[:N, 2*N:]; Wbc2 = -L2[N:2*N, 2*N:]
pred = Wac2 @ np.diag(1 / Dc) @ Wbc2.T          # effective a->b conductance
print("Mode C, floating c gives normalized matrix product W_ac D^-1 W_bc^T:",
      np.allclose(-Leff[:N, N:], pred))

# ---------- 5. Linearity check: can a passive tri-grid ever multiply two inputs? ----------
def out(xa, yb):  # drive a and b, read c at ground
    V = np.concatenate([xa, yb, np.zeros(N)]); return -(L @ V)[2*N:]
x1, y1 = rng.normal(size=N), rng.normal(size=N)
print("Passive network is linear (out(x,y) = out(x,0)+out(0,y)):",
      np.allclose(out(x1, y1), out(x1, 0*y1) + out(0*x1, y1)))

# ---------- 6. What a 3-TERMINAL gated device would give instead ----------
# Channel a_i <-> b_j, gate on c_k (triode-ish): I = w * (V_c - Vt) * (V_a - V_b)
w = {t: rng.uniform(0.1, 1.0) for t in triple}
def gated_out(xa, zc, Vt=0.0):   # b held at ground, read I_b
    Ib = np.zeros(N)
    for (i, j, k), wij in w.items():
        Ib[j] += wij * max(zc[k] - Vt, 0) * xa[i]
    return Ib
xa, zc = rng.uniform(0, 1, N), rng.uniform(0, 1, N)
T = np.zeros((N, N, N))
for (i, j, k), wij in w.items(): T[i, j, k] = wij
print("Gated tri-grid computes bilinear contraction sum_ik T_ijk x_i z_k:",
      np.allclose(gated_out(xa, zc), np.einsum('ijk,i,k->j', T, xa, zc)))
print("Bilinear? doubling both inputs scales output by",
      gated_out(2*xa, 2*zc)[0] / gated_out(xa, zc)[0])
