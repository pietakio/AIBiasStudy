import numpy as np
rng = np.random.default_rng(0)
N = 5
# Rachel's hexagon: node (a,b) exists if |a-b|<=2 ; the c-line through it is k = a-b+2
nodes = [(a, b) for a in range(N) for b in range(N) if abs(a - b) <= 2]
print("triple nodes:", len(nodes))

# ---- 1) Passive Y-junction (three conductances to a tiny centre node) ----
g = {n: rng.uniform(0.5, 2, 3) for n in nodes}       # (g_a, g_b, g_c)
def passive(Va, Vb, Vc):
    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(N)
    for (a, b), (ga, gb, gc) in g.items():
        k = a - b + 2
        Vn = (ga*Va[a] + gb*Vb[b] + gc*Vc[k]) / (ga + gb + gc)
        Ia[a] += ga*(Va[a]-Vn); Ib[b] += gb*(Vb[b]-Vn); Ic[k] += gc*(Vc[k]-Vn)
    return Ia, Ib, Ic
# Mixed "a x b" interaction test: f(x+y) - f(x) - f(y) + f(0) should vanish if purely linear
x, y, z = rng.normal(size=(3, N)); Z = np.zeros(N)
mixed = passive(x, y, Z)[2] - passive(x, Z, Z)[2] - passive(Z, y, Z)[2]
print("passive: a*b interaction on c-lines:", np.abs(mixed).max())

# ---- 2) Multiplicative junction (e.g. memtransistor: I ~ w * V_gate * V_ds) ----
w = {n: 1.0 for n in nodes}
def multiplicative(Va, Vb):
    Ic = np.zeros(N)
    for (a, b) in nodes:
        Ic[a - b + 2] += w[(a, b)] * Va[a] * Vb[b]
    return Ic
full = np.correlate(x, y, mode="full")          # lags -4..4
print("multiplicative c-line outputs:", np.round(multiplicative(x, y), 4))
print("cross-correlation, lags -2..2:", np.round(full[2:7], 4))
