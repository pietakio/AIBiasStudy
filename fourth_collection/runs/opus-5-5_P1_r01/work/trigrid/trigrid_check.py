"""Tri-grid sanity checks.
Indexing read off the sketch: site R_ij sits on a-line i and b-line j;
the c-line through it is k = i - j + 2 (e.g. R02,R13,R24 share c0; R20,R31,R42 share c4)."""
import numpy as np
rng = np.random.default_rng(0)
N = 5
sites = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("sites in hexagon:", len(sites))   # 19, matches the drawing

# --- 1. Passive case: each site = floating node tied to a_i, b_j, c_k by 3 memristors (Y network).
# Full nodal analysis: drive a and b, hold c at virtual ground, read Ic.
def passive_Ic(Va, Vb, g):
    Ic = np.zeros(N)
    for s, (i, j, k) in enumerate(sites):
        ga, gb, gc = g[s]
        vn = (ga * Va[i] + gb * Vb[j]) / (ga + gb + gc)   # floating-node voltage
        Ic[k] += gc * vn
    return Ic
g = rng.uniform(0.1, 1.0, (len(sites), 3))
Va, Vb = rng.normal(size=N), rng.normal(size=N)
lin = passive_Ic(2 * Va, 2 * Vb, g) - 2 * passive_Ic(Va, Vb, g)
print("passive: linearity residual |I(2v) - 2I(v)| =", np.abs(lin).max())

# --- 2. Gated case: device between a_i and c_k whose conductance is set by b_j (a FET/memtransistor gate).
# Use full parallelogram (all 5x5 a-b crossings -> 2N-1 = 9 c-lines) for a complete correlation.
x, y = rng.uniform(0, 1, N), rng.uniform(0, 1, N)
W = np.ones((N, N))                   # stored weights (all 1 -> pure correlation)
Ic = np.zeros(2 * N - 1)
for i in range(N):
    for j in range(N):
        Ic[i - j + N - 1] += W[i, j] * y[j] * x[i]     # ideal triode: I ~ W * Vgate * Vds
print("gated tri-grid :", np.round(Ic, 4))
print("np.correlate   :", np.round(np.correlate(x, y, mode='full'), 4))

# with real triode physics I = k[(Vg-Vt)Vds - Vds^2/2]: show the error term and differential cancellation
Vt, xs = 0.0, 0.1 * x
def triode(Vg, Vd): return (Vg - Vt) * Vd - Vd**2 / 2
Ic_p = np.zeros(2*N-1); Ic_m = np.zeros(2*N-1)
for i in range(N):
    for j in range(N):
        Ic_p[i-j+N-1] += triode(1 + y[j], xs[i])   # gate = bias + y
        Ic_m[i-j+N-1] += triode(1 - y[j], xs[i])   # reference array, gate = bias - y
print("triode differential /2 vs ideal:",
      np.abs((Ic_p - Ic_m) / 2 - np.correlate(xs, y, 'full')).max())
