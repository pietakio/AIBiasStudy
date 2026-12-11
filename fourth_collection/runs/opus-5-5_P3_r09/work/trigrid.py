import numpy as np
rng = np.random.default_rng(0)
N, S = 5, 6                       # 5 lines per family; vertex (i,j,k) exists if i+j+k = S
V = [(i,j,S-i-j) for i in range(N) for j in range(N) if 0 <= S-i-j < N]
print("vertices in hexagon:", len(V))

# --- 1. Passive tri-grid: one memristor from each line to a floating star node per vertex
g = {v: rng.uniform(0.5, 2, 3) for v in V}           # (g_a, g_b, g_c) per vertex
def passive_Ib(Va, Vc):                               # b-lines held at 0 V (virtual ground)
    Ib = np.zeros(N)
    for (i,j,k),(ga,gb,gc) in g.items():
        vs = (ga*Va[i] + gc*Vc[k]) / (ga+gb+gc)       # star node voltage (KCL)
        Ib[j] += gb*vs
    return Ib
x, z = rng.normal(size=N), rng.normal(size=N)
cross = passive_Ib(x, z) - passive_Ib(x, 0*z) - passive_Ib(0*x, z)
print("passive: cross-term (any x*z product?) max |.| =", np.abs(cross).max())

# --- 2. Multiplicative junction (memtransistor-like): I_b += w * V_a * V_c
def mult_Ib(Va, Vc, w):
    Ib = np.zeros(N)
    for (i,j,k) in V: Ib[j] += w[(i,j,k)] * Va[i] * Vc[k]
    return Ib
ones = {v: 1.0 for v in V}
conv = np.convolve(x, z)                              # polynomial product, 9 coeffs
print("multiplicative, uniform w -> b_j vs (x*z)[S-j]:",
      np.allclose(mult_Ib(x, z, ones), [conv[S-j] for j in range(N)]))
