import numpy as np
rng = np.random.default_rng(0)
n = 5
# Vertices of Rachel's hexagon: a-line i, b-line j, c-line k = i - j + 2
V = [(i, j, i - j + 2) for i in range(n) for j in range(n) if abs(i - j) <= 2]
print("number of triple-junction vertices:", len(V))   # her drawing has 19

# ---------- Mode A: three 2-terminal memristors per vertex (a-b, b-c, a-c) ----------
Gab = np.zeros((n, n)); Gbc = np.zeros((n, n)); Gac = np.zeros((n, n))
for i, j, k in V:
    Gab[i, j] = rng.uniform(0.1, 1); Gbc[j, k] = rng.uniform(0.1, 1); Gac[i, k] = rng.uniform(0.1, 1)

# Drive a with x, hold b at virtual ground, leave c FLOATING -> nodal analysis
x = rng.uniform(-1, 1, n)
Dc = np.diag(Gac.sum(0) + Gbc.sum(0))           # total conductance on each c line
Vc = np.linalg.solve(Dc, Gac.T @ x)              # KCL on floating c nodes
Ib_sim = Gab.T @ x + Gbc @ Vc                    # current into each virtual-ground b line
Geff = Gab.T + Gbc @ np.linalg.inv(Dc) @ Gac.T   # Schur complement / Kron reduction prediction
print("floating-layer Schur complement matches:", np.allclose(Ib_sim, Geff @ x))

# ---------- Mode B: multiplicative cell (memristor a-b, gated by c, e.g. 1T1R w/ PWM gate) ----------
z = rng.uniform(0, 1, n)                          # duty cycle on c lines
W = np.ones((n, n))                               # uniform weights
Q_b = np.zeros(n); Q_c = np.zeros(n)
for i, j, k in V:
    Q_b[j] += W[i, j] * x[i] * z[k]               # read out on b lines
y = rng.uniform(-1, 1, n)                         # now drive a=x, b=y, read c
for i, j, k in V:
    Q_c[k] += x[i] * y[j]
# Compare to cross-correlation: c_k collects sum over i - j = k - 2
corr = np.correlate(x, y, mode="full")            # lags -(n-1)..(n-1)
lags = np.arange(-(n - 1), n)
print("c-line readout  :", np.round(Q_c, 4))
print("xcorr lags -2..2:", np.round(corr[(lags >= -2) & (lags <= 2)], 4))
