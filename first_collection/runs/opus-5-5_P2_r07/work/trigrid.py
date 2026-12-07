import numpy as np
rng = np.random.default_rng(0)
N = 5
# Triple points read from the sketch: a-line i, b-line j, c-line k = i - j + 2
pts = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple points:", len(pts))

# --- 1. Passive Y-cell (3 memristors to a floating centre node) -> Kron-reduced 15x15 map
nT = 3 * N; nI = len(pts); idx = lambda fam, n: fam * N + n
L = np.zeros((nT + nI, nT + nI))
for p, (i, j, k) in enumerate(pts):
    c = nT + p
    for fam, n in ((0, i), (1, j), (2, k)):
        g = rng.uniform(0.1, 1.0); t = idx(fam, n)
        L[t, t] += g; L[c, c] += g; L[t, c] -= g; L[c, t] -= g
A, B, C = L[:nT, :nT], L[:nT, nT:], L[nT:, nT:]
Lred = A - B @ np.linalg.solve(C, B.T)        # terminal currents I = Lred @ V
v1, v2 = rng.normal(size=nT), rng.normal(size=nT)
print("passive network linear (superposition holds):",
      np.allclose(Lred @ (v1 + v2), Lred @ v1 + Lred @ v2))
print("Lred symmetric:", np.allclose(Lred, Lred.T), "| row sums ~0:", np.allclose(Lred.sum(1), 0))

# --- 2. Multiplicative cell (gate on a, channel b->c, linear regime): I_c[k] += w*x_a[i]*y_b[j]
w = np.ones(len(pts)); x, y = rng.normal(size=N), rng.normal(size=N)
Ic = np.zeros(N)
for p, (i, j, k) in enumerate(pts):
    Ic[k] += w[p] * x[i] * y[j]
ref = np.correlate(x, y, mode="full")[N - 1 - 2:N + 2]   # lags -2..+2
print("multiplicative tri-grid output :", np.round(Ic, 4))
print("np.correlate (lags -2..2)      :", np.round(ref, 4))
print("match:", np.allclose(Ic, ref))
