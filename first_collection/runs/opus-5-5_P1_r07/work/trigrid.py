import numpy as np
rng = np.random.default_rng(0)
N = 5
# Lattice: a_i (down-right), b_j (horizontal), c_k (up-right). Triple node at (i,j) iff c-line exists: k = i - j + 2 in [0,N)
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("a-b crossings:", N*N, " triple nodes:", len(nodes))
for k in range(N):
    print(f" c{k} passes through", [f"R{i}{j}" for i, j, kk in nodes if kk == k])

# ---- 1) Passive star (Y) cell: three memristors from a, b, c lines to a floating internal node
g = {n: rng.uniform(0.1, 1.0, 3) for n in nodes}   # (g_a, g_b, g_c) per node
def passive_out(Va, Vb):           # c lines held at virtual ground (TIAs), return currents into c lines
    Ic = np.zeros(N)
    for (i, j, k) in nodes:
        ga, gb, gc = g[(i, j, k)]
        Vn = (ga*Va[i] + gb*Vb[j]) / (ga + gb + gc)
        Ic[k] += gc * Vn
    return Ic
x, y = rng.normal(size=N), rng.normal(size=N)
lin_err = np.abs(passive_out(x, y) - passive_out(x, 0*y) - passive_out(0*x, y)).max()
print("\nPassive Y cells: superposition error =", lin_err, "-> output is A@x + B@y (linear)")

# ---- 2) Multiplicative 3-terminal cell (e.g. FET/memtransistor in triode):
#   gate on a-line, drain on b-line, source on virtual-ground c-line:  I = w_ij * x_i * y_j
def bilinear_out(x, y, w):
    Ic = np.zeros(N)
    for (i, j, k) in nodes:
        Ic[k] += w[i, j] * x[i] * y[j]
    return Ic
ones = np.ones((N, N))
corr = np.correlate(x, y, mode="full")       # lags -(N-1)..(N-1); lag d = sum_i x[i+d] y[i]
lags = np.arange(-(N-1), N)
print("\nUnit-weight bilinear cells, c-line currents:", np.round(bilinear_out(x, y, ones), 4))
print("np.correlate(x,y) at lags -2..2:          ", np.round(corr[np.abs(lags) <= 2], 4))

# ---- 3) Threshold-programmed cell (FeFET-like): I = k*(x_i - theta_ij)*y_j
theta = rng.normal(size=(N, N))
out = bilinear_out(x, y, ones) - bilinear_out(np.ones(N), y, theta)  # sum (x_i - th_ij) y_j
direct = np.zeros(N)
for (i, j, k) in nodes: direct[k] += (x[i] - theta[i, j]) * y[j]
print("\nFeFET cell = correlation - stored-matrix MVM, check:", np.allclose(out, direct))
