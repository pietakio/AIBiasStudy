"""
Tri-grid (triangular 3-family crossbar) model, matching the hand sketch:
5 a-lines, 5 b-lines, 5 c-lines; node (i,j) exists on c-line k = i - j + 2, 0<=k<=4
-> 19-node hexagon.  Each node = floating centre point joined to a_i, b_j, c_k
by three programmable conductances (star / "Y" cell).
"""
import numpy as np
rng = np.random.default_rng(0)
N = 5
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("nodes in hexagon:", len(nodes))

# conductances (S) of the three arms at each node
g = {n: rng.uniform(1e-5, 1e-4, 3) for n in nodes}

def terminal_currents(Va, Vb, Vc):
    """All 15 lines held at fixed potentials (drivers / virtual grounds).
    Returns currents flowing INTO each line from the array."""
    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(N)
    for (i, j, k) in nodes:
        ga, gb, gc = g[(i, j, k)]
        Vn = (ga*Va[i] + gb*Vb[j] + gc*Vc[k]) / (ga + gb + gc)   # KCL at centre
        Ia[i] += ga*(Vn - Va[i]); Ib[j] += gb*(Vn - Vb[j]); Ic[k] += gc*(Vn - Vc[k])
    return Ia, Ib, Ic

# 1) Linearity / superposition check with arbitrary drive on all three families
V1 = [rng.normal(size=N) for _ in range(3)]
V2 = [rng.normal(size=N) for _ in range(3)]
lhs = np.concatenate(terminal_currents(*[x + 2*y for x, y in zip(V1, V2)]))
rhs = np.concatenate(terminal_currents(*V1)) + 2*np.concatenate(terminal_currents(*V2))
print("superposition error:", np.max(np.abs(lhs - rhs)))

# 2) Star -> delta equivalence: build 15x15 terminal conductance matrix (Laplacian)
L = np.zeros((3*N, 3*N))
for (i, j, k) in nodes:
    ga, gb, gc = g[(i, j, k)]; s = ga + gb + gc
    idx = [i, N + j, 2*N + k]; gg = [ga, gb, gc]
    for p in range(3):
        for q in range(3):
            if p != q:
                gpq = gg[p]*gg[q]/s           # equivalent delta conductance
                L[idx[p], idx[q]] -= gpq; L[idx[p], idx[p]] += gpq
Vall = np.concatenate(V1)
print("Laplacian vs nodal sim error:", np.max(np.abs(-L @ Vall - np.concatenate(terminal_currents(*V1)))))
Gab = -L[:N, N:2*N]
print("G_ab sparsity pattern (banded, |i-j|<=2):\n", (Gab > 0).astype(int))

# 3) Multiplicative node (e.g. 1T1R / memtransistor: a drives, b gates, c reads)
#    I_c[k] = sum_{i-j+2=k} W_ij * x_i * y_j    -> sparse 3-tensor / correlation
def gated_readout(W, x, y):
    Ic = np.zeros(N)
    for (i, j, k) in nodes: Ic[k] += W[i, j]*x[i]*y[j]
    return Ic
x, y = rng.normal(size=N), rng.normal(size=N)
W1 = np.ones((N, N))
ref = np.correlate(x, y, mode="full")[N-1-2:N-1+3]   # lags -2..+2
print("uniform-W gated readout :", np.round(gated_readout(W1, x, y), 6))
print("np.correlate (lags -2..2):", np.round(ref[::-1], 6))
