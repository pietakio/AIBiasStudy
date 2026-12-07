"""Tri-grid crossbar sanity checks. Indexing follows the sketch:
node R_ij sits on wires a_i, b_j and c_k with k = i - j + 2 (N=5)."""
import numpy as np, itertools as it
rng = np.random.default_rng(0)
N, h = 5, 2
tri  = [(i, j, i - j + h) for i in range(N) for j in range(N) if 0 <= i - j + h < N]
pair = [(i, j) for i in range(N) for j in range(N) if not 0 <= i - j + h < N]
print("triple nodes:", len(tri), " a-b-only crossings:", sorted(pair))

# ---------- 1. linear case: three 2-terminal memristors (a delta) per node ----------
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gca = np.zeros((N, N))
for i, j, k in tri:
    Gab[i, j], Gbc[j, k], Gca[k, i] = rng.uniform(0.1, 1, 3)
for i, j in pair:
    Gab[i, j] = rng.uniform(0.1, 1)
W = np.block([[np.zeros((N, N)), Gab, Gca.T], [Gab.T, np.zeros((N, N)), Gbc], [Gca, Gbc.T, np.zeros((N, N))]])
L = np.diag(W.sum(1)) - W            # Laplacian: I = L V
A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
x = rng.normal(size=N)

V = np.zeros(3 * N); V[A] = x        # drive A, B and C at virtual ground
I = L @ V
print("B,C grounded: two matvecs  ", np.allclose(-I[B], Gab.T @ x), np.allclose(-I[C], Gca @ x))

# float B: solve KCL on B, read current sunk by C
Vb = np.linalg.solve(L[B, B], -L[B, A] @ x)
V[B] = Vb; I = L @ V
Db = np.diag(W[B].sum(1))
Geff = Gca + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("B floating: I_c = (Gca + Gcb Db^-1 Gba) x :", np.allclose(-I[C], Geff @ x), " KCL on B:", np.allclose(I[B], 0))

# star (one internal node, 3 legs) == delta, so a linear 3-terminal node adds nothing
ga, gb, gc = rng.uniform(0.1, 1, 3); S = ga + gb + gc
Ls = np.array([[ga, 0, 0, -ga], [0, gb, 0, -gb], [0, 0, gc, -gc], [-ga, -gb, -gc, S]])
Lred = Ls[:3, :3] - np.outer(Ls[:3, 3], Ls[3, :3]) / S
print("star->delta G_ab = ga*gb/S:", np.isclose(-Lred[0, 1], ga * gb / S))

# ---------- 2. multiplicative 3-terminal node: I(c_k) += w_ij * x_i * y_j ----------
y = rng.normal(size=N)
Ic = np.zeros(N)
for i, j, k in tri:
    Ic[k] += x[i] * y[j]
print("w=1: c-currents == cross-correlation(x,y) lags -2..2:", np.allclose(Ic, np.correlate(x, y, "same")))
Ic2 = np.zeros(N)
for i, j, k in tri:                  # renumber b wires backwards -> convolution
    Ic2[k] += x[i] * y[N - 1 - j]
print("b reversed: c-currents == np.convolve(x,y,'same'):", np.allclose(Ic2, np.convolve(x, y, "same")))
full = sum(len(tri) for _ in [0]); print("bilinear terms realised:", len(tri), "of", N**3, "possible x_i*y_j->k routings")

# ---------- 3. addressing: wires shared between a selected node and any other ----------
sh = [sum(p == q for p, q in zip(n, m)) for n in tri for m in tri if n != m]
print("max wires shared by two distinct nodes:", max(sh), "(of 3)   [2-layer crossbar: 1 of 2]")

# ---------- 4. projections: how many multi-hit patterns have a unique wire signature? ----------
def sig(nodes, fam):
    s = [np.zeros(N, int) for _ in range(3)]
    for n in nodes:
        for f in range(3): s[f][n[f]] += 1
    return tuple(tuple(s[f]) for f in fam)
for m in (2, 3, 4):
    out = []
    for fam in ((0, 1), (0, 1, 2)):
        d = {}
        for c in it.combinations(tri, m): d.setdefault(sig(c, fam), []).append(c)
        tot = sum(len(v) for v in d.values()); uniq = sum(len(v) for v in d.values() if len(v) == 1)
        out.append(uniq / tot)
    print(f"{m} active nodes: uniquely decodable from a,b sums {out[0]:.1%}  | from a,b,c sums {out[1]:.1%}")
