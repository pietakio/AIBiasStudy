"""Tri-grid toy model, using the indexing from the sketch.
Triple points: a_i, b_j, c_k meet when k = i - j + 2 (5 lines per family).
Model A: linear passive conductance at each junction (lines clamped).
Model B: 3-terminal multiplicative junction, I(a_i -> b_j) = W_ij * V_a,i * V_c,k.
"""
import numpy as np
N, OFF = 5, 2
triples = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
print("triple points:", len(triples))
for j in reversed(range(N)):
    print(f"  b{j}:", " ".join(f"R{i}{j}(c{k})" for i, jj, k in triples if jj == j))

rng = np.random.default_rng(0)
x, y = rng.normal(size=N), rng.normal(size=N)   # V_a, V_c

# Model B with uniform weights -> output on b is a cross-correlation of x and y
W = np.ones((N, N))
Ib = np.zeros(N)
for i, j, k in triples:
    Ib[j] += W[i, j] * x[i] * y[k]
ref = np.array([sum(x[i] * y[i - j + OFF] for i in range(N) if 0 <= i - j + OFF < N) for j in range(N)])
full = np.correlate(x, y, mode="full")           # lags -(N-1)..(N-1)
print("tri-grid I_b      :", np.round(Ib, 4))
print("direct formula    :", np.round(ref, 4))
print("np.correlate slice:", np.round(full[N - 1 - OFF + np.arange(N)][::1], 4))
