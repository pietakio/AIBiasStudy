import numpy as np
rng = np.random.default_rng(0)
N = 5
# Rachel's geometry: a-line i, b-line j meet everywhere; c-line k = i - j + 2 passes through
# the a-b crossing only when 0<=k<=4 (the shaded hexagon, 19 triple points).
triples = [(i, j, i-j+2) for i in range(N) for j in range(N) if 0 <= i-j+2 < N]
pairs_ab = [(i, j) for i in range(N) for j in range(N) if not (0 <= i-j+2 < N)]
print("triple points:", len(triples), " a-b-only crossings:", len(pairs_ab))

# ---------- Model 1: passive linear memristors, Y (star) of 3 arms at each triple point ----------
# Nodes: 15 driven lines (a0..4, b0..4, c0..4) + 19 floating star centres.
idx = lambda fam, n: {"a": 0, "b": 5, "c": 10}[fam] + n
M = 15 + len(triples)
G = np.zeros((M, M))
def link(p, q, g): G[p, q] -= g; G[q, p] -= g; G[p, p] += g; G[q, q] += g
for s, (i, j, k) in enumerate(triples):
    centre = 15 + s
    for fam, n in (("a", i), ("b", j), ("c", k)):
        link(idx(fam, n), centre, rng.uniform(0.1, 1.0))
for (i, j) in pairs_ab:
    link(idx("a", i), idx("b", j), rng.uniform(0.1, 1.0))
# Kron-reduce out floating centres -> effective 15x15 conductance matrix seen by the lines
L = G[:15, :15] - G[:15, 15:] @ np.linalg.solve(G[15:, 15:], G[15:, :15])
V = rng.normal(size=15)
I = L @ V
print("Effective network is a Laplacian (rows sum to 0):", np.allclose(L.sum(1), 0))
print("Same-family blocks are zero (a-a, b-b, c-c):",
      all(np.allclose(L[f:f+5, f:f+5] - np.diag(np.diag(L[f:f+5, f:f+5])), 0) for f in (0, 5, 10)))
print("=> currents are LINEAR in voltages: I = L V. Pairwise only (Y-Delta equivalence).")

# ---------- Model 2: 3-terminal multiplicative cell (e.g. FeFET / memtransistor in triode) ----------
# gate on c-line, channel between a-line (virtual ground) and b-line:  I_a += w_ijk * V_c * V_b
x = rng.normal(size=N)   # drive on b-lines
z = rng.normal(size=N)   # drive on c-lines
W = np.ones((N, N, N))   # all weights = 1
y = np.zeros(N)
for (i, j, k) in triples:
    y[i] += W[i, j, k] * x[j] * z[k]
full = np.convolve(x, z)  # length 9, index j+k
print("tri-grid output:      ", np.round(y, 4))
print("np.convolve(x,z)[2:7]:", np.round(full[2:7], 4))
print("match:", np.allclose(y, full[2:7]))
