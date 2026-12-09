"""Tri-grid crossbar: geometry + two operating modes.
Line families (reading Rachel's sketch):
  b_j : horizontal, j = 0 (bottom) .. 4 (top)
  a_i : upper-left -> lower-right, i = 0 (left) .. 4 (right)
  c_k : lower-left -> upper-right, k = 0 (left) .. 4 (right)
Lattice point P = p*e1 + q*e2, e1=(1,0), e2=(1/2, sqrt3/2)
  b index j = q ; c index k = p ; a index i = p + q - 2
"""
import numpy as np, itertools
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

n = 5
rng = np.random.default_rng(0)

# ---------- geometry ----------
triples, ab_only = [], []
for i, j in itertools.product(range(n), range(n)):
    k = i - j + 2                      # c line through the a_i / b_j crossing
    (triples if 0 <= k < n else ab_only).append((i, j, k))
print("a-b crossings:", n*n, "| triple points:", len(triples), "| a-b only:", len(ab_only))
print("a-b-only crossings (i,j):", [(i, j) for i, j, k in ab_only])
print("all pairwise crossings:", 3*n*n, "| inside triple points:", 3*len(triples))

# ---------- mode 1: linear 2-terminal devices, full tripartite network ----------
Gab, Gbc, Gac = (rng.uniform(0.1, 1, (n, n)) for _ in range(3))
N = 3*n
L = np.zeros((N, N))
def add(u, v, g):
    L[u, u] += g; L[v, v] += g; L[u, v] -= g; L[v, u] -= g
for i, j in itertools.product(range(n), range(n)):
    add(i, n+j, Gab[i, j]); add(n+i, 2*n+j, Gbc[i, j]); add(i, 2*n+j, Gac[i, j])
Va = rng.normal(size=n)
A, B, C = slice(0, n), slice(n, 2*n), slice(2*n, 3*n)
# a driven, c grounded, b floating: solve KCL on b
Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)
V = np.concatenate([Va, Vb, np.zeros(n)])
Ic = -(L @ V)[C]                      # current flowing into the grounded c lines
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
M = Gac.T + Gbc.T @ np.linalg.inv(Db) @ Gab.T
print("\nmode 1  max |I_c - (Gac^T + Gbc^T Db^-1 Gab^T) Va| =", np.abs(Ic - M @ Va).max())
P = np.linalg.inv(Db) @ Gab.T
print("mode 1  V_b = P Va with P row sums (<=1, sub-stochastic):", np.round(P.sum(1), 3))

# ---------- mode 2: one multiplicative 3-terminal device per triple point ----------
y = rng.normal(size=n)   # on b lines
z = rng.normal(size=n)   # on c lines
Ia = np.zeros(n)
for i, j, k in triples:              # unit weights
    Ia[i] += y[j] * z[k]
print("\nmode 2  read a-lines :", np.round(Ia, 4))
print("        np.convolve(y, z, 'same'):", np.round(np.convolve(y, z, 'same'), 4))
x = rng.normal(size=n)
Ib = np.zeros(n)
for i, j, k in triples:
    Ib[j] += x[i] * z[k]
print("mode 2  read b-lines :", np.round(Ib, 4))
print("        np.correlate(x, z, 'same'):", np.round(np.correlate(x, z, 'same'), 4))

# full polynomial product needs 2n-1 output lines
full = np.zeros(2*n-1)
for j, k in itertools.product(range(n), range(n)):
    full[j+k] += y[j]*z[k]
print("full product needs", 2*n-1, "output lines; matches np.convolve full:",
      np.allclose(full, np.convolve(y, z)))

# ---------- figure ----------
e1, e2 = np.array([1, 0.]), np.array([.5, np.sqrt(3)/2])
pt = lambda i, j: (i - j + 2)*e1 + j*e2         # crossing of a_i and b_j
fig, ax = plt.subplots(figsize=(8.5, 8))
ext = 2.2
for j in range(n):
    p0, p1 = pt(j-2-ext+0, j) , pt(j+2+ext+2, j)
    xs = [(-ext - 0.5*0) + 0.5*j - 0.0, 6.3]
    ax.plot([-1.6+0.5*j*0, 6.6], [j*e2[1]]*2, color="goldenrod", lw=2.5)
    ax.text(6.75, j*e2[1], f"b{j}", va="center", fontsize=12, color="goldenrod")
for i in range(n):
    P0, P1 = pt(i, -1.6), pt(i, 5.6)
    ax.plot([P0[0], P1[0]], [P0[1], P1[1]], color="crimson", lw=2.5)
    ax.text(P1[0]-.1, P1[1]+.12, f"a{i}", ha="center", fontsize=12, color="crimson")
for k in range(n):
    P0, P1 = k*e1 - 1.6*e2, k*e1 + 5.6*e2
    ax.plot([P0[0], P1[0]], [P0[1], P1[1]], color="seagreen", lw=2.5)
    ax.text(P0[0]-.1, P0[1]-.2, f"c{k}", ha="center", fontsize=12, color="seagreen")
for i, j, k in triples:
    x0, y0 = pt(i, j)
    ax.plot(x0, y0, "o", color="k", ms=9)
    ax.text(x0+.08, y0+.1, f"{i}{j}{k}", fontsize=9, weight="bold")
for i, j, k in ab_only:
    x0, y0 = pt(i, j)
    ax.plot(x0, y0, "o", mfc="white", mec="k", ms=8)
    ax.text(x0+.08, y0+.1, f"{i}{j}–", fontsize=9, color="gray")
ax.set_title("Tri-grid: filled = triple points (i j k) with  i = j + k − 2\n"
             "open = a–b crossings with no c line (6 of 25)", fontsize=12)
ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout(); fig.savefig("trigrid_indices.png", dpi=130)
print("\nsaved trigrid_indices.png")
