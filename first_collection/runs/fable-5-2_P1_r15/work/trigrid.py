"""Tri-grid (three wire families at 60 deg) sanity checks.

Indexing read off the sketch: node R_ij sits on a_i, b_j and c_k with k = i - j + 2.
"""
import itertools
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N = 5
OFF = (N - 1) // 2
nodes = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
print(f"triple points: {len(nodes)}   (a,b)-only crossings left over: {N*N - len(nodes)}")

# ---------- 1. selection margin: how many wires can two different nodes share?
share = max(sum(x == y for x, y in zip(p, q)) for p, q in itertools.combinations(nodes, 2))
print(f"max wires shared by two distinct nodes: {share}  -> select ratio 3:{share} (crossbar is 2:1)")

# ---------- 2. passive case: three 2-terminal memristors per node (delta)
Gab = np.zeros((N, N)); Gbc = np.zeros((N, N)); Gac = np.zeros((N, N))
for i, j, k in nodes:
    Gab[i, j], Gbc[j, k], Gac[i, k] = rng.uniform(0.1, 1.0, 3)

A, B, C = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
W = np.zeros((3 * N, 3 * N))
W[A, B], W[B, C], W[A, C] = Gab, Gbc, Gac
W = W + W.T
L = np.diag(W.sum(1)) - W                     # I = L V, always linear in V
print(f"Laplacian rank: {np.linalg.matrix_rank(L)} of {3*N}")

Va = rng.normal(size=N)
# (i) b and c both held at virtual ground: two mat-vecs from one input
V = np.r_[Va, np.zeros(2 * N)]
I = L @ V
print("b,c grounded:  I_b = -Gab^T Va ?", np.allclose(I[B], -Gab.T @ Va),
      "  I_c = -Gac^T Va ?", np.allclose(I[C], -Gac.T @ Va))

# (ii) c floats (no net current), b grounded: solve the circuit directly ...
Lcc = L[C, C]
Vc = np.linalg.solve(Lcc, -L[C, A] @ Va)
Ib_direct = L[B, A] @ Va + L[B, C] @ Vc
# ... and compare with the closed form  -(Gab^T + Gbc Dc^-1 Gac^T) Va
Dc = np.diag(Gac.sum(0) + Gbc.sum(0))
Meff = Gab.T + Gbc @ np.linalg.inv(Dc) @ Gac.T
print("c floating:    I_b = -(Gab^T + Gbc Dc^-1 Gac^T) Va ?", np.allclose(Ib_direct, -Meff @ Va))
print(f"               floating V_c in [{Vc.min():.3f}, {Vc.max():.3f}],"
      f" drive range [{min(Va.min(),0):.3f}, {max(Va.max(),0):.3f}]  (max principle)")
# superposition still holds in V, but the map is NOT linear in the stored conductances
Va2 = rng.normal(size=N)
f = lambda v: L[B, A] @ v + L[B, C] @ np.linalg.solve(Lcc, -L[C, A] @ v)
print("               linear in V ?", np.allclose(f(Va + Va2), f(Va) + f(Va2)))

# ---------- 3. multiplicative 3-terminal node: I_ab = G_ij * Vc_k * Va_i  (c gates the a-b channel)
G = np.zeros((N, N))
for i, j, k in nodes:
    G[i, j] = 1.0
Vc = rng.normal(size=N)
Ib = np.array([sum(G[i, j] * Va[i] * Vc[k] for (i, j2, k) in nodes if j2 == j) for j in range(N)])
full = np.convolve(Va, Vc[::-1])              # polynomial product a(x) * c_reversed(x), 2N-1 coeffs
print("gated, G=1:    I_b == middle N coeffs of polynomial product ?", np.allclose(Ib, full[OFF:OFF + N][::-1]) or np.allclose(Ib, full[OFF:OFF + N]))
# effective a->b matrix is G (Hadamard) Toeplitz(Vc): each c wire scales one diagonal
T = np.array([[Vc[i - j + OFF] if 0 <= i - j + OFF < N else 0 for j in range(N)] for i in range(N)])
print("               I_b == (G o Toeplitz(Vc))^T Va ?", np.allclose(Ib, (G * T).T @ Va))

# ---------- figure
e1, e2 = np.array([1.0, 0.0]), np.array([-0.5, np.sqrt(3) / 2])
pos = {(i, j): i * e1 + j * e2 for i, j, _ in nodes}
cmap = plt.get_cmap("viridis", N)
fig, ax = plt.subplots(1, 2, figsize=(12, 5.4))
ext = 1.1
for idx in range(N):
    for fam, col, sel, d in (("a", "#e4572e", 0, e2), ("b", "#e0b100", 1, e1), ("c", "#3aa655", 2, e1 + e2)):
        pts = np.array([pos[(i, j)] for i, j, k in nodes if (i, j, k)[sel] == idx])
        t = pts @ d / (d @ d)
        p0, p1 = pts[t.argmin()] - ext * d, pts[t.argmax()] + ext * d
        ax[0].plot(*zip(p0, p1), color=col, lw=2.5, alpha=0.75, zorder=1)
        end = p0 if fam == "a" and False else (p1 if fam != "c" else p0)
        if fam == "a":
            end = p1 if d[1] > 0 else p0
        ax[0].text(*(end + 0.18 * (end - pts.mean(0)) / np.linalg.norm(end - pts.mean(0))),
                   f"{fam}{idx}", color=col, ha="center", va="center", fontsize=11, weight="bold")
for i, j, k in nodes:
    ax[0].scatter(*pos[(i, j)], s=420, color=cmap(k), edgecolor="k", zorder=3)
    ax[0].text(*pos[(i, j)], f"{i}{j}", ha="center", va="center", color="w" if k < 3 else "k", fontsize=9, zorder=4)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("Tri-grid: node R$_{ij}$ lies on c$_k$ with k = i − j + 2\n(colour = which c wire)")

M = np.full((N, N), np.nan)
for i, j, k in nodes:
    M[i, j] = k
ax[1].imshow(M, cmap=cmap, vmin=-0.5, vmax=N - 0.5)
for i in range(N):
    for j in range(N):
        ax[1].text(j, i, f"c{int(M[i,j])}" if not np.isnan(M[i, j]) else "—", ha="center", va="center",
                   color="w" if (not np.isnan(M[i, j]) and M[i, j] < 3) else "k", fontsize=12)
ax[1].set_xticks(range(N), [f"b{j}" for j in range(N)]); ax[1].set_yticks(range(N), [f"a{i}" for i in range(N)])
ax[1].set_title("Same thing as a matrix: each c wire owns one diagonal\n(— = corner cells with no c wire in the hexagon)")
plt.tight_layout(); plt.savefig("trigrid_structure.png", dpi=140)
print("saved trigrid_structure.png")
