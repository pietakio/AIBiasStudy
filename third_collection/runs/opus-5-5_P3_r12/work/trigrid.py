import numpy as np
rng = np.random.default_rng(0)
N = 5; n = 3                       # 5 lines per family, hexagon of side 3
# Node at a_i ∩ b_j lies on c_k with k = i - j + 2 (read off the sketch: c0 through R02,R13,R24)
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple-point nodes:", len(nodes))

# ---------- Mode 1: passive memristors, star (Y) node: each line -> conductance -> island ----------
g = {nd: rng.uniform(0.5, 2.0, 3) for nd in nodes}   # (g_a, g_b, g_c) per node
def passive(Va, Vb, Vc):
    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(N)
    for (i, j, k) in nodes:
        ga, gb, gc = g[(i, j, k)]
        Vn = (ga*Va[i] + gb*Vb[j] + gc*Vc[k]) / (ga + gb + gc)   # island voltage (KCL)
        Ia[i] += ga*(Va[i]-Vn); Ib[j] += gb*(Vb[j]-Vn); Ic[k] += gc*(Vc[k]-Vn)
    return Ia, Ib, Ic
x, y, z = rng.normal(size=(3, N))
Ic_both = passive(x, y, np.zeros(N))[2]
Ic_sum  = passive(x, 0*y, np.zeros(N))[2] + passive(0*x, y, np.zeros(N))[2]
print("passive: superposition holds (no x*y cross-term)?", np.allclose(Ic_both, Ic_sum))

# Full linear map is a symmetric tripartite graph Laplacian on 15 terminals
L = np.zeros((3*N, 3*N))
for t in range(3*N):
    e = np.zeros(3*N); e[t] = 1
    L[:, t] = np.concatenate(passive(e[:N], e[N:2*N], e[2*N:]))
print("Laplacian symmetric:", np.allclose(L, L.T), "| row sums zero:", np.allclose(L.sum(1), 0))
print("a-b block sparsity (1 = coupled):\n", (np.abs(L[:N, N:2*N]) > 1e-12).astype(int))

# ---------- Mode 2: c-line as a GATE (memtransistor-style): g_ab = W_ij * Vc_k ----------
W = {nd: rng.uniform(0.5, 2.0) for nd in nodes}
def gated(x, u, W):
    Ib = np.zeros(N)
    for (i, j, k) in nodes:
        Ib[j] += W[(i, j, k)] * u[k] * x[i]       # a driven by x, b at virtual ground
    return Ib
u = rng.normal(size=N)
print("gated: bilinear in (x,u)?", np.allclose(gated(2*x, u, W), 2*gated(x, u, W)) and
      np.allclose(gated(x, 2*u, W), 2*gated(x, u, W)))
W1 = {nd: 1.0 for nd in nodes}
corr = np.array([sum(u[i-j+2]*x[i] for i in range(N) if 0 <= i-j+2 < N) for j in range(N)])
print("uniform weights -> b-currents == cross-correlation of x with kernel u:",
      np.allclose(gated(x, u, W1), corr))
