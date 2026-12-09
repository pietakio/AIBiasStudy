import numpy as np, itertools
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
rng = np.random.default_rng(0)
n = 5
# Rachel's labelling: R_ij = crossing of a_i and b_j.  Read off the drawing:
# c0 passes through R02,R13,R24 ; c4 through R20,R31,R42  ->  k = i - j + 2
kof = lambda i, j: i - j + 2
triple = [(i, j, kof(i, j)) for i in range(n) for j in range(n) if 0 <= kof(i, j) < n]
outside = [(i, j) for i in range(n) for j in range(n) if not 0 <= kof(i, j) < n]
print("triple points:", len(triple), " a-b crossings with no c wire:", [f"R{i}{j}" for i, j in outside])

# ---------- 1. passive linear junctions (three 2-terminal memristors per pair) ----------
Gab, Gbc, Gac = (rng.uniform(1e-6, 1e-4, (n, n)) for _ in range(3))  # siemens
# full 15-node Laplacian, node order a0..4, b0..4, c0..4
L = np.zeros((3*n, 3*n))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i, j in itertools.product(range(n), range(n)):
    add(i, n+j, Gab[i, j]); add(n+i, 2*n+j, Gbc[i, j]); add(i, 2*n+j, Gac[i, j])
Va = rng.uniform(-0.2, 0.2, n)
A, B, C = slice(0, n), slice(n, 2*n), slice(2*n, 3*n)
# drive a, FLOAT b (KCL: zero net current), hold c at virtual ground, read c currents
Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)
Ic_nodal = -(L[C, A] @ Va + L[C, B] @ Vb)          # current flowing into the c amplifiers
D = Gab.sum(0) + Gbc.sum(1)
Meff = Gac.T + Gbc.T @ np.diag(1/D) @ Gab.T
print("floating-b mode: max |nodal - (Gac^T + Gbc^T D^-1 Gab^T) Va| =", np.abs(Ic_nodal - Meff @ Va).max())
print("  rank of skip path Gac^T:", np.linalg.matrix_rank(Gac.T), " rank of hidden path:", np.linalg.matrix_rank(Gbc.T @ np.diag(1/D) @ Gab.T))

# ---------- 2. multiplying 3-terminal junction at each triple point ----------
a, b = rng.uniform(0, 1, n), rng.uniform(-1, 1, n)
Ic = np.zeros(n)
for i, j, k in triple:
    Ic[k] += a[i] * b[j]
print("ideal bilinear junction vs np.correlate(a,b,'same'):", np.abs(Ic - np.correlate(a, b, 'same')).max())
# Effective b->c matrix for fixed a: M[k,j] = a[j+k-2]  (voltage-programmed, constant along diagonals)
M = np.array([[a[j+k-2] if 0 <= j+k-2 < n else 0 for j in range(n)] for k in range(n)])
print("b->c matrix set purely by the a-voltages:\n", np.round(M, 2))

# realistic-ish: square-law FET in triode, gate=a, drain=b, source=c (virtual ground)
K, Vt = 1e-4, 0.5
def fet(Vg, Vd):  # symmetric triode model, valid for |Vd| << Vg-Vt
    return K * ((Vg - Vt) * Vd - 0.5 * Vd**2)
for swing in (0.01, 0.05, 0.2):
    Vg, Vd = Vt + 0.5 + 0.5*a, swing * b          # gate overdrive 0.5..1.0 V
    I = np.zeros(n); Iideal = np.zeros(n)
    for i, j, k in triple:
        I[k] += fet(Vg[i], Vd[j]); Iideal[k] += K * (Vg[i]-Vt) * Vd[j]
    print(f"FET model, drain swing {swing*1e3:.0f} mV: worst-case deviation from bilinear = {100*np.abs(I-Iideal).max()/np.abs(Iideal).max():.2f}% of full scale")

# ---------- figure ----------
fig, ax = plt.subplots(figsize=(7.5, 7))
pos = lambda i, j: (i - j/2, j*np.sqrt(3)/2)
ext = 1.6
cols = dict(a="#e8505b", b="#d4b106", c="#3aa655")
for i in range(n):
    p0, p1 = np.array(pos(i, 0)), np.array(pos(i, 4)); d = (p1-p0)/4
    ax.plot(*zip(p0-ext*d, p1+ext*d), color=cols['a'], lw=2, zorder=1); ax.text(*(p1+(ext+.25)*d), f"$a_{i}$", color=cols['a'], ha='center', fontsize=12)
for j in range(n):
    y = j*np.sqrt(3)/2
    ax.plot([-3.2, 5.2], [y, y], color=cols['b'], lw=2, zorder=1); ax.text(5.35, y, f"$b_{j}$", color=cols['b'], va='center', fontsize=12)
for k in range(n):
    pts = [np.array(pos(i, j)) for i, j, kk in triple if kk == k]
    p0, p1 = pts[0], pts[-1]; d = np.array([0.5, np.sqrt(3)/2])
    ax.plot(*zip(p0-ext*d, p1+ext*d), color=cols['c'], lw=2, zorder=1); ax.text(*(p0-(ext+.3)*d), f"$c_{k}$", color=cols['c'], ha='center', fontsize=12)
cm = plt.cm.viridis
for i, j, k in triple:
    ax.scatter(*pos(i, j), s=520, color=cm(k/4), edgecolor='k', zorder=3)
    ax.text(*pos(i, j), f"R{i}{j}", ha='center', va='center', color='w' if k < 3 else 'k', fontsize=8, zorder=4)
for i, j in outside:
    ax.scatter(*pos(i, j), s=520, color='white', edgecolor='gray', ls='--', zorder=3)
    ax.text(*pos(i, j), f"R{i}{j}", ha='center', va='center', color='gray', fontsize=8, zorder=4)
ax.set_aspect('equal'); ax.axis('off')
ax.set_title("Tri-grid incidence: $a_i, b_j, c_k$ meet iff $k = i - j + 2$\ncolour = which c-wire (lag $i-j$); dashed = a–b crossings with no c wire (lags ±3, ±4)", fontsize=11)
plt.tight_layout(); plt.savefig("trigrid_incidence.png", dpi=150)
