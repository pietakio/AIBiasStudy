"""Sanity checks for the tri-grid (three wire families at 60 deg) analysis."""
import numpy as np
rng = np.random.default_rng(0)
N, s = 5, 6          # 5 wires per family; triple points satisfy i + j + k = s

# 1. Incidence structure of the drawn lattice
triples = [(i, j, s - i - j) for i in range(N) for j in range(N) if 0 <= s - i - j < N]
print("triple points:", len(triples), "| per b-line:",
      [sum(1 for t in triples if t[1] == j) for j in range(N)])
print("pair-only crossings per wire-pair family:", N * N - len(triples))

# 2. Linear two-terminal devices: full nodal solve vs. Schur-complement formula
#    Drive A, float B, hold C at virtual ground.
GAB, GBC, GAC = (rng.uniform(0.1, 1, (N, N)) for _ in range(3))
L = np.zeros((3 * N, 3 * N))
A, B, C = (np.arange(N) + m * N for m in range(3))
def add(P, Q, G):
    for p in range(N):
        for q in range(N):
            g = G[p, q]
            L[P[p], P[p]] += g; L[Q[q], Q[q]] += g
            L[P[p], Q[q]] -= g; L[Q[q], P[p]] -= g
add(A, B, GAB); add(B, C, GBC); add(A, C, GAC)
VA = rng.normal(size=N)
VB = np.linalg.solve(L[np.ix_(B, B)], -L[np.ix_(B, A)] @ VA)       # KCL on floating B
IC_nodal = L[np.ix_(C, A)] @ VA + L[np.ix_(C, B)] @ VB             # current out of C nodes
DB = np.diag(GAB.sum(0) + GBC.sum(1))
IC_formula = -(GAC.T + GBC.T @ np.linalg.inv(DB) @ GAB.T) @ VA
print("Schur/Kron formula matches nodal solve:", np.allclose(IC_nodal, IC_formula))

# 3. Linear three-terminal (star) element at a triple point == delta of pairwise conductances
ga, gb, gc = rng.uniform(0.1, 1, 3)
S = ga + gb + gc
Lstar = np.diag([ga, gb, gc]) - np.outer([ga, gb, gc], [ga, gb, gc]) / S   # eliminate centre node
Ldelta = np.array([[ga*gb+ga*gc, -ga*gb, -ga*gc],
                   [-ga*gb, ga*gb+gb*gc, -gb*gc],
                   [-ga*gc, -gb*gc, ga*gc+gb*gc]]) / S
print("star == delta (no new linear degrees of freedom):", np.allclose(Lstar, Ldelta))

# 4. Gated (three-terminal, multiplicative) device at each triple point:
#    channel a_i -> b_j, conductance proportional to gate voltage on c_k, b at virtual ground.
a, c = rng.normal(size=N), rng.normal(size=N)
Ib = np.zeros(N)
for i, j, k in triples:
    Ib[j] += a[i] * c[k]
print("I_b[j] == np.convolve(a, c, 'same')[::-1]:",
      np.allclose(Ib, np.convolve(a, c, mode="same")[::-1]))
