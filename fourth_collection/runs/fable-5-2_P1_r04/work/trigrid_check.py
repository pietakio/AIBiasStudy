"""Sanity checks for the tri-grid (three wire families a, b, c) idea.
1) Two-terminal linear memristors between every pair of families (complete tripartite network):
   drive a, float b, hold c at virtual ground -> I_c = (G_ac^T + G_bc^T D^-1 G_ab^T) V_a ?
2) Lattice incidence in the drawing: c_k passes through node (i,j) iff i - j = k - 2.
   One multiplying 3-terminal element per node -> c currents = cross-correlation of a and b.
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5

# ---------- 1) full nodal analysis vs closed form ----------
Gab, Gbc, Gac = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))   # Gab[i,j], Gbc[j,k], Gac[i,k]
n = 3 * N
L = np.zeros((n, n))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i in range(N):
    for j in range(N):
        add(i, N + j, Gab[i, j]); add(N + i, 2 * N + j, Gbc[i, j]); add(i, 2 * N + j, Gac[i, j])
Va = rng.normal(size=N)
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
Vb = np.linalg.solve(L[b, b], -L[b, a] @ Va)          # b floating: zero net current, c at 0 V
V = np.concatenate([Va, Vb, np.zeros(N)])
Ic_into_ground = -(L @ V)[c]                          # current flowing from network into each c wire's TIA
D = np.diag(Gab.sum(0) + Gbc.sum(1))
closed = (Gac.T + Gbc.T @ np.linalg.inv(D) @ Gab.T) @ Va
print("1) max |nodal - closed form| =", np.abs(Ic_into_ground - closed).max())
print("   b-wire voltages are weighted averages: min/max Va =", Va.min().round(3), Va.max().round(3),
      "| Vb range =", Vb.min().round(3), Vb.max().round(3))

# ---------- 2) lattice incidence + correlation ----------
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N)]
inside = [(i, j, k) for i, j, k in nodes if 0 <= k < N]
missing = [(i, j) for i, j, k in nodes if not 0 <= k < N]
print("2) a-b crossings:", len(nodes), "| with a c wire through them:", len(inside), "| uncovered:", missing)
av, bv = rng.normal(size=N), rng.normal(size=N)
Ic = np.zeros(N)
for i, j, k in inside:
    Ic[k] += av[i] * bv[j]                             # ideal multiplying element, unit weight
full = np.correlate(av, bv, mode="full")               # lags -(N-1)..(N-1)
print("   c currents == central 5 lags of xcorr(a,b):", np.allclose(Ic, full[N - 1 - 2:N - 1 + 3]))
print("   c wires needed to cover all N^2 crossings:", len({k for _, _, k in nodes}), "(= 2N-1)")
