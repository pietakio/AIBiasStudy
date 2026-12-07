"""Quick sanity checks for the tri-grid (three wire families on a triangular lattice).

Indexing read off Rachel's sketch: wire a_i, b_j, c_k all meet at one node iff k = i - j + 2.
"""
import numpy as np

rng = np.random.default_rng(0)
n = 5
OFF = 2  # k = i - j + OFF

# ---- 1. Geometry: which a-b crossings also have a c wire? -------------------
triple = [(i, j, i - j + OFF) for i in range(n) for j in range(n) if 0 <= i - j + OFF < n]
missing = [(i, j) for i in range(n) for j in range(n) if not 0 <= i - j + OFF < n]
print(f"triple points: {len(triple)}   a-b crossings with no c wire: {missing}")

# ---- 2. Passive version: a memristor on every pair at every node (a 'delta') -
Gab = np.zeros((n, n)); Gac = np.zeros((n, n)); Gbc = np.zeros((n, n))
for i, j, k in triple:
    Gab[i, j], Gac[i, k], Gbc[j, k] = rng.uniform(0.1, 1.0, 3)

# Full nodal analysis over the 15 wires (ideal wires, ohmic devices).
N = 3 * n
L = np.zeros((N, N))
def stamp(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i, j, k in triple:
    stamp(i, n + j, Gab[i, j]); stamp(i, 2 * n + k, Gac[i, k]); stamp(n + j, 2 * n + k, Gbc[j, k])

Va = rng.uniform(-1, 1, n)
Vb = np.zeros(n)                      # b wires held at virtual ground (current sensed)
c = slice(2 * n, 3 * n)               # c wires float: net current = 0
known = np.concatenate([Va, Vb])
Vc = np.linalg.solve(L[c, c], -L[c, :2 * n] @ known)
V = np.concatenate([known, Vc])
Ib_circuit = -(L @ V)[n:2 * n]        # current flowing INTO each b wire's sense amp

Dc = np.diag(Gac.sum(0) + Gbc.sum(0))
Geff = Gab.T + Gbc @ np.linalg.inv(Dc) @ Gac.T
print("floating-c: circuit == (Gab^T + Gbc Dc^-1 Gac^T) Va ?", np.allclose(Ib_circuit, Geff @ Va))
print("floating-c: each Vc is a weighted mean of its neighbours?",
      np.allclose(Vc, (Gac.T @ Va + Gbc.T @ Vb) / np.diag(Dc)))

# c also grounded -> collapses to two ordinary crossbars read out side by side
print("all-grounded: Ib == Gab^T Va (plain crossbar)?",
      np.allclose(Gab.T @ Va, [sum(Gab[i, j] * Va[i] for i in range(n)) for j in range(n)]))

# ---- 3. Gated version: one 3-terminal device per node, I = g * Vgate * Vdrive -
a, b, cv = rng.uniform(-1, 1, n), rng.uniform(-1, 1, n), rng.uniform(-1, 1, n)

Ib = np.zeros(n)                      # drive a, gate with c, read b (uniform g = 1)
for i, j, k in triple:
    Ib[j] += a[i] * cv[k]
corr = np.correlate(a, cv, "full")    # lags -(n-1)..(n-1); centre index n-1
print("read b: I_b[j] == cross-correlation of a and c at lag j-2 ?",
      np.allclose(Ib, [corr[(n - 1) + (j - OFF)] for j in range(n)]))

Ia = np.zeros(n)                      # drive b, gate with c, read a
for i, j, k in triple:
    Ia[i] += b[j] * cv[k]
conv = np.convolve(b, cv, "full")     # index m = j + k
print("read a: I_a[i] == convolution of b and c at index i+2 ?",
      np.allclose(Ia, [conv[i + OFF] for i in range(n)]))
