"""Tri-grid memristor sketch: geometry from Richard's drawing.
a-lines (red) 0..4, b-lines (yellow) 0..4, c-lines (green) 0..4.
Triple nodes where c = a - b + 2  (|a-b| <= 2  -> 19 hexagon nodes)."""
import numpy as np
rng = np.random.default_rng(0)
N = 5
nodes = [(a, b, a - b + 2) for a in range(N) for b in range(N) if abs(a - b) <= 2]
print("triple nodes:", len(nodes))

# ---------- 1) Passive Y-junction at each node (3 memristors to a hub) ----------
# Unknowns: hub voltages. Lines are driven (a,b) or held at virtual ground (c).
g = {n: rng.uniform(0.1, 1.0, 3) for n in nodes}          # (g_a, g_b, g_c)
def c_currents(Va, Vb):
    Ic = np.zeros(N)
    for (a, b, c) in nodes:
        ga, gb, gc = g[(a, b, c)]
        hub = (ga*Va[a] + gb*Vb[b] + gc*0.0) / (ga + gb + gc)
        Ic[c] += gc * hub                                    # current into grounded c-line
    return Ic
x, y = rng.normal(size=N), rng.normal(size=N)
lhs = c_currents(x, y)
rhs = c_currents(x, 0*y) + c_currents(0*x, y)
print("passive superposition holds (linear!):", np.allclose(lhs, rhs))
print("doubling x and y doubles output      :", np.allclose(c_currents(2*x, 2*y), 2*lhs))

# Y-Delta check: same terminal behaviour as pairwise conductances g_i g_j / sum
def c_currents_delta(Va, Vb):
    Ic = np.zeros(N)
    for (a, b, c) in nodes:
        ga, gb, gc = g[(a, b, c)]; S = ga + gb + gc
        Ic[c] += (ga*gc/S)*Va[a] + (gb*gc/S)*Vb[b]
    return Ic
print("Y hub == Delta-equivalent            :", np.allclose(lhs, c_currents_delta(x, y)))

# ---------- 2) Gated (3-terminal) node: I_c += w_ab * V_a * V_b ----------
def gated(Va, Vb, w):
    Ic = np.zeros(N)
    for (a, b, c) in nodes:
        Ic[c] += w[a, b] * Va[a] * Vb[b]
    return Ic
ones = np.ones((N, N))
corr = np.correlate(x, y, mode="full")       # lags -(N-1)..(N-1)
print("gated, w=1 -> cross-correlation lags -2..2:",
      np.allclose(gated(x, y, ones), corr[N-1-2:N-1+3]))

# Full rhombus (2N-1 = 9 c-lines, c = a + b): polynomial multiplication
p, q = np.array([1, 2, 3, 0, 0.]), np.array([4, 5, 0, 0, 0.])
Ic = np.zeros(2*N - 1)
for a in range(N):
    for b in range(N):
        Ic[a + b] += p[a] * q[b]
print("rhombus c=a+b, w=1 -> (1+2t+3t^2)(4+5t) =", Ic[:4], " numpy:", np.convolve(p, q)[:4])
