import numpy as np, itertools
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

N = 5
# Vertices in the sketch: a_i and b_j cross on the shaded hexagon only where |i-j|<=2,
# and the c-line through that crossing is k = i - j + 2 (c0 hits R02,R13,R24; c4 hits R20,R31,R42)
V = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]
print("vertices:", len(V), " (full crossbar would be", N*N, ")")
for j in reversed(range(N)):
    print(f"  b{j}:", " ".join(f"R{i}{j}" for (i, jj, k) in V if jj == j))
print("check i - j - k = -2 for all:", all(i - j - k == -2 for i, j, k in V))

# ---------- 1. Linear passive regime: any device is a delta of 3 conductances -> Laplacian ----------
rng = np.random.default_rng(0)
idx = lambda fam, n: {"a": 0, "b": N, "c": 2*N}[fam] + n
L = np.zeros((3*N, 3*N))
for (i, j, k) in V:
    # Y-device (alpha,beta,gamma to an internal node) -> Y-Delta transform
    al, be, ga = rng.uniform(1, 2, 3); S = al + be + ga
    for (p, q, g) in [(idx("a", i), idx("b", j), al*be/S), (idx("b", j), idx("c", k), be*ga/S),
                      (idx("a", i), idx("c", k), al*ga/S)]:
        L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
# Superposition test: I(V1+V2) == I(V1)+I(V2)  -> purely linear, no x*y products possible
v1, v2 = rng.normal(size=3*N), rng.normal(size=3*N)
print("passive network is linear:", np.allclose(L@(v1+v2), L@v1 + L@v2))

# Floating c-lines: Kron reduction gives effective a-b map = G_ab + G_ac D_c^-1 G_cb (matrix product, passively)
A, B, C = range(0, N), range(N, 2*N), range(2*N, 3*N)
AB = list(A) + list(B)
Leff = L[np.ix_(AB, AB)] - L[np.ix_(AB, C)] @ np.linalg.solve(L[np.ix_(C, C)], L[np.ix_(C, AB)])
print("effective a-b coupling with c floating (dense, though direct a-b is banded):")
print(np.round(-Leff[:N, N:], 3))

# ---------- 2. Multiplicative (bilinear/trilinear) vertex device ----------
# T[i,j,k] = w_ij * delta(k, i-j+2): a 3-tensor living on a plane slice of the N^3 cube
T = np.zeros((N, N, N))
for (i, j, k) in V: T[i, j, k] = 1.0
x = rng.normal(size=N)        # on a-lines
y = rng.normal(size=N)        # on b-lines
h = rng.normal(size=N)        # on c-lines
out_c = np.einsum("ijk,i,j->k", T, x, y)   # drive a,b ; read c
out_b = np.einsum("ijk,i,k->j", T, x, h)   # drive a,c ; read b
out_a = np.einsum("ijk,j,k->i", T, y, h)   # drive b,c ; read a
# Compare to explicit correlation/convolution sums (truncated to the hexagon window)
ref_c = np.array([sum(x[i]*y[i-k+2] for i in range(N) if 0 <= i-k+2 < N) for k in range(N)])
ref_b = np.array([sum(x[i]*h[i-j+2] for i in range(N) if 0 <= i-j+2 < N) for j in range(N)])
ref_a = np.array([sum(y[j]*h[i-j+2] for j in range(N) if 0 <= i-j+2 < N) for i in range(N)])
print("a,b->c is cross-correlation  :", np.allclose(out_c, ref_c))
print("a,c->b is correlation w/ kernel on c-lines :", np.allclose(out_b, ref_b))
print("b,c->a is convolution (transpose mode)     :", np.allclose(out_a, ref_a))

# ---------- picture ----------
fig, ax = plt.subplots(figsize=(7, 6))
P = lambda i, j: np.array([i - 0.5*j, j*np.sqrt(3)/2])   # (a,b) -> plane, triangular lattice
cols = plt.cm.viridis(np.linspace(0, 1, N))
for (i, j, k) in V:
    p = P(i, j); ax.scatter(*p, s=500, color=cols[k], zorder=3, edgecolor="k")
    ax.text(*p, f"{i}{j}{k}", ha="center", va="center", fontsize=7, color="w", zorder=4)
for k in range(N):
    pts = np.array([P(i, j) for (i, j, kk) in V if kk == k]); ax.plot(*pts.T, color=cols[k], lw=3, label=f"c{k}: i-j={k-2}")
ax.set_aspect("equal"); ax.axis("off"); ax.legend(loc="upper left", fontsize=8)
ax.set_title("Tri-grid vertices (i,j,k): k = i - j + 2\nhexagon = plane slice of the 5x5x5 index cube")
plt.savefig("trigrid_lattice.png", dpi=150, bbox_inches="tight")
