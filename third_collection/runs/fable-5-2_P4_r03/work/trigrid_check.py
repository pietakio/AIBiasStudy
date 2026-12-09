"""Sanity checks for the tri-grid (three wire families on a triangular lattice).

Indexing follows the sketch: a-wire i, b-wire j, and the c-wire through the
crossing R_ij is k = i - j + (N-1)/2, kept only if 0 <= k < N.
"""
import itertools
import numpy as np

rng = np.random.default_rng(0)
N = 5
OFF = (N - 1) // 2
sites = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
print(f"triple points for {N}+{N}+{N} wires: {len(sites)}  (a x b crossings: {N*N})")

# 1. How many wires can two different sites share?
shared = max(sum(p == q for p, q in zip(s, t)) for s, t in itertools.combinations(sites, 2))
print(f"max wires shared by two distinct sites: {shared}")

# 2. Multiplying (three-terminal) device at each site: I_site = w * a_i * b_j, collected on c_k
a, b = rng.normal(size=N), rng.normal(size=N)
I_c = np.zeros(N)
for i, j, k in sites:
    I_c[k] += a[i] * b[j]
full = np.correlate(a, b, mode="full")          # lags -(N-1) .. (N-1)
band = full[(N - 1) - OFF:(N - 1) + OFF + 1]    # lags -OFF .. OFF
print("c-wire currents      :", np.round(I_c, 4))
print("np.correlate (centre):", np.round(band, 4))
print("match:", np.allclose(I_c, band))

# 3. Linear two-terminal devices: pairwise conductances a-b, b-c, a-c at every site.
#    Drive A, hold C at 0 V, leave the B wires floating, and solve the full network.
def run(with_ac):
    nA, nB, nC = range(N), range(N, 2 * N), range(2 * N, 3 * N)
    L = np.zeros((3 * N, 3 * N))
    Gab, Gbc, Gac = np.zeros((N, N)), np.zeros((N, N)), np.zeros((N, N))
    def add(p, q, g):
        L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
    for i, j, k in sites:
        Gab[i, j] = rng.uniform(0.1, 1); add(nA[i], nB[j], Gab[i, j])
        Gbc[j, k] = rng.uniform(0.1, 1); add(nB[j], nC[k], Gbc[j, k])
        if with_ac:
            Gac[i, k] = rng.uniform(0.1, 1); add(nA[i], nC[k], Gac[i, k])
    VA = rng.normal(size=N)
    A, B, C = list(nA), list(nB), list(nC)
    VB = np.linalg.solve(L[np.ix_(B, B)], -L[np.ix_(B, A)] @ VA)
    I_into_C = -(L[np.ix_(C, A)] @ VA + L[np.ix_(C, B)] @ VB)   # current delivered to the grounded C wires
    D = np.diag(Gab.sum(0) + Gbc.sum(1))                         # total conductance hanging on each B wire
    formula = (Gac.T + Gbc.T @ np.linalg.inv(D) @ Gab.T) @ VA
    VB_avg = (Gab.T @ VA) / np.diag(D)                           # B wires = weighted average (C at 0 V)
    return np.allclose(I_into_C, formula), np.allclose(VB, VB_avg)

print("chain A-B-C, B floating: I_C = Gbc^T D^-1 Gab^T V_A ?", run(False))
print("with direct A-C devices: I_C = (Gac^T + Gbc^T D^-1 Gab^T) V_A ?", run(True))

# 4. Two simultaneous 'hits': can wire-level readout tell which sites they were?
def ambiguous(use_c):
    n = 0
    for s, t in itertools.combinations(sites, 2):
        sig = lambda u, v: tuple(frozenset(x) for x in zip(u, v))[: 3 if use_c else 2]
        others = [(u, v) for u, v in itertools.combinations(sites, 2)
                  if {u, v} != {s, t} and sig(u, v) == sig(s, t)]
        n += bool(others)
    return n
total = len(sites) * (len(sites) - 1) // 2
print(f"site pairs with a look-alike pair: a,b only {ambiguous(False)}/{total}; a,b,c {ambiguous(True)}/{total}")
