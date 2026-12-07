import numpy as np
rng = np.random.default_rng(0)
N = 5
# Triple points in the drawing: rows b_j, a-lines i, c-line index k = i - j + 2 (|i-j|<=2)
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if abs(i - j) <= 2]
print("triple points:", len(nodes))   # hexagon -> 19

# ---- Case A: passive. Each node = Y of 3 memristors to a floating centre node.
g = {n: rng.uniform(0.1, 1.0, 3) for n in nodes}
def currents(Va, Vb, Vc):
    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(2*N-1 if False else N)
    for (i, j, k), (ga, gb, gc) in g.items():
        Vm = (ga*Va[i] + gb*Vb[j] + gc*Vc[k]) / (ga + gb + gc)   # centre node
        Ia[i] += ga*(Va[i]-Vm); Ib[j] += gb*(Vb[j]-Vm); Ic[k] += gc*(Vc[k]-Vm)
    return Ia, Ib, Ic
x, y = rng.normal(size=N), rng.normal(size=N); z = np.zeros(N)
Ic_xy = currents(x, y, z)[2]
Ic_sum = currents(x, z, z)[2] + currents(z, y, z)[2]
print("passive: superposition holds (no x*y products):", np.allclose(Ic_xy, Ic_sum))

# ---- Case B: 3-terminal gated device (memtransistor). a = source input,
# b = drain at virtual ground (output), c = gate. I = W_ij * (1 + alpha*Vc_k) * Va_i
W = np.zeros((N, N))
for (i, j, k) in nodes: W[i, j] = 1.0          # all weights equal
alpha = 1.0
def out_b(Va, Vc):
    Ib = np.zeros(N)
    for (i, j, k) in nodes: Ib[j] += W[i, j] * (1 + alpha*Vc[k]) * Va[i]
    return Ib
xa, zc = rng.normal(size=N), rng.normal(size=N)
dyn = out_b(xa, zc) - out_b(xa, np.zeros(N))   # the part that depends on both inputs
# compare against a direct correlation: y_j = sum_i x_i z_{i-j+2}
ref = np.array([sum(xa[i]*zc[i-j+2] for i in range(N) if abs(i-j) <= 2) for j in range(N)])
print("gated: dynamic term equals x (*) z correlation:", np.allclose(dyn, ref))
