"""
Tri-grid (three-family triangular crossbar) toy model, indexing taken from the sketch:
  a_i lines (red, down-right), b_j lines (yellow, horizontal), c_k lines (green, up-right).
  Node at a_i ∩ b_j lies on c_k with k = i - j + 2  (e.g. R00 sits on c2).
  The hexagon keeps |i-j| <= 2  -> 19 nodes (hexagon of side 3).
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("nodes in hexagon:", len(nodes))

# ---------- 1. PASSIVE: each 3-terminal junction = Delta of 3 conductances ----------
# wires are the circuit nodes: a0..a4, b0..b4, c0..c4  -> 15 nodes
idx = lambda fam, n: {"a": 0, "b": 5, "c": 10}[fam] + n
L = np.zeros((15, 15))                     # network Laplacian
G = {}
for (i, j, k) in nodes:
    for (p, q) in [(idx("a", i), idx("b", j)), (idx("b", j), idx("c", k)), (idx("c", k), idx("a", i))]:
        g = rng.uniform(0.1, 1.0)
        G[(p, q)] = g
        L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g

def solve(V_fixed):
    """V_fixed: dict node->voltage (sources / virtual grounds). Others float.
    Returns all node voltages and currents injected by sources."""
    fixed = sorted(V_fixed); free = [n for n in range(15) if n not in V_fixed]
    V = np.zeros(15); V[fixed] = [V_fixed[n] for n in fixed]
    if free:
        V[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fixed)] @ V[fixed])
    return V, L @ V          # injected current at each node

A = [idx("a", n) for n in range(N)]; B = [idx("b", n) for n in range(N)]; C = [idx("c", n) for n in range(N)]
def Ic(x, y):       # drive a with x, b with y, c at virtual ground, read c currents
    d = {**dict(zip(A, x)), **dict(zip(B, y)), **{c: 0.0 for c in C}}
    return -solve(d)[1][C]

x, y = rng.normal(size=N), rng.normal(size=N)
bilinear = Ic(x, y) - Ic(x, 0*y) - Ic(0*x, y) + Ic(0*x, 0*y)
print("\n[passive] bilinear (x*y) part of c-currents:", np.abs(bilinear).max(), " -> zero: purely linear")

# Kron reduction: drive a, ground b, let c FLOAT
Gba = -L[np.ix_(B, A)]; Gbc = -L[np.ix_(B, C)]; Gca = -L[np.ix_(C, A)]
Dc = np.diag(np.diag(L)[C])
V, inj = solve({**dict(zip(A, x)), **{b: 0.0 for b in B}})
Ib_sim = -inj[B]
Ib_pred = (Gba + Gbc @ np.linalg.inv(Dc) @ Gca) @ x
print("[passive, c floating] I_b sim :", np.round(Ib_sim, 4))
print("[passive, c floating] G_ba x + G_bc Dc^-1 G_ca x:", np.round(Ib_pred, 4))

# ---------- 2. GATED (memtransistor-like): b = gate, channel a->c, weight w ----------
# small-signal / triode idealisation: I_node = w * V_b(gate) * V_a  flowing into c (virtual ground)
def Ic_gated(x, y, w):
    out = np.zeros(N)
    for (i, j, k) in nodes:
        out[k] += w[(i, j)] * y[j] * x[i]
    return out
w1 = {(i, j): 1.0 for (i, j, k) in nodes}
I = Ic_gated(x, y, w1)
full = np.correlate(x, y, mode="full")       # lags -4..4  (index m=4 is lag 0)
print("\n[gated, w=1] I_c          :", np.round(I, 4))
print("[gated, w=1] xcorr lags -2..2:", np.round(full[2:7], 4), " (k = lag+2)")

# Read the a-family instead (gate b, channel c->a): i = j + k - 2  -> CONVOLUTION of y and z
z = rng.normal(size=N)
Ia = np.zeros(N)
for (i, j, k) in nodes:
    Ia[i] += y[j] * z[k]
conv = np.convolve(y, z)                     # index n = j+k, i = n-2
print("[gated, read a] I_a      :", np.round(Ia, 4))
print("[gated, read a] conv(y,z)[2:7]:", np.round(conv[2:7], 4), " (hexagon windows it)")
