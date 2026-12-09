import numpy as np
rng = np.random.default_rng(0)
N = 5

def nodes(shape):
    # node (i,j) = a-line i crosses b-line j; c-line index set by lag d = i - j
    if shape == "hexagon":      # Rachel's shaded patch: |i-j| <= 2  -> 19 nodes, 5 c-lines
        return [(i, j) for i in range(N) for j in range(N) if abs(i - j) <= 2]
    return [(i, j) for i in range(N) for j in range(N)]  # full parallelogram: 25 nodes, 9 c-lines

def memtransistor_grid(x, y, W, shape):
    # gate on a-line (x_i), drain on b-line (y_j), source on c-line at virtual ground.
    # triode region: I ≈ k_ij * x_i * y_j  -> each c-line sums a product of two inputs
    out = {}
    for i, j in nodes(shape):
        out[i - j] = out.get(i - j, 0) + W[i, j] * x[i] * y[j]
    return np.array([out[d] for d in sorted(out)])

x, y = rng.normal(size=N), rng.normal(size=N)
ones = np.ones((N, N))
full = memtransistor_grid(x, y, ones, "full")
print("uniform weights, full patch, c-line currents (lags -4..4):\n", full.round(4))
print("np.correlate(x, y, full):\n", np.correlate(x, y, "full").round(4))
print("match:", np.allclose(full, np.correlate(x, y, "full")))
hexo = memtransistor_grid(x, y, ones, "hexagon")
print("hexagon patch = lags -2..2 only:", np.allclose(hexo, full[2:7]))

# passive case: delta of 3 conductances at each node -> still linear in voltages
def passive_b_currents(Va, Vc, Gab, Gcb):
    # b-lines held at virtual ground; a- and c-lines driven
    Ib = np.zeros(N)
    for i, j in nodes("hexagon"):
        k = i - j + 2
        Ib[j] += Gab[i, j] * Va[i] + Gcb[k, j] * Vc[k]
    return Ib
Gab, Gcb = rng.uniform(0, 1, (N, N)), rng.uniform(0, 1, (N, N))
Va1, Va2, Vc1, Vc2 = (rng.normal(size=N) for _ in range(4))
lin = np.allclose(passive_b_currents(Va1 + Va2, Vc1 + Vc2, Gab, Gcb),
                  passive_b_currents(Va1, Vc1, Gab, Gcb) + passive_b_currents(Va2, Vc2, Gab, Gcb))
print("passive tri-grid obeys superposition (purely linear):", lin)
