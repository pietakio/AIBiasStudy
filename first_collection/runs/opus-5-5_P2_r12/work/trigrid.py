import numpy as np
rng = np.random.default_rng(0)
N = 5; C = 2                      # lines per family; offset so k = i - j + C
# junctions in the drawn hexagon: a_i, b_j, c_k meet where k = i - j + C
J = [(i, j, i - j + C) for i in range(N) for j in range(N) if 0 <= i - j + C < N]
print("junctions:", len(J))
print("a-b incidence (1 = a_i meets b_j inside hexagon):")
M = np.zeros((N, N), int)
for i, j, k in J: M[i, j] = 1
print(M)

# ---- 1) Passive star junction: three conductances to a floating centre node ----
g = rng.uniform(0.1, 1.0, (len(J), 3))
nL = 3 * N                         # line nodes: a0..a4, b0..b4, c0..c4
idx = lambda fam, n: fam * N + n
nT = nL + len(J)                   # plus one floating centre per junction
G = np.zeros((nT, nT))
def add(p, q, y):
    G[p, p] += y; G[q, q] += y; G[p, q] -= y; G[q, p] -= y
for m, (i, j, k) in enumerate(J):
    ctr = nL + m
    for f, n in enumerate((i, j, k)):
        add(idx(f, n), ctr, g[m, f])
# Kron reduction: eliminate floating centres -> effective line-to-line network
A, B, D = G[:nL, :nL], G[:nL, nL:], G[nL:, nL:]
Leff = A - B @ np.linalg.solve(D, B.T)
# compare with star-delta pairwise conductances
Ldelta = np.zeros((nL, nL))
for m, (i, j, k) in enumerate(J):
    s = g[m].sum(); nodes = [idx(0, i), idx(1, j), idx(2, k)]
    for p in range(3):
        for q in range(p + 1, 3):
            y = g[m, p] * g[m, q] / s
            Ldelta[nodes[p], nodes[p]] += y; Ldelta[nodes[q], nodes[q]] += y
            Ldelta[nodes[p], nodes[q]] -= y; Ldelta[nodes[q], nodes[p]] -= y
print("\nmax |Kron-reduced - star-delta pairwise| =", np.abs(Leff - Ldelta).max())
# linearity check: I(V1+V2) == I(V1)+I(V2)
V1, V2 = rng.normal(size=nL), rng.normal(size=nL)
print("superposition error:", np.abs(Leff @ (V1 + V2) - Leff @ V1 - Leff @ V2).max())

# ---- 2) Gated (memtransistor-like) junction: c-line modulates a-b conductance ----
# small-signal model: G_ab = W_ij * (1 + gamma * V_c); b-lines held at virtual ground
gamma = 1.0
x = rng.normal(size=N); z = rng.normal(size=N)
Wuni = np.ones((N, N))
Ib = np.zeros(N)
for i, j, k in J:
    Ib[j] += Wuni[i, j] * gamma * z[k] * x[i]       # the input-product term
# compare with a truncated cross-correlation sum_i x_i z_{i-j+C}
ref = np.array([sum(x[i] * z[i - j + C] for i in range(N) if 0 <= i - j + C < N) for j in range(N)])
print("\ngated b-currents   :", np.round(Ib, 4))
print("cross-correlation  :", np.round(ref, 4))
