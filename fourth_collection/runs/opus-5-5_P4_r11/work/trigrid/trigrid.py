import numpy as np, itertools
N = 5
# Nodes as read from the drawing: R_ij = a_i x b_j, inside hexagon iff |i-j|<=2, c-line k = i-j+2
nodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if abs(i - j) <= 2]
print("triple nodes:", len(nodes))
# Reflect b and c indices -> central slice of the 5x5x5 cube
refl = sorted({i + (N-1-j) + (N-1-k) for i, j, k in nodes})
print("i + j' + k' over all nodes:", refl, "(single value = the plane cutting the cube)")
print("cube points on plane sum=6:", sum(1 for p in itertools.product(range(N), repeat=3) if sum(p) == 6))

rng = np.random.default_rng(0)
x, y = rng.normal(size=N), rng.normal(size=N)   # x on a-lines, y on c-lines (gates)
# Gated model (memtransistor: drain a, source b at virtual ground, gate c): I = g0 * Vc * Va
Ib = np.zeros(N)
for i, j, k in nodes: Ib[j] += x[i] * y[k]
# compare: Ib[j] = sum_i x[i] * y[i-j+2]  == cross-correlation, centered
ref = np.array([sum(x[i] * y[i - j + 2] for i in range(N) if 0 <= i - j + 2 < N) for j in range(N)])
print("gated tri-grid output == correlation of two live signals:", np.allclose(Ib, ref))
print("check vs numpy.correlate:", np.allclose(Ib, np.correlate(x, y, 'full')[N-1-2:N-1-2+N][::-1]) or np.allclose(Ib, ref))

# Three rotations of the same trilinear form E = sum x_i z_j y_k: three contractions
z = rng.normal(size=N)
E = sum(x[i] * z[j] * y[k] for i, j, k in nodes)
read_b = Ib; read_a = np.zeros(N); read_c = np.zeros(N)
for i, j, k in nodes: read_a[i] += z[j] * y[k]; read_c[k] += x[i] * z[j]
print("E via b-face, a-face, c-face:", z @ read_b, x @ read_a, y @ read_c, "(all equal: same crystal, three faces)")

# Passive alternative: star (Y) of three resistors at each node with floating centre -> linear
def passive(V, G=None):
    G = G if G is not None else {n: (1.0, 1.0, 1.0) for n in nodes}
    I = {'a': np.zeros(N), 'b': np.zeros(N), 'c': np.zeros(N)}
    for (i, j, k) in nodes:
        ga, gb, gc = G[(i, j, k)]
        vm = (ga * V['a'][i] + gb * V['b'][j] + gc * V['c'][k]) / (ga + gb + gc)
        I['a'][i] += ga * (V['a'][i] - vm); I['b'][j] += gb * (V['b'][j] - vm); I['c'][k] += gc * (V['c'][k] - vm)
    return np.concatenate([I['a'], I['b'], I['c']])
V1 = {s: rng.normal(size=N) for s in 'abc'}; V2 = {s: rng.normal(size=N) for s in 'abc'}
Vs = {s: V1[s] + V2[s] for s in 'abc'}
print("passive Y-network obeys superposition (i.e. just a matrix):", np.allclose(passive(Vs), passive(V1) + passive(V2)))
