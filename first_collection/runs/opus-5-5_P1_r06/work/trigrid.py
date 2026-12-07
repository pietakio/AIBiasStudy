"""Tri-grid (triangular-lattice) crossbar: geometry + two device models."""
import numpy as np
rng = np.random.default_rng(0)
N = 5

# --- Geometry: b_j horizontal at y=j*sqrt3/2; a_i: x = i - y/sqrt3 ; c lines: x = m + y/sqrt3
verts = []
for i in range(N):
    for j in range(N):
        x = i - j/2                      # a_i ∩ b_j
        m = x - j/2                      # which c line passes here (offset)
        k = int(round(m)) + 2            # c index, using the hexagon's 5 c-lines
        if 0 <= k < N:
            verts.append((i, j, k))
print("triple points:", len(verts))
print("index relation k == i - j + 2 holds:", all(k == i - j + 2 for i, j, k in verts))
print("a-b pairs with NO c line (your R03,R04,R14,R30,R40,R41):",
      [(i, j) for i in range(N) for j in range(N) if not 0 <= i - j + 2 < N])

# --- Model 1: passive delta (3 memristors per vertex), solve full network by nodal analysis
lines = [('a', n) for n in range(N)] + [('b', n) for n in range(N)] + [('c', n) for n in range(N)]
idx = {l: t for t, l in enumerate(lines)}
L = np.zeros((3*N, 3*N))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i, j, k in verts:
    A, B, C = idx[('a', i)], idx[('b', j)], idx[('c', k)]
    for p, q in [(A, B), (B, C), (A, C)]:
        add(p, q, rng.uniform(1e-6, 1e-4))
print("\nPassive: terminal response matrix symmetric (reciprocity):", np.allclose(L, L.T))
V1, V2 = rng.normal(size=3*N), rng.normal(size=3*N)
print("Passive: superposition I(V1+V2)=I(V1)+I(V2):", np.allclose(L@(V1+V2), L@V1 + L@V2),
      " -> no product of two input voltages is possible")
# float the c-lines -> they become hidden nodes; a,b see the Kron reduction (Schur complement)
ab, c = np.arange(2*N), np.arange(2*N, 3*N)
S = L[np.ix_(ab, ab)] - L[np.ix_(ab, c)] @ np.linalg.solve(L[np.ix_(c, c)], L[np.ix_(c, ab)])
print("Floating c: effective a,b response is the Schur complement; still symmetric:", np.allclose(S, S.T))

# --- Model 2: gated vertex (c line = gate, channel a->b), I = w_ij * z_k * x_i  (b at virtual ground)
W = np.zeros((N, N)); Wfull = rng.uniform(0, 1, (N, N))
for i, j, k in verts: W[i, j] = Wfull[i, j]
x, z = rng.normal(size=N), rng.normal(size=N)
y_sim = np.zeros(N)
for i, j, k in verts:
    y_sim[j] += W[i, j] * x[i] * z[k]           # Kirchhoff sum on each b line
T = np.array([[z[i-j+2] if 0 <= i-j+2 < N else 0 for j in range(N)] for i in range(N)])  # Toeplitz(z)
print("\nGated: y = (W ∘ Toeplitz(z))^T x :", np.allclose(y_sim, (W*T).T @ x))
# W = 1 on the lattice -> pure cross-correlation of two DYNAMIC inputs
y1 = np.zeros(N)
for i, j, k in verts: y1[j] += x[i]*z[k]
ref = [sum(x[i]*z[i-j+2] for i in range(N) if 0 <= i-j+2 < N) for j in range(N)]
print("Gated, W=1: y_j = sum_i x_i z_(i-j+2)  (cross-correlation, lags -2..2):", np.allclose(y1, ref))
print("  check vs numpy.correlate:", np.allclose(y1, np.correlate(x, z, 'full')[2:7]))
