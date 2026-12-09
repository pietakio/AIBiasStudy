"""Tri-grid model based on the sketch: a-lines i, b-lines j, c-lines k, with nodes at k = i - j + 2 (hexagon |i-j|<=2)."""
import numpy as np
rng = np.random.default_rng(0)
N, OFF = 5, 2
nodes = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
print("number of triple junctions:", len(nodes))  # 19 = hexagon of side 3

# --- (1) Passive Delta junction: three 2-terminal conductances per node; drive a,c, read b at virtual ground
Gab = {n: rng.uniform(1, 10) for n in nodes}; Gcb = {n: rng.uniform(1, 10) for n in nodes}
def passive(Va, Vc):
    Ib = np.zeros(N)
    for (i, j, k) in nodes:
        Ib[j] += Gab[(i, j, k)] * Va[i] + Gcb[(i, j, k)] * Vc[k]
    return Ib
x, y = rng.normal(size=N), rng.normal(size=N)
print("passive superposition error:", np.abs(passive(x, y) - passive(x, 0*y) - passive(0*x, y)).max())

# --- (2) Gated junction: a = drain, b = source (virtual ground), c = gate
#     triode model: I = beta*W_n*[(Vg - Vt)*Vds - Vds^2/2]
beta, Vt = 1e-4, 0.3
W = {n: 1.0 for n in nodes}  # uniform weights -> pure cross-correlation
def gated(Vds, Vg):
    Ib = np.zeros(N)
    for (i, j, k) in nodes:
        Ib[j] += beta * W[(i, j, k)] * ((Vg[k] - Vt) * Vds[i] - 0.5 * Vds[i]**2)
    return Ib
xs = 0.05 * x            # small drain-source signals
yg = 1.0 + 0.3 * y       # gate voltages biased above threshold
I = gated(xs, yg)
# ideal target: lag-limited cross-correlation  C_j = sum_k x_{j+k-2} * (yg_k - Vt)
target = np.array([sum(xs[j + k - OFF] * (yg[k] - Vt) for k in range(N) if 0 <= j + k - OFF < N) for j in range(N)])
print("gated output / beta :", np.round(I / beta, 5))
print("ideal correlation   :", np.round(target, 5))
print("relative error from Vds^2 term:", np.linalg.norm(I/beta - target) / np.linalg.norm(target))
# Bilinearity check: scaling the gate overdrive scales output (no superposition)
print("is output additive in (x,y)? ", np.allclose(gated(xs, yg), gated(xs, Vt+0*yg) + gated(0*xs, yg)))
