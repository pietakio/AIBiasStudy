"""
Tri-grid (three-family triangular) crossbar: structural checks.
Indexing (from the sketch): a_i, b_j (horizontal), c_k with k = i - j + (s-1).
Hexagon of side s -> N = 2s-1 lines per family.
"""
import numpy as np
import matplotlib.pyplot as plt
rng = np.random.default_rng(0)

s = 3; N = 2*s - 1; off = s - 1
nodes = [(i, j, i - j + off) for i in range(N) for j in range(N) if 0 <= i - j + off < N]
print(f"N={N} lines/family, triple junctions = {len(nodes)} (expect 3s^2-3s+1 = {3*s*s-3*s+1})")

# ---- pairwise incidence masks
M = {p: np.zeros((N, N), int) for p in ("ab", "bc", "ac")}
for i, j, k in nodes:
    M["ab"][i, j] = M["bc"][j, k] = M["ac"][i, k] = 1
for p, m in M.items():
    print(p, "mask (density %.2f):\n" % m.mean(), m)

# ---- (1) Passive Delta cell, all lines clamped -> tripartite Laplacian
# variables ordered [a0..a4, b0..b4, c0..c4]
def laplacian(g):            # g[n] = (g_ab, g_bc, g_ca) for node n
    L = np.zeros((3*N, 3*N))
    for (i, j, k), (gab, gbc, gca) in zip(nodes, g):
        for u, v, w in ((i, N+j, gab), (N+j, 2*N+k, gbc), (2*N+k, i, gca)):
            L[u, u] += w; L[v, v] += w; L[u, v] -= w; L[v, u] -= w
    return L
g = rng.uniform(1, 10, (len(nodes), 3)) * 1e-6
L = laplacian(g)
x = rng.uniform(-0.2, 0.2, N)
V = np.concatenate([x, np.zeros(N), np.zeros(N)])   # drive a, virtual-ground b and c
I = L @ V
Gab = np.zeros((N, N)); Gac = np.zeros((N, N))
for (i, j, k), (gab, gbc, gca) in zip(nodes, g):
    Gab[i, j] = gab; Gac[i, k] = gca
print("\n(1) dual VMM: I_b == -Gab^T x ?", np.allclose(I[N:2*N], -Gab.T @ x),
      "| I_c == -Gac^T x ?", np.allclose(I[2*N:], -Gac.T @ x))

# ---- (2) b family floating -> Schur complement (Kron reduction)
a, b, c = np.arange(N), np.arange(N, 2*N), np.arange(2*N, 3*N)
ext = np.r_[a, c]
Lred = L[np.ix_(ext, ext)] - L[np.ix_(ext, b)] @ np.linalg.solve(L[np.ix_(b, b)], L[np.ix_(b, ext)])
Vext = np.r_[x, np.zeros(N)]
# direct nodal solve for floating b voltages
Vb = np.linalg.solve(L[np.ix_(b, b)], -L[np.ix_(b, ext)] @ Vext)
Ic_direct = (L @ np.r_[x, Vb, np.zeros(N)])[c]
print("(2) floating-b: Kron-reduced I_c matches nodal solve?", np.allclose((Lred @ Vext)[N:], Ic_direct))
Dbinv = np.diag(1/np.diag(L[np.ix_(b, b)]))
Gbc = np.zeros((N, N))
for (i, j, k), (gab, gbc, gca) in zip(nodes, g): Gbc[j, k] = gbc
print("    effective a->c transfer = Gac + Gab Db^-1 Gbc (two-hop) ?",
      np.allclose(-(Lred[:N, N:]), Gac + Gab @ Dbinv @ Gbc))

# ---- (3) Multiplicative 3-terminal cell: I_ab = W_ij * z_k * x_i, output summed on b_j
W = np.ones((N, N))
z = rng.uniform(0, 1, N)
Ib = np.zeros(N)
for i, j, k in nodes: Ib[j] += W[i, j] * x[i] * z[k]
# compare with discrete cross-correlation at lags m = j - off  (sum_i x_i z_{i-m})
ref = np.array([sum(x[i]*z[i-(j-off)] for i in range(N) if 0 <= i-(j-off) < N) for j in range(N)])
print("(3) multiplicative cell, W=1: I_b[j] = (x * z) correlation at lag j-%d ?" % off, np.allclose(Ib, ref))
full = np.correlate(z, x, mode="full")  # numpy convention check
print("    numpy 'full' correlation central %d lags equal?" % N,
      np.allclose(ref, full[N-1-off:N-1+off+1][::-1]) or np.allclose(ref, full[N-1-off:N-1+off+1]))

# ---- figure: geometry + masks
fig, ax = plt.subplots(1, 4, figsize=(15, 4))
for i, j, k in nodes:
    X, Y = i - 0.5*j, j*np.sqrt(3)/2   # a-lines go down-right, matching the sketch
    ax[0].plot(X, Y, "ko", ms=4)
ax[0].set_title(f"{len(nodes)} triple junctions (s={s})"); ax[0].set_aspect("equal"); ax[0].axis("off")
for axi, p in zip(ax[1:], ("ab", "bc", "ac")):
    axi.imshow(M[p], cmap="Greys"); axi.set_title(f"G_{p} support (density {M[p].mean():.2f})")
    axi.set_xlabel(p[1] + " index"); axi.set_ylabel(p[0] + " index")
plt.tight_layout(); plt.savefig("trigrid_structure.png", dpi=130)
print("\nasymptotic pairwise density (3s^2-3s+1)/(2s-1)^2 for s=3,10,100:",
      [round((3*q*q-3*q+1)/(2*q-1)**2, 3) for q in (3, 10, 100)])
