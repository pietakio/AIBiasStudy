"""Numerical checks for the tri-grid (three wire families A, B, C) memristor network.

Indexing: A_i (i<l), B_j (j<m), C_k with k = i + j (k < l+m-1) on a parallelogram patch.
Kagome arrangement: each site (i,j) carries three pairwise devices
    G[i,j] : A_i - B_j
    H[i,j] : A_i - C_{i+j}
    K[i,j] : B_j - C_{i+j}
"""
import numpy as np

rng = np.random.default_rng(0)
l, m = 5, 4
n = l + m - 1
G, H, K = (rng.uniform(0.1, 1.0, (l, m)) for _ in range(3))

# Pairwise conductance matrices in (wire, wire) indexing
GAB = G.copy()
GAC = np.zeros((l, n))
GBC = np.zeros((m, n))
for i in range(l):
    for j in range(m):
        GAC[i, i + j] = H[i, j]
        GBC[j, i + j] = K[i, j]

print("devices: AB", np.count_nonzero(GAB), " AC", np.count_nonzero(GAC),
      " BC", np.count_nonzero(GBC), " (3*l*m =", 3 * l * m, ")")
print("GAC fill fraction:", np.count_nonzero(GAC) / GAC.size, "(banded)")

# Full weighted Laplacian, node order [A | B | C]
N = l + m + n
W = np.zeros((N, N))
W[:l, l:l + m] = GAB
W[:l, l + m:] = GAC
W[l:l + m, l + m:] = GBC
W = W + W.T
L = np.diag(W.sum(1)) - W
sA, sB, sC = slice(0, l), slice(l, l + m), slice(l + m, N)


def solve(fixed, float_idx):
    """fixed: dict node->voltage. Returns node voltages and injected currents."""
    V = np.zeros(N)
    fi = np.array(sorted(fixed))
    V[fi] = [fixed[q] for q in fi]
    if len(float_idx):
        fl = np.array(float_idx)
        V[fl] = np.linalg.solve(L[np.ix_(fl, fl)], -L[np.ix_(fl, fi)] @ V[fi])
    return V, L @ V


a = rng.normal(size=l)
b = rng.normal(size=m)

# Mode 1: drive A and B, C at virtual ground -> I_C = -(GAC^T a + GBC^T b)
fixed = {i: a[i] for i in range(l)} | {l + j: b[j] for j in range(m)} | {l + m + k: 0 for k in range(n)}
V, I = solve(fixed, [])
print("mode 1 (A,B driven, C read):", np.allclose(-I[sC], GAC.T @ a + GBC.T @ b))

# Mode 2: drive A, float B, C at virtual ground
fixed = {i: a[i] for i in range(l)} | {l + m + k: 0 for k in range(n)}
V, I = solve(fixed, list(range(l, l + m)))
DB = np.diag(GAB.sum(0) + GBC.sum(1))
Weff = GBC.T @ np.linalg.inv(DB) @ GAB.T + GAC.T
print("mode 2 (B floating) I_C = (GBC^T D^-1 GAB^T + GAC^T) a:", np.allclose(-I[sC], Weff @ a))
print("   rank of composed term:", np.linalg.matrix_rank(GBC.T @ np.linalg.inv(DB) @ GAB.T), "<= m =", m)

# Mode 3: drive A0 = 1 V, ground A1, float everything else -> nontrivial Laplacian solve
fixed = {0: 1.0, 1: 0.0}
fl = [q for q in range(N) if q not in fixed]
V, I = solve(fixed, fl)
print("mode 3 KCL residual on floating nodes:", np.abs(I[fl]).max())
LFF = L[np.ix_(fl, fl)]
print("   L_FF is non-diagonal SPD: cond =", round(np.linalg.cond(LFF), 2),
      " min eig =", round(np.linalg.eigvalsh(LFF).min(), 4))

# Bipartiteness: adjacent-only stack (no A-C devices) vs. full tri-grid
def has_odd_cycle(Wm):
    color = -np.ones(len(Wm), int)
    for s in range(len(Wm)):
        if color[s] >= 0:
            continue
        color[s] = 0
        stack = [s]
        while stack:
            u = stack.pop()
            for v in np.nonzero(Wm[u])[0]:
                if color[v] < 0:
                    color[v] = 1 - color[u]
                    stack.append(v)
                elif color[v] == color[u]:
                    return True
    return False

W2 = W.copy(); W2[:l, l + m:] = 0; W2[l + m:, :l] = 0
print("adjacent-only stack has odd cycles:", has_odd_cycle(W2), "| full tri-grid:", has_odd_cycle(W))

# Three-terminal (gated) device at triple points: I_C[k] = sum_{i+j=k} M_ij a_i b_j
M = rng.uniform(0.1, 1.0, (l, m))
def trilinear(Mw, a, b):
    y = np.zeros(n)
    for i in range(l):
        for j in range(m):
            y[i + j] += Mw[i, j] * a[i] * b[j]
    return y
print("gated tri-grid, uniform weights == np.convolve(a,b):",
      np.allclose(trilinear(np.ones((l, m)), a, b), np.convolve(a, b)))
print("gated tri-grid, general weights = antidiagonal sums of M o (a b^T):",
      np.allclose(trilinear(M, a, b),
                  [np.trace(np.fliplr(M * np.outer(a, b)), offset=m - 1 - k) for k in range(n)]))
