"""Tri-grid memristor array sanity checks (indexing follows Richard's sketch:
vertex R_ij sits on wires a_i, b_j and c_k with k = i - j + 2, |i-j| <= 2)."""
import numpy as np
rng = np.random.default_rng(0)
n = 5
verts = [(i, j, i - j + 2) for i in range(n) for j in range(n) if abs(i - j) <= 2]
print("triple points:", len(verts), "| a-b crossings with no c wire:", n*n - len(verts))

def solve(L, fixed, vfix):
    """Clamp nodes `fixed` to vfix, float the rest; return all voltages and injected currents."""
    N = L.shape[0]; free = [x for x in range(N) if x not in set(fixed)]
    v = np.zeros(N); v[fixed] = vfix
    if free:
        v[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fixed)] @ vfix)
    return v, L @ v

def lap(N, edges):
    L = np.zeros((N, N))
    for p, q, g in edges:
        L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
    return L
A = lambda i: i; B = lambda j: n + j; C = lambda k: 2*n + k

# 1) Star (Y) device at each vertex with a hidden centre node, vs. equivalent delta
gY = {v: rng.uniform(0.2, 2.0, 3) for v in verts}
eY = []
for m, (i, j, k) in enumerate(verts):
    ga, gb, gc = gY[(i, j, k)]; c0 = 3*n + m
    eY += [(A(i), c0, ga), (B(j), c0, gb), (C(k), c0, gc)]
LY = lap(3*n + len(verts), eY)
Gab = np.zeros((n, n)); Gbc = np.zeros((n, n)); Gca = np.zeros((n, n))
for (i, j, k), (ga, gb, gc) in gY.items():
    s = ga + gb + gc
    Gab[i, j] = ga*gb/s; Gbc[j, k] = gb*gc/s; Gca[k, i] = gc*ga/s
V = rng.normal(size=3*n)
_, I = solve(LY, list(range(3*n)), V)
Ib_pred = (Gab.sum(0) + Gbc.sum(1))*V[n:2*n] - Gab.T @ V[:n] - Gbc @ V[2*n:]
print("1) all wires clamped: Y-array == 3 superposed masked crossbars? ",
      np.allclose(I[n:2*n], Ib_pred))
print("   mask of G_ab (band), G_ca:\n", (Gab > 0).astype(int), "\n", (Gca > 0).astype(int))

# 2) Float the c layer: a driven, b at virtual ground -> Schur complement
ed = [(A(i), B(j), Gab[i, j]) for i, j, k in verts] + \
     [(B(j), C(k), Gbc[j, k]) for i, j, k in verts] + \
     [(C(k), A(i), Gca[k, i]) for i, j, k in verts]
L = lap(3*n, ed)
Va = rng.normal(size=n)
v, I = solve(L, list(range(2*n)), np.r_[Va, np.zeros(n)])
Dc = np.diag(Gbc.sum(0) + Gca.sum(1))
Meff = Gab.T + Gbc @ np.linalg.inv(Dc) @ Gca
print("2) c floating: I_b = -(G_ab^T + G_bc D_c^-1 G_ca) V_a ? ", np.allclose(I[n:2*n], -Meff @ Va))
print("   c-wire voltages = conductance-weighted means of their a-neighbours? ",
      np.allclose(v[2*n:], np.linalg.inv(Dc) @ Gca @ Va))
only = Gbc @ np.linalg.inv(Dc) @ Gca
print("   rank of the 'through-c' path G_bc D^-1 G_ca:", np.linalg.matrix_rank(only),
      "| with only 2 c wires floating (rest removed):",
      np.linalg.matrix_rank(Gbc[:, :2] @ np.linalg.inv(Dc[:2, :2]) @ Gca[:2, :]))

# 3) Gated (multiplicative) vertex: current a->c proportional to V_a * V_b
x = rng.normal(size=n); y = rng.normal(size=n)
Ic = np.zeros(n)
for i, j, k in verts:
    Ic[k] += x[i]*y[j]            # unit weights
print("3) gated devices, unit weights: I_c == cross-correlation(x, y), lags -2..2 ? ",
      np.allclose(Ic, np.correlate(x, y, mode="full")[n-1-2:n-1+3]))
print("   centre wire c2 == dot product x.y ? ", np.isclose(Ic[2], x @ y))
Icv = np.zeros(n)
for i, j, k in verts:
    Icv[k] += x[i]*y[n-1-j]       # feed b in reversed order
full = np.convolve(x, y)          # length 2n-1, coefficients 0..8
print("   b reversed: I_c == polynomial-product coefficients 2..6 ? ", np.allclose(Icv, full[2:7]))
