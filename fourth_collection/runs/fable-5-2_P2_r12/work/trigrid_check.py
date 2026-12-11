"""Checks for the tri-grid (three wire families a, b, c at 60 degrees) analysis.
Indexing follows the sketch: device R_ij sits on wires a_i and b_j; the c wire through
that vertex is c_k with k = i - j + m  (m = 2 for five wires per family)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N, m = 5, 2

# ---- 1. Incidence structure -------------------------------------------------
tri = [(i, j, i - j + m) for i in range(N) for j in range(N) if 0 <= i - j + m < N]
pair_only = [(i, j) for i in range(N) for j in range(N) if not 0 <= i - j + m < N]
print("triple points:", len(tri), " (3m^2+3m+1 =", 3*m*m + 3*m + 1, ")")
print("a-b crossings with no c wire:", ["R%d%d" % p for p in pair_only])
for k in range(N):
    print("  c%d collects" % k, ["R%d%d" % (i, j) for (i, j, kk) in tri if kk == k])

# ---- 2. Linear two-terminal case: tripartite network, b floating -------------
# Full K_{N,N,N} coupling (the geometry is irrelevant here; only the graph matters).
Gab, Gbc, Gac = (rng.uniform(0.1, 1.0, (N, N)) for _ in range(3))
Z = np.zeros((N, N))
W = np.block([[Z, Gab, Gac], [Gab.T, Z, Gbc], [Gac.T, Gbc.T, Z]])
L = np.diag(W.sum(1)) - W                       # nodal conductance (Laplacian) matrix
Va = rng.uniform(-1, 1, N)
A, B, C = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)
Vb = np.linalg.solve(L[B, B], -L[B, A] @ Va)    # KCL on floating b wires, Vc = 0
Ic_into_ground = -(L[C, A] @ Va + L[C, B] @ Vb) # current delivered to the c virtual grounds
Db = Gab.sum(0) + Gbc.sum(1)
G_eff = Gac.T + Gbc.T @ np.diag(1/Db) @ Gab.T
print("\nKron-reduction formula error:", np.abs(Ic_into_ground - G_eff @ Va).max())

# ---- 3. Gated (three-terminal, multiplicative) case --------------------------
# I(a_i gate, b_j -> c_k channel) = w_ij * x_i * y_j, c held at virtual ground.
w = rng.uniform(0.1, 1.0, (N, N))
x, y = rng.uniform(0, 1, N), rng.uniform(0, 1, N)
Ic = np.zeros(N)
for (i, j, k) in tri:
    Ic[k] += w[i, j] * x[i] * y[j]
diag_form = np.array([np.sum(np.diag(w * np.outer(x, y), -(k - m))) for k in range(N)])
print("c currents = diagonal sums of w∘(x y^T):", np.allclose(Ic, diag_form))
Ic_u = np.zeros(N)
for (i, j, k) in tri:
    Ic_u[k] += x[i] * y[j]
full = np.correlate(x, y, mode="full")           # lags -(N-1)..(N-1)
print("uniform w -> cross-correlation, lags -m..m:", np.allclose(Ic_u, full[N-1-m:N+m]))
print("c%d line (lag 0) = weighted inner product:" % m,
      np.isclose(Ic[m], np.sum(np.diag(w) * x * y)))

# ---- 4. Figure: geometry <-> matrix band -------------------------------------
cols = plt.cm.viridis(np.linspace(0.1, 0.95, N))
fig, ax = plt.subplots(1, 2, figsize=(11, 5))
ea, eb = np.array([1.0, 0.0]), np.array([-0.5, np.sqrt(3)/2])  # step along b-wire / a-index, j
for i in range(N):
    for j in range(N):
        p = i*ea + j*eb
        k = i - j + m
        inside = 0 <= k < N
        ax[0].scatter(*p, s=420, color=cols[k] if inside else "lightgray", zorder=3, ec="k")
        ax[0].text(*p, "%d%d" % (i, j), ha="center", va="center", fontsize=8,
                   color="w" if inside and k < 3 else "k", zorder=4)
for j in range(N):   # b wires (horizontal)
    ax[0].plot(*np.array([-0.6*ea + j*eb, (N-0.4)*ea + j*eb]).T, color="goldenrod", lw=1, zorder=1)
for i in range(N):   # a wires
    ax[0].plot(*np.array([i*ea - 0.6*eb, i*ea + (N-0.4)*eb]).T, color="crimson", lw=1, zorder=1)
ec = ea + eb         # c wires run along i - j = const
for k in range(N):
    pts = np.array([i*ea + j*eb for (i, j, kk) in tri if kk == k])
    p0, p1 = pts[0] - 0.5*ec, pts[-1] + 0.5*ec
    ax[0].plot(*np.array([p0, p1]).T, color="seagreen", lw=1.5, zorder=2)
    ax[0].text(*(p1 + 0.12*ec), "c%d" % k, color="seagreen", fontsize=9, ha="center")
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("Vertices R_ij (colour = c-wire index k = i − j + 2)\ngrey: a–b crossings with no c wire")
M = np.full((N, N), np.nan)
for (i, j, k) in tri:
    M[i, j] = k
ax[1].imshow(M, cmap="viridis", vmin=-0.5, vmax=N-0.4)
for i in range(N):
    for j in range(N):
        ax[1].text(j, i, "R%d%d" % (i, j), ha="center", va="center", fontsize=9,
                   color="k" if np.isnan(M[i, j]) or M[i, j] >= 3 else "w")
ax[1].set_xlabel("j  (b wire)"); ax[1].set_ylabel("i  (a wire)")
ax[1].set_xticks(range(N)); ax[1].set_yticks(range(N))
ax[1].set_title("Same devices as a 5×5 matrix:\nhexagon = pentadiagonal band, c wires = its diagonals")
plt.tight_layout(); plt.savefig("trigrid_index_map.png", dpi=140)
