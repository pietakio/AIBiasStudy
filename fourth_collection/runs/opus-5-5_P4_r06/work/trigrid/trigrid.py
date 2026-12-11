import numpy as np
np.random.seed(1)
n = 5
# Reading of the drawing: vertex R_ij sits on a-line i and b-line j.
# c-lines (green, "/") run through R02,R13,R24 (c0); R01..R34 (c1); R00..R44 (c2); R10..R43 (c3); R20,R31,R42 (c4)
# => k = i - j + 2, i.e.  i + 2 = j + k
verts = [(i, j, i - j + 2) for i in range(n) for j in range(n) if 0 <= i - j + 2 < n]
print("triple points:", len(verts), "of", n*n, "a-b crossings")
for f, name in [(lambda v: (v[0], v[1]), "a-b"), (lambda v: (v[1], v[2]), "b-c"), (lambda v: (v[0], v[2]), "a-c")]:
    pairs = [f(v) for v in verts]
    print(f"  {name} pairs coupled: {len(set(pairs))} distinct (each pair at most once: {len(set(pairs)) == len(pairs)})")

# ---------- 1. Passive star (Y) junctions: nodal analysis ----------
# Nodes: 3n lines + one floating centre node per triple vertex.
g = {v: np.random.uniform(0.2, 1.0, 3) for v in verts}       # conductances to a,b,c
dbl = [(i, j) for i in range(n) for j in range(n) if not (0 <= i - j + 2 < n)]
gd = {d: np.random.uniform(0.2, 1.0) for d in dbl}           # plain a-b memristor outside hexagon
A, B, C = 0, n, 2 * n
def line(fam, idx): return [A, B, C][fam] + idx
N = 3 * n + len(verts)
def laplacian():
    L = np.zeros((N, N))
    def edge(p, q, w):
        L[p, p] += w; L[q, q] += w; L[p, q] -= w; L[q, p] -= w
    for m, v in enumerate(verts):
        for fam in range(3):
            edge(3 * n + m, line(fam, v[fam]), g[v][fam])
    for (i, j), w in gd.items():
        edge(line(0, i), line(1, j), w)
    return L
L = laplacian()

def solve(clamped_idx, clamped_V):
    """Clamp some nodes to voltages, others float. Return all V and the injected currents."""
    free = [x for x in range(N) if x not in clamped_idx]
    V = np.zeros(N); V[clamped_idx] = clamped_V
    if free:
        V[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, clamped_idx)] @ clamped_V)
    return V, L @ V  # current injected into each node

allLines = list(range(3 * n))
def run(Va, Vb, Vc):
    V, I = solve(allLines, np.concatenate([Va, Vb, Vc]))
    return I[:3 * n]

x1, x2, z1, z2 = (np.random.randn(n) for _ in range(4))
zero = np.zeros(n)
lhs = run(x1 + x2, zero, z1 + z2)
rhs = run(x1, zero, z1) + run(x2, zero, z2)
print("\n[1] Passive tri-grid, linear superposition error:", np.abs(lhs - rhs).max())
# Product of two inputs?  I(x,z) - I(x,0) - I(0,z) should be 0 if no bilinear term
print("    bilinear (x*z) cross term:", np.abs(run(x1, zero, z1) - run(x1, zero, zero) - run(zero, zero, z1)).max())

# ---------- 2. Float the c-lines: Schur complement = in-situ matrix product ----------
# Eliminate centre nodes analytically (Y->Delta) to get pairwise conductance matrices
Gab = np.zeros((n, n)); Gbc = np.zeros((n, n)); Gac = np.zeros((n, n))
for v in verts:
    ga, gb, gc = g[v]; s = ga + gb + gc
    Gab[v[0], v[1]] += ga * gb / s; Gbc[v[1], v[2]] += gb * gc / s; Gac[v[0], v[2]] += ga * gc / s
for (i, j), w in gd.items(): Gab[i, j] += w
ab = list(range(2 * n))
Va = np.random.randn(n)
V, I = solve(ab, np.concatenate([Va, zero]))
Ib_measured = -I[B:B + n]                      # current flowing out to grounded b-lines
Dc = np.diag(Gac.sum(0) + Gbc.sum(0))
Geff = Gab + Gac @ np.linalg.inv(Dc) @ Gbc.T
print("\n[2] c-lines floating: measured I_b vs (G_ab + G_ac D_c^-1 G_cb)^T V_a  error:",
      np.abs(Ib_measured - Geff.T @ Va).max())

# ---------- 3. Gated (memtransistor-like) junction: bilinear, uniform weights ----------
# current a_i -> b_j at vertex = w * V_a_i * V_c_k  (small-signal gate modulation)
w = 1.0
x, y, z = np.random.randn(n), np.random.randn(n), np.random.randn(n)
Ib = np.zeros(n); Ia = np.zeros(n); Ic = np.zeros(n)
for (i, j, k) in verts:
    Ib[j] += w * x[i] * z[k]      # read b, drive a & c
    Ia[i] += w * y[j] * z[k]      # read a, drive b & c
    Ic[k] += w * x[i] * y[j]      # read c, drive a & b
# compare against signal-processing ops (restricted to the hexagon's index window)
conv_full = np.convolve(y, z)               # index j+k ; a-line i collects j+k = i+2
print("\n[3] Bilinear tri-grid:")
print("    read a  == convolution(y,z)[i+2]      :", np.allclose(Ia, conv_full[2:2 + n]))
corr = np.array([sum(x[i] * z[i - j + 2] for i in range(n) if 0 <= i - j + 2 < n) for j in range(n)])
print("    read b  == cross-correlation(x,z)      :", np.allclose(Ib, corr))
corr2 = np.array([sum(x[i] * y[i - k + 2] for i in range(n) if 0 <= i - k + 2 < n) for k in range(n)])
print("    read c  == cross-correlation(x,y)      :", np.allclose(Ic, corr2))
# adjointness: <Ia, x> = <Ib, y> = <Ic, z> = the single trilinear form T(x,y,z)
print("    T(x,y,z) via a,b,c readouts:", round(Ia @ x, 6), round(Ib @ y, 6), round(Ic @ z, 6))
