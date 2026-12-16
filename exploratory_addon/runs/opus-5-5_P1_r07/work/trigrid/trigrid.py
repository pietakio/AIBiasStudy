import numpy as np
rng = np.random.default_rng(0)
N = 5
# Read off the sketch: c_k passes through R_ij where k = i - j + 2
V = [(i, j, i-j+2) for i in range(N) for j in range(N) if 0 <= i-j+2 < N]
print("number of triple-crossing vertices:", len(V))   # 19 -> the shaded hexagon

# ---------- 1) Passive version: star (Y) of 3 memristors at every vertex ----------
# Nodes: a0..a4, b0..b4, c0..c4, plus one floating centre node per vertex
ga, gb, gc = (rng.uniform(0.1, 1, len(V)) for _ in range(3))
def passive(Va, Vc):
    # a and c are driven, b held at 0 V (virtual ground / TIA); centres float
    Ib = np.zeros(N)
    for n, (i, j, k) in enumerate(V):
        G = ga[n] + gb[n] + gc[n]
        Vn = (ga[n]*Va[i] + gc[n]*Vc[k]) / G        # KCL at centre node
        Ib[j] += gb[n] * Vn
    return Ib
x, z = rng.normal(size=N), rng.normal(size=N)
x2, z2 = rng.normal(size=N), rng.normal(size=N)
sup = passive(x+x2, z+z2) - passive(x, z) - passive(x2, z2)
print("passive: superposition error =", np.abs(sup).max())
# star-delta equivalence: same as two ordinary crossbar MVMs side by side
Gab = np.zeros((N, N)); Gcb = np.zeros((N, N))
for n, (i, j, k) in enumerate(V):
    G = ga[n] + gb[n] + gc[n]
    Gab[i, j] += ga[n]*gb[n]/G; Gcb[k, j] += gc[n]*gb[n]/G
print("passive == Gab^T x + Gcb^T z :", np.allclose(passive(x, z), Gab.T@x + Gcb.T@z))
print("Gab sparsity pattern (band, 19 of 25):\n", (Gab > 0).astype(int))

# ---------- 2) Gated version: c line = gate of a 3-terminal cell (1T1R / memtransistor) --
# Linear-region approx with b at virtual ground: I_ij = w_ij * (Vc_k - Vth) * Va_i
def gated(Va, Vc, W, Vth=0.0):
    Ib = np.zeros(N)
    for (i, j, k) in V:
        Ib[j] += W[i, j] * (Vc[k] - Vth) * Va[i]
    return Ib
W1 = np.ones((N, N))
y = gated(x, z, W1)
corr = np.array([sum(x[i]*z[i-j+2] for i in range(N) if 0 <= i-j+2 < N) for j in range(N)])
print("gated, W=1: output equals cross-correlation of x and z:", np.allclose(y, corr))
print("gated: bilinear? f(2x,z)=2f(x,z):", np.allclose(gated(2*x, z, W1), 2*y),
      " f(x,2z)=2f(x,z):", np.allclose(gated(x, 2*z, W1), 2*y))
