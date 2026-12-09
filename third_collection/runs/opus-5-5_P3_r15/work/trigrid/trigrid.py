import numpy as np
rng = np.random.default_rng(0)
N = 5
# From the sketch: c-line k passes through crossing (a_i, b_j) when k = i - j + 2
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple junctions:", len(nodes), "(the shaded hexagon); a-b-only crossings:", N*N - len(nodes))

# --- Case 1: passive linear junctions (any 3-terminal resistor = a Delta of 3 conductances)
# Nodal analysis: drive a and c lines, b lines held at virtual ground, read b currents.
def passive_out(Va, Vc, G):
    Ib = np.zeros(N)
    for (i, j, k) in nodes:
        gab, gbc, gca = G[(i, j)]
        Ib[j] += gab * Va[i] + gbc * Vc[k]   # Delta: current into b from a and from c
    return Ib
G = {(i, j): rng.uniform(0.1, 1, 3) for (i, j, k) in nodes}
x, y = rng.normal(size=N), rng.normal(size=N)
lhs = passive_out(x, y, G)
rhs = passive_out(x, 0*y, G) + passive_out(0*x, y, G)
print("passive: superposition holds ->", np.allclose(lhs, rhs), "(so only sums of linear maps, no x*y terms)")

# --- Case 2: gated junction (memtransistor/FeFET in triode): I = w * V_gate * V_drain
# a = drain inputs x, c = gate inputs y, b = output (virtual ground)
def gated_out(x, y, W):
    Ib = np.zeros(N)
    for (i, j, k) in nodes:
        Ib[j] += W[i, j] * x[i] * y[k]
    return Ib
W = np.ones((N, N))
out = gated_out(x, y, W)
# compare with cross-correlation: I_j = sum_i x_i y_{i-j+2}, i.e. lag (2-j)
ref = np.array([sum(x[i] * y[i - j + 2] for i in range(N) if 0 <= i - j + 2 < N) for j in range(N)])
full = np.correlate(y, x, mode="full")   # full cross-correlation, lags -(N-1)..(N-1)
print("gated, W=1, b-currents:", np.round(out, 3))
print("matches cross-correlation lags +2..-2:", np.allclose(out, ref), np.allclose(out, full[N-1-2:N-1+3][::-1]) or np.allclose(out, full[N-1-2:N-1+3]))
