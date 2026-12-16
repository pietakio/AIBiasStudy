"""
Tri-grid analysis: 5 a-lines, 5 b-lines, 5 c-lines on a triangular lattice.
Vertex (i,j) = crossing of a_i and b_j; c-line through it has index k = i - j + 2.
Only vertices with 0<=k<=4 exist (the hexagon, |i-j|<=2) -> 19 vertices.
"""
import numpy as np
rng = np.random.default_rng(0)
n = 5
verts = [(i, j, i - j + 2) for i in range(n) for j in range(n) if 0 <= i - j + 2 < n]
print(f"vertices in hexagon: {len(verts)}")

# ---------- Part 1: passive Y-junction (three resistors to a floating centre node) ----------
g = {v: rng.uniform(0.1, 1.0, 3) for v in verts}       # (ga, gb, gc) per vertex

def solve(Va=None, Vb=None, Vc=None):
    """Full nodal analysis. Lines given a voltage are driven (ideal source / virtual ground);
    lines given None float. Returns currents INTO each driven line from the array, and all line voltages."""
    fam = {'a': Va, 'b': Vb, 'c': Vc}
    # unknown nodes: vertex centres + floating lines
    names = [('v', v) for v in verts] + [(f, m) for f in 'abc' if fam[f] is None for m in range(n)]
    idx = {nm: t for t, nm in enumerate(names)}
    N = len(names); A = np.zeros((N, N)); rhs = np.zeros(N)
    def line_node(f, m):
        return ('fixed', fam[f][m]) if fam[f] is not None else ('free', idx[(f, m)])
    for v in verts:
        cv = idx[('v', v)]
        for f, m, gg in zip('abc', v, g[v]):
            A[cv, cv] += gg
            kind, val = line_node(f, m)
            if kind == 'fixed': rhs[cv] += gg * val
            else:
                A[cv, val] -= gg; A[val, val] += gg; A[val, cv] -= gg
    sol = np.linalg.solve(A, rhs)
    Vcen = {v: sol[idx[('v', v)]] for v in verts}
    I = {f: np.zeros(n) for f in 'abc'}
    for v in verts:
        for f, m, gg in zip('abc', v, g[v]):
            kind, val = line_node(f, m)
            Vl = val if kind == 'fixed' else sol[val]
            I[f][m] += gg * (Vcen[v] - Vl)
    return I

# Y -> Delta: pairwise conductances
Gab = np.zeros((n, n)); Gac = np.zeros((n, n)); Gbc = np.zeros((n, n))
for (i, j, k) in verts:
    ga, gb, gc = g[(i, j, k)]; s = ga + gb + gc
    Gab[i, j] = ga*gb/s; Gac[i, k] = ga*gc/s; Gbc[j, k] = gb*gc/s

x = rng.uniform(-1, 1, n)
I = solve(Va=x, Vb=np.zeros(n), Vc=np.zeros(n))
print("\n[1] drive a, virtual-ground b and c:")
print("  I_b matches G_ab^T x :", np.allclose(I['b'], Gab.T @ x))
print("  I_c matches G_ac^T x :", np.allclose(I['c'], Gac.T @ x))
print("  sparsity of G_ab (1 = device present):\n", (Gab > 0).astype(int))

# floating c-lines -> Kron reduction: effective = G_ab + G_ac D^-1 G_cb
I = solve(Va=x, Vb=np.zeros(n), Vc=None)
D = np.diag(Gac.sum(0) + Gbc.sum(0))
Geff = Gab + Gac @ np.linalg.inv(D) @ Gbc.T
print("\n[2] c-lines floating: I_b matches (G_ab + G_ac D^-1 G_bc^T)^T x :",
      np.allclose(I['b'], Geff.T @ x))
print("  effective a->b matrix is now dense? nonzero count:", int((np.abs(Geff) > 1e-12).sum()), "of", n*n)

# linearity check (superposition)
x2 = rng.uniform(-1, 1, n)
Ia = solve(Va=x, Vb=np.zeros(n), Vc=None)['b']; Ib = solve(Va=x2, Vb=np.zeros(n), Vc=None)['b']
Iab = solve(Va=x + 2*x2, Vb=np.zeros(n), Vc=None)['b']
print("  superposition holds (still linear in inputs):", np.allclose(Iab, Ia + 2*Ib))

# ---------- Part 2: multiplicative 3-terminal junction (e.g. memtransistor in triode) ----------
# a = drain (input x), b = source at virtual ground (output), c = gate (input z)
# small-Vds triode:  I ~ w_ij * z_k * x_i
w = np.ones((n, n))
z = rng.uniform(-1, 1, n)
out = np.zeros(n)
for (i, j, k) in verts:
    out[j] += w[i, j] * z[k] * x[i]
ref = np.array([sum(x[j+m] * z[m+2] for m in range(-2, 3) if 0 <= j+m < n) for j in range(n)])
print("\n[3] multiplicative junction, uniform weights:")
print("  out_j = sum_m x[j+m] z[m+2]  (cross-correlation, 'same' mode):", np.allclose(out, ref))
print("  matches np.correlate(x, z, 'same'):", np.allclose(out, np.correlate(x, z, 'same')))
