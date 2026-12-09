"""Tri-grid sanity checks: geometry, passive (linear) behaviour, bilinear junctions."""
import numpy as np
rng = np.random.default_rng(0)
n = 5
# --- 1. Geometry: triangular lattice, b horizontal, a descending-right, c ascending-right.
# Lattice point = u*e1 + v*e2, e1=(1,0), e2=(1/2, sqrt3/2). b_j: v=j. c-lines: u=const. a-lines: u+v=const.
# Using Rachel's labels R_ij = a_i ∩ b_j, find which c-line passes through each a-b crossing.
triples = []
for i in range(n):
    for j in range(n):
        k = i - j + 2          # candidate rule read off the sketch (R00->c2, R02->c0)
        if 0 <= k < n:
            triples.append((i, j, k))
print("triple junctions:", len(triples), "(sketch's hexagon has 19)")
print("a-b crossings with no c-line:", [(i, j) for i in range(n) for j in range(n) if not 0 <= i-j+2 < n])

# --- 2. Passive network: each triple junction = Y of three memristor conductances to an internal node.
# Drive a and b with voltages, hold c at virtual ground, read c currents. Nodal analysis.
ga, gb, gc = (rng.uniform(0.1, 1, len(triples)) for _ in range(3))
def passive_Ic(x, y):
    Ic = np.zeros(n)
    for t, (i, j, k) in enumerate(triples):        # internal node is isolated except via its 3 arms
        Vn = (ga[t]*x[i] + gb[t]*y[j] + gc[t]*0.0) / (ga[t] + gb[t] + gc[t])
        Ic[k] += gc[t] * Vn
    return Ic
x, y = rng.normal(size=n), rng.normal(size=n)
lhs = passive_Ic(x, y)
rhs = passive_Ic(x, 0*y) + passive_Ic(0*x, y)
print("passive superposition error:", np.abs(lhs - rhs).max())   # ~0 => linear, no x*y terms

# --- 3. Three-terminal junction (gate on b, channel a->c), triode approx I = w*(Vg - Vt)*Vds.
w = np.ones(len(triples)); Vt = np.zeros(len(triples))
def bilinear_Ic(x, y):
    Ic = np.zeros(n)
    for t, (i, j, k) in enumerate(triples):
        Ic[k] += w[t] * (y[j] - Vt[t]) * x[i]
    return Ic
z = bilinear_Ic(x, y)
full = np.correlate(x, y, mode="full")        # lags -(n-1)..(n-1); lag L = i - j
print("bilinear c-currents      :", np.round(z, 4))
print("np.correlate lags -2..+2 :", np.round(full[n-1-2:n-1+3], 4))
