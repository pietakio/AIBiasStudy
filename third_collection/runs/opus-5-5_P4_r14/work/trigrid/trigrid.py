"""
Tri-grid (Rachel's drawing): 5 a-lines, 5 b-lines, 5 c-lines.
Triple-intersection vertices R_ij exist where |i-j| <= 2, and the c-line
through R_ij is k = i - j + 2  (checked against the labels: R02->c0, R00->c2, R20->c4).
"""
import numpy as np
import matplotlib.pyplot as plt
rng = np.random.default_rng(0)
N = 5
V = [(i, j, i - j + 2) for i in range(N) for j in range(N) if abs(i - j) <= 2]
print(f"{len(V)} triple vertices (expected 19 = 3+4+5+4+3)")
print("devices per c-line:", [sum(1 for v in V if v[2] == k) for k in range(N)])

# ---------- 1. Ideal multiplicative vertex: I = W * x_a * x_b -----------
def read(line, a, b, c, W):
    """current out of each line of family `line` = sum over its vertices of
    W * (product of the other two families' signals)"""
    out = np.zeros(N)
    for (i, j, k) in V:
        w = W[i, j]
        if line == 'a': out[i] += w * b[j] * c[k]
        if line == 'b': out[j] += w * a[i] * c[k]
        if line == 'c': out[k] += w * a[i] * b[j]
    return out

a, b = rng.normal(size=N), rng.normal(size=N)
ones = np.ones((N, N))
Ic = read('c', a, b, None, ones)
ref = np.correlate(a, b, mode='full')[N-1-2:N-1+3]   # lags -2..+2
print("\n[1] c-lines with W=1:      ", np.round(Ic, 4))
print("    np.correlate lags -2..2:", np.round(ref, 4), " match:", np.allclose(Ic, ref))

# ---------- 2. The three families = forward pass + both gradients ----------
W = rng.uniform(0.2, 1, (N, N))
def T(a, b, c):                       # trilinear form sum_v W a_i b_j c_k
    return sum(W[i, j] * a[i] * b[j] * c[k] for (i, j, k) in V)
c = rng.normal(size=N)               # e.g. error signal delta on c-lines
eps = 1e-6
def numgrad(f, x):
    g = np.zeros_like(x)
    for n in range(len(x)):
        d = np.zeros_like(x); d[n] = eps
        g[n] = (f(x + d) - f(x - d)) / (2 * eps)
    return g
for fam, g_num in [('a', numgrad(lambda x: T(x, b, c), a)),
                   ('b', numgrad(lambda x: T(a, x, c), b)),
                   ('c', numgrad(lambda x: T(a, b, x), c))]:
    print(f"[2] read family {fam} == dT/d{fam}:", np.allclose(read(fam, a, b, c, W), g_num))

# ---------- 3. Passive LINEAR Y-node vertices: no product term ----------
# each vertex = internal node joined to its a, b, c wire by conductances Ga, Gb, Gc
G = rng.uniform(0.5, 2, (len(V), 3))
def solve_Ic(Va, Vb):
    # c wires held at virtual ground (0 V); a, b wires driven; solve internal nodes
    Ic = np.zeros(N)
    for n, (i, j, k) in enumerate(V):
        ga, gb, gc = G[n]
        vn = (ga * Va[i] + gb * Vb[j]) / (ga + gb + gc)   # node voltage (KCL)
        Ic[k] += gc * vn                                  # current into c wire
    return Ic
Va, Vb = rng.normal(size=N), rng.normal(size=N)
z = np.zeros(N)
print("\n[3] linear passive Y-nodes: I(Va,Vb) == I(Va,0)+I(0,Vb) ?",
      np.allclose(solve_Ic(Va, Vb), solve_Ic(Va, z) + solve_Ic(z, Vb)),
      " -> superposition holds, no a*b term (star-delta: = 3 stacked crossbars)")

# ---------- 4. Triode-FET vertex (gate on a-line): I ~ G*(Va - Vt)*Vb ----------
Vt = 0.0
def fet_Ic(Va, Vb, W):
    Ic = np.zeros(N)
    for (i, j, k) in V:
        Ic[k] += W[i, j] * max(Va[i] - Vt, 0) * (Vb[j] - 0.5 * Vb[j]**2)  # triode w/ V_ds^2 term
    return Ic
xa, xb = rng.uniform(0, 1, N), rng.uniform(0, 0.1, N)  # small V_ds keeps it near-bilinear
ideal = read('c', xa, xb, None, ones)
fet = fet_Ic(xa, xb, ones)
print(f"[4] triode-FET vertex vs ideal correlation, rel. error: "
      f"{np.linalg.norm(fet-ideal)/np.linalg.norm(ideal):.3%} (V_ds <= 0.1)")

# ---------- plot the lattice ----------
fig, ax = plt.subplots(figsize=(7, 6))
P = lambda i, j: np.array([i - 0.5 * j, j * np.sqrt(3) / 2])   # 60-degree lattice
col = plt.cm.viridis(np.linspace(0, 0.9, N))
for k in range(N):
    pts = np.array([P(i, j) for (i, j, kk) in V if kk == k])
    ax.plot(*pts.T, '-', color='limegreen', lw=3, alpha=.6)
for j in range(N):
    pts = np.array([P(i, j) for i in range(N)]); ax.plot(*pts.T, '-', color='gold', lw=3, alpha=.6)
for i in range(N):
    pts = np.array([P(i, j) for j in range(N)]); ax.plot(*pts.T, '-', color='salmon', lw=3, alpha=.6)
for i in range(N):
    for j in range(N):
        p = P(i, j); tri = abs(i - j) <= 2
        ax.plot(*p, 'o', ms=16 if tri else 9, color='k' if tri else 'lightgray')
        if tri: ax.text(*p, f"{i}{j}\nk{i-j+2}", color='w', ha='center', va='center', fontsize=6)
ax.set_title("Rachel's tri-grid: 19 triple vertices (black), k = i - j + 2\n"
             "c-line k sums the (i,j) diagonal at lag k-2  ->  correlation")
ax.set_aspect('equal'); ax.axis('off')
plt.savefig('trigrid_lattice.png', dpi=150, bbox_inches='tight')
print("\nsaved trigrid_lattice.png")
