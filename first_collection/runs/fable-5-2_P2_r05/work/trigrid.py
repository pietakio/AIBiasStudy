"""Tri-grid (three wire families at 60 deg) -- structural and circuit checks."""
import numpy as np
rng = np.random.default_rng(0)
N = 5
c0 = N // 2                      # offset so that c-line index k = i + j - c0

# ---------- 1. Geometry / incidence ----------
triple = [(i, j, i + j - c0) for i in range(N) for j in range(N) if 0 <= i + j - c0 < N]
print("triple points:", len(triple), " (a x b crossings total:", N * N, ")")
print("nodes per c-line:", [sum(1 for t in triple if t[2] == k) for k in range(N)])

# ---------- 2. Linear 2-terminal devices: tripartite Laplacian ----------
def masked(pairs):
    G = np.zeros((N, N))
    for p, q in pairs:
        G[p, q] = rng.uniform(0.1, 1.0)
    return G
Gab = masked([(i, j) for i, j, k in triple])     # rows a, cols b
Gbc = masked([(j, k) for i, j, k in triple])     # rows b, cols c
Gca = masked([(k, i) for i, j, k in triple])     # rows c, cols a
Z = np.zeros((N, N))
A = np.block([[Z, Gab, Gca.T], [Gab.T, Z, Gbc], [Gca, Gbc.T, Z]])   # adjacency (a,b,c)
L = np.diag(A.sum(1)) - A
a, b, c = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)

Va = rng.normal(size=N)
# (i) a driven, b at virtual ground, c FLOATING  -> solve KCL on c
Vc = np.linalg.solve(L[c, c], -L[c, a] @ Va)
Ib = -(L[b, a] @ Va + L[b, c] @ Vc)              # current delivered into b-line virtual grounds
Dc = np.diag(L[c, c].diagonal())
Geff = Gab.T + Gbc @ np.linalg.inv(Dc) @ Gca
print("\nfloating-c check, |I_b - (G_ba + G_bc Dc^-1 G_ca) V_a| =", np.abs(Ib - Geff @ Va).max())
print("rank(G_ba) =", np.linalg.matrix_rank(Gab), " rank(two-hop term) =", np.linalg.matrix_rank(Gbc @ np.linalg.inv(Dc) @ Gca))

# (ii) a driven, b and c both floating -> harmonic extension (a genuine linear solve)
f = slice(N, 3 * N)
Vf = np.linalg.solve(L[f, f], -L[f, a] @ Va)
print("b,c floating: V range on floating wires [%.3f, %.3f] vs input range [%.3f, %.3f] (maximum principle)"
      % (Vf.min(), Vf.max(), Va.min(), Va.max()))
print("cond(L_ff) =", np.linalg.cond(L[f, f]))

# ---------- 3. Three-terminal multiplying devices at triple points ----------
x, y = rng.normal(size=N), rng.normal(size=N)
Ic = np.zeros(N)
for i, j, k in triple:
    Ic[k] += x[i] * y[j]                         # uniform transconductance, I = beta * x_i * y_j
print("\n3-terminal uniform devices: |I_c - np.convolve(x,y,'same')| =", np.abs(Ic - np.convolve(x, y, 'same')).max())

# ---------- 4. Wire / device bookkeeping ----------
print("\ndevices per wire: crossbar %.2f | tri-grid hexagon (3 pairwise per node) %.2f | full K_NNN %.2f"
      % (N * N / (2 * N), 3 * len(triple) / (3 * N), 3 * N * N / (3 * N)))
