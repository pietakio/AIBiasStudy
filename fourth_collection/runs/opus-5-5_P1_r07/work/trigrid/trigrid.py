"""Nodal analysis of the tri-grid in the sketch.
a-lines i=0..4, b-lines j=0..4, c-lines k = i-j in {-2..2} (the shaded hexagon, 19 junctions).
Each junction = Y of three memristors (a-node, b-node, c-node) to an internal node."""
import numpy as np
rng = np.random.default_rng(0)
N = 5
J = [(i, j) for i in range(N) for j in range(N) if abs(i - j) <= 2]
print("junctions:", len(J))
# line indices: a0..a4, b0..b4, c(-2..2) -> 15 line nodes, then one internal node per junction
la = lambda i: i; lb = lambda j: N + j; lc = lambda k: 2*N + k + 2
nL = 3*N; nT = nL + len(J)
g = {p: rng.uniform(0.1, 1.0, 3) for p in J}   # (g_a, g_b, g_c) per junction

def laplacian():
    L = np.zeros((nT, nT))
    for n, (i, j) in enumerate(J):
        c = nL + n
        for line, gv in zip((la(i), lb(j), lc(i-j)), g[(i, j)]):
            L[line, line] += gv; L[c, c] += gv; L[line, c] -= gv; L[c, line] -= gv
    return L

L = laplacian()
def solve(fixed, vals):
    """Fix voltages on 'fixed' nodes, all other nodes float; return node voltages and injected currents."""
    free = [n for n in range(nT) if n not in fixed]
    V = np.zeros(nT); V[fixed] = vals
    V[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fixed)] @ V[fixed])
    return V, L @ V

A = [la(i) for i in range(N)]; B = [lb(j) for j in range(N)]; C = [lc(k) for k in range(-2, 3)]

# 1) Drive a and b, hold c at virtual ground, read c currents. Is it linear in (Va, Vb)?
def read_c(Va, Vb):
    _, I = solve(A + B + C, np.r_[Va, Vb, np.zeros(N)]); return -I[C]
X = rng.normal(size=(200, 2*N)); Y = np.array([read_c(x[:N], x[N:]) for x in X])
M, *_ = np.linalg.lstsq(X, Y, rcond=None)
print("superposition residual (passive Y junctions):", np.abs(X @ M - Y).max())

# 2) Y-Delta check: effective a-b conductance at a junction = ga*gb/(ga+gb+gc)
ga, gb, gc = g[(2, 2)]
print("Y->Delta g_ab at (2,2):", ga*gb/(ga+gb+gc))

# 3) Float c-lines: effective a->b map is the Kron reduction (Schur complement)
keep = A + B; elim = [n for n in range(nT) if n not in keep]
Lk = L[np.ix_(keep, keep)] - L[np.ix_(keep, elim)] @ np.linalg.solve(L[np.ix_(elim, elim)], L[np.ix_(elim, keep)])
print("floating-c effective a-b conductance matrix (all 25 entries nonzero -> c layer couples non-crossing pairs):")
print(np.round(-Lk[:N, N:], 3))

# 4) Idealised 3-terminal multiplicative junction (e.g. memtransistor: I_c = w * x_i * y_j):
x = rng.normal(size=N); y = rng.normal(size=N)
out = {k: sum(x[i]*y[j] for (i, j) in J if i - j == k) for k in range(-2, 3)}
ref = np.correlate(x, y, mode="full")[N-1-2:N+2]
print("bilinear tri-grid c-outputs:", np.round([out[k] for k in range(-2, 3)], 4))
print("numpy cross-correlation lags -2..2:", np.round(ref, 4))
