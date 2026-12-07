"""Tri-grid analysis. Geometry read from sketch: node (i,j) = a_i ∩ b_j, c-index k = i - j + 2,
valid iff 0<=k<=4  ->  19 triple nodes (hexagon). Lines are ideal wires; b lines held at virtual ground."""
import numpy as np
rng = np.random.default_rng(0)
N = 5
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple nodes:", len(nodes))

# ---- (1) Passive: each node = star of 3 memristors (g_a, g_b, g_c) to a floating centre ----
g = {n: rng.uniform(1e-5, 1e-4, 3) for n in nodes}
def Ib_passive(Va, Vc):
    Ib = np.zeros(N)
    for (i, j, k) in nodes:
        ga, gb, gc = g[(i, j, k)]
        Vs = (ga * Va[i] + gb * 0 + gc * Vc[k]) / (ga + gb + gc)   # floating centre voltage
        Ib[j] += gb * Vs                                           # current into virtual-ground b_j
    return Ib
Va, Vc = rng.uniform(-.2, .2, N), rng.uniform(-.2, .2, N)
Z = np.zeros(N)
lhs = Ib_passive(Va, Vc); rhs = Ib_passive(Va, Z) + Ib_passive(Z, Vc)
print("passive: superposition error (should be ~0):", np.max(np.abs(lhs - rhs)))
# Equivalent ordinary-crossbar matrix: I_b = [G_ba | G_bc] @ [Va; Vc]
M = np.column_stack([Ib_passive(e, Z) for e in np.eye(N)] + [Ib_passive(Z, e) for e in np.eye(N)])
print("passive: max |I_b - [G_ba G_bc][Va;Vc]| =", np.max(np.abs(lhs - M @ np.r_[Va, Vc])))

# ---- (2) Active: node = 3-terminal device, c line is a gate (triode-region FET / memtransistor) ----
# I_ds = K_ij * (Vg - Vt - Vds/2) * Vds,  Vds = Va_i - Vb_j = Va_i  (b at virtual ground)
Vt = 0.3
def Ib_active(K, x, z):
    Ib = np.zeros(N)
    for (i, j, k) in nodes:
        Ib[j] += K[i, j] * (z[k] + 0.6 - Vt - x[i] / 2) * x[i]   # gate = 0.6 V bias + signal z_k
    return Ib
K = np.ones((N, N)) * 1e-4                      # all weights equal -> pure correlation engine
x, z = rng.uniform(-.05, .05, N), rng.uniform(-.2, .2, N)
# Subtract z=0 reference column (static term) -> bilinear part sum_i K x_i z_{i-j+2}
y = Ib_active(K, x, z) - Ib_active(K, x, np.zeros(N))
ideal = np.array([sum(1e-4 * x[i] * z[i - j + 2] for (i, jj, _) in nodes if jj == j) for j in range(N)])
print("active: y_j =", y)
print("active: ideal sum_i x_i z_(i-j+2) =", ideal, " max err:", np.max(np.abs(y - ideal)))
corr = np.correlate(x, z, mode="full")  # numpy cross-correlation for comparison
print("np.correlate (full) =", 1e-4 * corr)
