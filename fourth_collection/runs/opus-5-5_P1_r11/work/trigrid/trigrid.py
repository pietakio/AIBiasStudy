"""Tri-grid (three line families on a triangular lattice) - quick analysis.
Geometry from the sketch: b-lines horizontal (y=j), a-lines descend to the right,
c-lines ascend to the right, 5 lines per family, triple points form a hexagon.
"""
import numpy as np, itertools
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

N = 5
s3 = np.sqrt(3)
# a_i : x + y/s3 = 2i/s3 ;  c_k : x - y/s3 = 2(k-2)/s3 ; b_j : y = j   (unit-spaced triangular lattice)
def a_x(i, y): return 2*i/s3 - y/s3
def c_x(k, y): return 2*(k-2)/s3 + y/s3

# ---------- 1. geometry: which (i,j,k) meet at a single point? ----------
triples = [(i, j, k) for i, j, k in itertools.product(range(N), repeat=3)
           if np.isclose(a_x(i, j), c_x(k, j))]
print(f"{len(triples)} triple points (sketch hexagon has 19)")
assert all(k == i - j + 2 for i, j, k in triples)
print("every triple point satisfies k = i - j + 2  -> c-lines run along DIAGONALS of the a-b matrix")
missing = sorted({(i, j) for i in range(N) for j in range(N)} - {(i, j) for i, j, _ in triples})
print("a-b crossings with no c-line:", missing, "(= R03,R04,R14,R30,R40,R41 in the sketch)")

fig, ax = plt.subplots(figsize=(7, 6))
Y = np.array([-1.2, N + 0.2])
for i in range(N): ax.plot(a_x(i, Y), Y, color="crimson", lw=1.5); ax.text(a_x(i, Y[1]), Y[1]+.1, f"a{i}", color="crimson", ha="center")
for k in range(N): ax.plot(c_x(k, Y), Y, color="green", lw=1.5); ax.text(c_x(k, Y[0]), Y[0]-.3, f"c{k}", color="green", ha="center")
for j in range(N): ax.plot([-3, 5], [j, j], color="goldenrod", lw=1.5); ax.text(5.1, j, f"b{j}", color="goldenrod", va="center")
for i, j, k in triples:
    ax.plot(a_x(i, j), j, "ko", ms=5); ax.text(a_x(i, j)+.05, j+.12, f"{i}{j}{k}", fontsize=7)
for i, j in missing: ax.plot(a_x(i, j), j, "o", mfc="none", mec="gray")
ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Tri-grid: filled = triple point (label i j k, k=i-j+2), open = a-b only")
fig.savefig("trigrid/geometry.png", dpi=150, bbox_inches="tight")

# ---------- 2. passive two-terminal network: nodal analysis ----------
rng = np.random.default_rng(0)
def mask(f): return np.array([[f(i, j) for j in range(N)] for i in range(N)], float)
on_lattice = mask(lambda i, j: abs(i-j) <= 2)
G_ab = rng.uniform(.1, 1, (N, N))                       # device a_i-b_j at every a-b crossing
G_bc = np.zeros((N, N)); G_ac = np.zeros((N, N))         # b-c and a-c devices only at triple points
for i, j, k in triples: G_bc[j, k] = rng.uniform(.1, 1); G_ac[i, k] = rng.uniform(.1, 1)

M = 3*N; A = np.zeros((M, M))
A[:N, N:2*N] = G_ab; A[N:2*N, 2*N:] = G_bc; A[:N, 2*N:] = G_ac
A = A + A.T; L = np.diag(A.sum(1)) - A                   # weighted graph Laplacian, I = L V
fam = {"a": range(0, N), "b": range(N, 2*N), "c": range(2*N, 3*N)}

def solve(driven, Vd, floating):
    """driven lines held at Vd, floating lines free (KCL=0), all others at virtual ground (sensed)."""
    V = np.zeros(M); d = [n for f in driven for n in fam[f]]; fl = [n for f in floating for n in fam[f]]
    V[d] = Vd
    if fl:
        rest = [n for n in range(M) if n not in fl]
        V[fl] = np.linalg.solve(L[np.ix_(fl, fl)], -L[np.ix_(fl, rest)] @ V[rest])
    return V, -(L @ V)                                    # current delivered INTO each sensing amp

Va = rng.uniform(-1, 1, N)
# mode 1: drive a, sense b and c -> two different MVMs on the same input, simultaneously
_, I = solve("a", Va, "")
assert np.allclose(I[fam["b"]], G_ab.T @ Va) and np.allclose(I[fam["c"]], G_ac.T @ Va)
print("\nmode 'drive a | sense b,c': I_b = G_ab^T Va and I_c = G_ac^T Va in one shot  OK")
# mode 2: drive a, sense b, float c -> Schur complement: direct path + two-hop path
_, I = solve("a", Va, "c")
D = np.diag(G_ac.sum(0) + G_bc.sum(0))
Meff = G_ab.T + G_bc @ np.linalg.inv(D) @ G_ac.T
assert np.allclose(I[fam["b"]], Meff @ Va)
print("mode 'drive a | float c | sense b': I_b = [G_ab^T + G_bc D^-1 G_ac^T] Va  OK (skip + normalized product)")
print("   -> still LINEAR in the inputs: any passive 2-terminal tri-grid is just a 15-node resistor network")

# ---------- 3. three-terminal cell at each triple point ----------
# vertical pillar a_i (bottom) -> c_k (top), gated by b_j (middle layer):  I = w_ij * Vb_j * (Va_i - Vc_k)
def tri_cell(Va, Vb, W, ncl, kfun):
    Ic = np.zeros(ncl)
    for i in range(len(Va)):
        for j in range(len(Vb)):
            k = kfun(i, j)
            if 0 <= k < ncl: Ic[k] += W[i, j] * Vb[j] * Va[i]   # c held at virtual ground
    return Ic
x, h = rng.normal(size=N), rng.normal(size=N)
Ic = tri_cell(x, h, np.ones((N, N)), N, lambda i, j: i - j + 2)
assert np.allclose(Ic, np.correlate(x, h, "same")[::-1]) or np.allclose(Ic, np.correlate(x, h, "same"))
print("\n3-terminal cells, sketch hexagon (5 c-lines): I_c = central 5 lags of xcorr(Va, Vb)  OK")
# full version: 2N-1 c-lines, b indexed the other way (k = i + j) -> full linear convolution
Ic = tri_cell(x, h, np.ones((N, N)), 2*N-1, lambda i, j: i + j)
assert np.allclose(Ic, np.convolve(x, h))
print("extended lattice (2N-1 = 9 c-lines, k=i+j): I_c = np.convolve(Va, Vb) exactly  OK  (polynomial product!)")
