import numpy as np
rng = np.random.default_rng(0)
N = 5  # lines per family, as in sketch
# Node R_ij = a_i ∩ b_j ; c-line k = i - j + 2 passes through it if 0<=k<N  (sketch labelling)
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("triple nodes:", len(nodes))

# (1) Linear passive node (star of 3 conductances to a floating centre) -> nodal analysis
def solve_star(Va, Vb, Vc, G):
    # wires held at given voltages (virtual-ground / driven); return wire currents
    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(N)
    for (i, j, k), (ga, gb, gc) in zip(nodes, G):
        vn = (ga*Va[i] + gb*Vb[j] + gc*Vc[k]) / (ga + gb + gc)
        Ia[i] += ga*(Va[i]-vn); Ib[j] += gb*(Vb[j]-vn); Ic[k] += gc*(Vc[k]-vn)
    return Ia, Ib, Ic
G = rng.uniform(0.5, 2, (len(nodes), 3))
V = [rng.normal(size=N) for _ in range(3)]
# Equivalent delta (Y-Delta): g_ab = ga*gb/S etc. -> linear map, no V*V terms
def solve_delta(Va, Vb, Vc, G):
    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(N)
    for (i, j, k), (ga, gb, gc) in zip(nodes, G):
        S = ga+gb+gc; gab, gbc, gca = ga*gb/S, gb*gc/S, gc*ga/S
        Ia[i] += gab*(Va[i]-Vb[j]) + gca*(Va[i]-Vc[k])
        Ib[j] += gab*(Vb[j]-Va[i]) + gbc*(Vb[j]-Vc[k])
        Ic[k] += gca*(Vc[k]-Va[i]) + gbc*(Vc[k]-Vb[j])
    return Ia, Ib, Ic
print("Y == Delta:", all(np.allclose(x, y) for x, y in zip(solve_star(*V, G), solve_delta(*V, G))))

# (2) Multiplicative 3-terminal node (gate-controlled channel, triode: I ~ w*(Vc)*(Va - Vb))
# drive a-lines with x, c-lines (gates) with y, sense b-lines at virtual ground
x, y = rng.normal(size=N), rng.normal(size=N)
w = np.ones(len(nodes))
Ib = np.zeros(N)
for (i, j, k), wn in zip(nodes, w):
    Ib[j] += wn * y[k] * x[i]          # i = j + k - 2
# compare with correlation: Ib[j] = sum_k y[k] x[j+k-2]
ref = np.array([sum(y[k]*x[j+k-2] for k in range(N) if 0 <= j+k-2 < N) for j in range(N)])
print("multiplicative grid == windowed correlation:", np.allclose(Ib, ref))
# sensing a-lines instead with b driven by x, c gates y -> convolution
Ia = np.zeros(N)
for (i, j, k) in nodes: Ia[i] += y[k]*x[j]
refc = np.convolve(x, y)[2:2+N]
print("multiplicative grid (sense a) == central slice of convolution:", np.allclose(Ia, refc))
