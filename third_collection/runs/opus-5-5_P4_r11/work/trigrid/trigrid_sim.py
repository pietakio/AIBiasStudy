"""
Tri-grid crossbar toy model (Rachel's sketch).
Three wire families a_i, b_j, c_k on a triangular lattice.
Triple junctions exist where k = i - j + off (with Rachel's numbering).
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5
off = (N - 1) // 2   # 2 for N=5

# --- which (i,j,k) triple points exist? ---
nodes = [(i, j, i - j + off) for i in range(N) for j in range(N)
         if 0 <= i - j + off < N]
print(f"triple junctions with N={N}: {len(nodes)} (of {N*N} a-b crossings)  -> hexagon")

# ============ 1. PASSIVE: Y-junction of 3 memristors per node ============
# lines held at fixed voltages (drivers / virtual-ground readout)
G = {n: rng.uniform(0.1, 1.0, 3) for n in nodes}   # (Ga, Gb, Gc) per node
Va, Vb = rng.normal(size=N), rng.normal(size=N)
Vc = np.zeros(N)                                    # c-lines = virtual ground

Ic = np.zeros(N)
for (i, j, k), (ga, gb, gc) in G.items():
    Vn = (ga*Va[i] + gb*Vb[j] + gc*Vc[k]) / (ga + gb + gc)   # star node
    Ic[k] += gc * (Vn - Vc[k])                               # current into c_k

# Y->Delta: effective pairwise conductances
Gca = np.zeros((N, N)); Gcb = np.zeros((N, N))
for (i, j, k), (ga, gb, gc) in G.items():
    S = ga + gb + gc
    Gca[k, i] += ga*gc/S
    Gcb[k, j] += gb*gc/S
print("passive  I_c == G_ca Va + G_cb Vb ?",
      np.allclose(Ic, Gca @ Va + Gcb @ Vb))

# ============ 2. GATED: b-line gates an a->c channel (memtransistor) ======
# triode-region approx: I = beta * Vgate * Vds  (V_th folded into bias)
x, y = rng.normal(size=N), rng.normal(size=N)
beta = {n: 1.0 for n in nodes}                 # uniform weights
Ic2 = np.zeros(N)
for (i, j, k) in nodes:
    Ic2[k] += beta[(i, j, k)] * x[i] * y[j]
corr = np.correlate(x, y, mode="full")[N-1-off : N-1-off+N]   # lags -off..+off
print("gated    I_c == cross-correlation(x, y) ?", np.allclose(Ic2, corr))
