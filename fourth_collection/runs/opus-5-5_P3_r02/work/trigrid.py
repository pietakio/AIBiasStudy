import numpy as np, itertools
N = 5
# Richard's labeling: c-line through junction R_ab is c = a - b + 2
nodes = [(a, b, a - b + 2) for a in range(N) for b in range(N) if 0 <= a - b + 2 < N]
outside = [(a, b) for a in range(N) for b in range(N) if not 0 <= a - b + 2 < N]
print("triple junctions:", len(nodes))
print("a-b crossings with no c-line:", outside)

# Ideal multiplicative junction (e.g. gated memtransistor): current into c-line = w * Va * Vb
rng = np.random.default_rng(1)
x, y = rng.normal(size=N), rng.normal(size=N)
w = np.ones((N, N))
Ic = np.zeros(N)
for a, b, c in nodes:
    Ic[c] += w[a, b] * x[a] * y[b]
full = np.correlate(x, y, mode="full")      # lags -(N-1)..(N-1)
lags = np.arange(-(N - 1), N)
print("tri-grid I_c      :", np.round(Ic, 4))
print("np.correlate lags -2..2:", np.round(full[(lags >= -2) & (lags <= 2)], 4))
