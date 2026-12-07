"""
Tri-grid (triangular-lattice) crossbar analysis, following trigrid_sketch.jpg.

Line families: a (red, Va0..Va4), b (yellow, Vb0..Vb4), c (green, Vc0..Vc4).
Nodes are labelled R_ij = (a-index i, b-index j) as in the sketch.
"""
import numpy as np

N = 5
rng = np.random.default_rng(0)

# ---------------------------------------------------------------- 1. Lattice
# In a triangular grid, each vertex lies on exactly one line of each family,
# so the c-index is fixed by (i, j). Matching the sketch's labels
# (row b0 holds R00..R20, row b4 holds R24..R44): k = i - j + 2.
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N)
         if 0 <= i - j + 2 < N]
print(f"Nodes inside the hexagon: {len(nodes)}  (formula (3N^2+1)/4 = {(3*N*N+1)//4})")
print("Nodes per c-line:", [sum(1 for n in nodes if n[2] == k) for k in range(N)])

# ------------------------------------- 2. Passive model: Y-star of memristors
# Each vertex: three memristors (Ga, Gb, Gc) from a floating centre node to
# the a, b and c lines. Drive a and b with voltage sources and hold c at
# virtual ground (TIA). Each centre node then has voltage
# (Ga*Va + Gb*Vb)/(Ga+Gb+Gc), so the solution is exact per node.
G = {n: rng.uniform(1e-5, 1e-4, 3) for n in nodes}   # siemens

def passive_Ic(Va, Vb):
    Ic = np.zeros(N)
    for (i, j, k), (ga, gb, gc) in G.items():
        vm = (ga * Va[i] + gb * Vb[j]) / (ga + gb + gc)
        Ic[k] += gc * vm
    return Ic

Va, Vb = rng.uniform(-0.2, 0.2, N), rng.uniform(-0.2, 0.2, N)
sup_err = np.max(np.abs(passive_Ic(Va, Vb) - passive_Ic(Va, 0*Vb) - passive_Ic(0*Va, Vb)))
print(f"\nPassive Y-star: superposition error = {sup_err:.2e}  -> strictly linear, no Va*Vb terms")

# Y-Delta equivalence: the star equals pairwise conductances G_ac = ga*gc/S, etc.
Gac = np.zeros((N, N)); Gbc = np.zeros((N, N))
for (i, j, k), (ga, gb, gc) in G.items():
    S = ga + gb + gc
    Gac[k, i] += ga * gc / S
    Gbc[k, j] += gb * gc / S
delta_err = np.max(np.abs(passive_Ic(Va, Vb) - (Gac @ Va + Gbc @ Vb)))
print(f"Y-Delta equivalent (I_c = G_ac Va + G_bc Vb) error = {delta_err:.2e}")
print("=> same result as an ordinary 5x10 crossbar with input [Va; Vb]")

# ------------------- 3. Three-terminal multiplicative cell (gate on one line)
# Cell = memtransistor / 1T1R in triode: I ~ g_ij * (Vg - Vt) * Vds.
# Drain on a-line, gate on c-line, source on b-line held at virtual ground.
#   I_b[j] = sum_i g_ij * (Vc[i-j+2] - Vt) * Va[i]
# Uniform g gives cross-correlation of the two input vectors.
def mult_Ib(Va, Vc, g, Vt=0.0):
    Ib = np.zeros(N)
    for (i, j, k) in nodes:
        Ib[j] += g[i, j] * (Vc[k] - Vt) * Va[i]
    return Ib

x = rng.normal(size=N)              # signal on a-lines
h = rng.normal(size=N)              # signal on c-lines
Ib = mult_Ib(x, h, np.ones((N, N)))
# Reference: I_b[j] = sum_i x[i] h[i-j+2]
ref = np.array([sum(x[i] * h[i - j + 2] for i in range(N) if 0 <= i - j + 2 < N)
                for j in range(N)])
full = np.correlate(h, x, mode="full")   # all 2N-1 lags
print(f"\nMultiplicative cell, uniform g: max |I_b - correlation| = {np.max(np.abs(Ib - ref)):.2e}")
print("I_b       :", np.round(Ib, 4))
print("np.correlate(h, x) lags 0..8, central 5 shown:", np.round(full[2:7][::-1], 4))
print("Hexagon -> only the central N lags; full rhombus (all 25 cells) needs 2N-1 = 9 c-lines.")
