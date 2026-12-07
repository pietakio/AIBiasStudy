"""Tri-grid sanity checks, using the indexing from the sketch:
a-line i, b-line j and c-line k meet at one point iff k = i - j + 2 (N = 5)."""
import numpy as np
rng = np.random.default_rng(0)
N, OFF = 5, 2
sites = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
print("triple points:", len(sites), "(a-b crossings: 25; the other 6 have |i-j|>2 -> your dashed lines)")

# ---- 1. Passive: three 2-terminal memristors per site (a-b, b-c, a-c), full nodal analysis
def passive_currents(V_a, V_b, V_c, G):
    # every line is driven, so each device sees V_m - V_n and the currents just add up
    I = {"a": np.zeros(N), "b": np.zeros(N), "c": np.zeros(N)}
    V = {"a": V_a, "b": V_b, "c": V_c}
    for (i, j, k), (gab, gbc, gac) in zip(sites, G):
        for (p, m), (q, n), g in [(("a", i), ("b", j), gab), (("b", j), ("c", k), gbc), (("a", i), ("c", k), gac)]:
            cur = g * (V[p][m] - V[q][n]); I[p][m] -= cur; I[q][n] += cur
    return np.concatenate([I["a"], I["b"], I["c"]])
G = rng.uniform(0.1, 1, (len(sites), 3))
x1, x2 = rng.normal(size=(2, 3 * N))
f = lambda v: passive_currents(v[:N], v[N:2*N], v[2*N:], G)
print("passive superposition error:", np.abs(f(x1 + x2) - f(x1) - f(x2)).max(), "-> purely linear, I = L v")

# ---- 2. Gated device: a = source (input x), b = gate (input y), c = drain at virtual ground
# triode-region FET/memtransistor: I = w * (V_g - V_t) * V_ds  (small V_ds)
x = rng.normal(size=N) * 0.05      # small source voltages
y = rng.uniform(0, 1, N)           # gate overdrive (V_g - V_t), >= 0
w = np.ones(len(sites))            # uniform stored weights
I_c = np.zeros(N)
for (i, j, k), wij in zip(sites, w):
    I_c[k] += wij * y[j] * x[i]
ref = np.array([sum(x[i] * y[i - k + OFF] for i in range(N) if 0 <= i - k + OFF < N) for k in range(N)])
print("gated output   :", np.round(I_c, 5))
print("x (*) y at lags:", np.round(ref, 5))
print("equals np.correlate lags -2..2:", np.allclose(I_c, np.correlate(x, y, "full")[N-1-OFF:N+OFF]))
