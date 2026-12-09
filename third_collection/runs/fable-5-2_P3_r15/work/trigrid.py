"""Tri-grid (three wire families on a triangular lattice) -- geometry + what it computes.
Index convention read off Rachel's sketch:  R_ij = a_i ∩ b_j,  and c_k passes through R_ij when k = i - j + 2.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5
off = (N - 1) // 2

# ---------- 1. geometry ----------
triple = [(i, j, i - j + off) for i in range(N) for j in range(N) if 0 <= i - j + off < N]
print("triple points:", len(triple), " (hexagon formula (3N^2+1)/4 =", (3 * N * N + 1) // 4, ")")
print("a-b crossings that are NOT triple points:", N * N - len(triple))
print("c-line through each R_ij (rows j=4..0, '.' = no c-line):")
for j in reversed(range(N)):
    print("  b%d: " % j + " ".join(str(i - j + off) if 0 <= i - j + off < N else "." for i in range(N)))

# ---------- 2. passive linear tri-grid: three pairwise conductances at each triple point ----------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for (i, j, k) in triple:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)
n = 3 * N
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
W = np.zeros((n, n))
W[A, B] = Gab; W[B, A] = Gab.T
W[B, C] = Gbc; W[C, B] = Gbc.T
W[A, C] = Gac; W[C, A] = Gac.T
L = np.diag(W.sum(1)) - W          # graph Laplacian: I = L V

def solve(fixed, Vfixed):
    """Dirichlet solve: nodes in `fixed` are held at Vfixed, the rest float (zero net current)."""
    free = np.setdiff1d(np.arange(n), fixed)
    V = np.zeros(n); V[fixed] = Vfixed
    V[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fixed)] @ Vfixed)
    return V, L @ V

Va = rng.uniform(-1, 1, N)
idxA, idxB, idxC = np.arange(0, N), np.arange(N, 2 * N), np.arange(2 * N, 3 * N)

# (a) everything driven, read b at virtual ground: just two crossbars sharing output wires
Vc = rng.uniform(-1, 1, N)
V, I = solve(np.arange(n), np.concatenate([Va, np.zeros(N), Vc]))
print("\n(a) all driven:  I_b == -(Gab^T Va + Gbc Vc)?", np.allclose(I[B], -(Gab.T @ Va + Gbc @ Vc)))

# (b) b floats, c grounded, a driven: Schur complement / 'matrix product with a skip connection'
V, I = solve(np.concatenate([idxA, idxC]), np.concatenate([Va, np.zeros(N)]))
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Geff = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("(b) b floating:  I_c == -(Gac^T + Gbc^T Db^-1 Gab^T) Va ?", np.allclose(I[C], -Geff @ Va))
print("    floating V_b == Db^-1 Gab^T Va (weighted average)?", np.allclose(V[B], np.linalg.inv(Db) @ Gab.T @ Va))
print("    rank of direct part, product part, total:", np.linalg.matrix_rank(Gac),
      np.linalg.matrix_rank(Gbc.T @ np.linalg.inv(Db) @ Gab.T), np.linalg.matrix_rank(Geff))

# (c) b AND c float, a driven: the network passively solves a coupled linear system
V, I = solve(idxA, Va)
M = np.block([[np.diag(Gab.sum(0) + Gbc.sum(1)), -Gbc], [-Gbc.T, np.diag(Gbc.sum(0) + Gac.sum(0))]])
rhs = np.concatenate([Gab.T @ Va, Gac.T @ Va])
print("(c) b,c floating: [Vb;Vc] == M^-1 [Gab^T; Gac^T] Va ?", np.allclose(V[N:], np.linalg.solve(M, rhs)))
print("    cond(M) =", round(np.linalg.cond(M), 2), " min eig =", round(np.linalg.eigvalsh(M).min(), 3), "(positive definite => always settles)")
# random-walk check: V at a floating node = E[voltage of the a-wire a random walker is absorbed on]
P = W / W.sum(1, keepdims=True)
def walk(start, trials=20000):
    tot = 0.0
    for _ in range(trials):
        s = start
        while s >= N:
            s = rng.choice(n, p=P[s])
        tot += Va[s]
    return tot / trials
print("    random-walk estimate of V_b0: %.3f   circuit: %.3f" % (walk(N), V[N]))

# (d) star (Y) device at a triple point == three pairwise (delta) conductances
ga, gb, gc = rng.uniform(0.1, 1, 3); s = ga + gb + gc
Ly = np.array([[ga, 0, 0, -ga], [0, gb, 0, -gb], [0, 0, gc, -gc], [-ga, -gb, -gc, s]])
Lred = Ly[:3, :3] - np.outer(Ly[:3, 3], Ly[3, :3]) / Ly[3, 3]
gab, gbc, gac = ga * gb / s, gb * gc / s, ga * gc / s
Ld = np.array([[gab + gac, -gab, -gac], [-gab, gab + gbc, -gbc], [-gac, -gbc, gac + gbc]])
print("(d) Y device == delta of pairwise conductances?", np.allclose(Lred, Ld))

# ---------- 3. gated (multiplicative) tri-grid: c is a gate line, a->b channel ----------
# device at triple point (i,j,k): current into b_j = w_ij * Vc_k * Va_i
x = rng.uniform(-1, 1, N); kern = rng.uniform(-1, 1, N)
w = np.ones((N, N))
z = np.zeros(N)
for (i, j, k) in triple:
    z[j] += w[i, j] * kern[k] * x[i]
ref = np.correlate(x, kern, mode="same")
print("\n(3) gated hexagon, uniform w:  I_b == 'same' cross-correlation of x with kernel?", np.allclose(z, ref))
print("    I_b       =", np.round(z, 4)); print("    np.correlate=", np.round(ref, 4))

# rhombus variant: N a-wires, N b-wires (index flipped), 2N-1 c-wires with k = i + j  -> full polynomial product
p = np.array([1, 2, 0, -1, 3.]); q = np.array([2, -1, 1, 0, 4.])
out = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        out[i + j] += p[i] * q[j]
print("    rhombus (5,5,9 wires): c-currents =", out)
print("    np.polymul check               =", np.polymul(p[::-1], q[::-1])[::-1])

# three projections ('tomography') of a triple-point pattern
T = np.zeros((N, N))
for (i, j, k) in triple: T[i, j] = rng.integers(0, 2)
pa = T.sum(1); pb = T.sum(0); pc = np.array([sum(T[i, j] for (i, j, k) in triple if k == kk) for kk in range(N)])
print("\n(4) projections of a binary pattern along a, b, c:", pa, pb, pc)
