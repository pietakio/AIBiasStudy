"""Tri-grid memristor array: sanity checks of three claims.
Indexing follows Rachel's drawing: node R_ij sits on a_i, b_j and c_k with k = i - j + 2.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
N, OFF = 5, 2

# ---- 1. incidence structure ------------------------------------------------
nodes = [(i, j, i - j + OFF) for i in range(N) for j in range(N) if 0 <= i - j + OFF < N]
print("1. triple points inside hexagon:", len(nodes), "of", N * N, "a-b crossings")
print("   nodes per c-line:", [sum(1 for n in nodes if n[2] == k) for k in range(N)])

# ---- 2. passive linear case: pairwise 2-terminal devices (delta at each node)
# Full nodal analysis on the 3N wire terminals, then compare with Schur formula.
Gab = rng.uniform(0.1, 1, (N, N)); Gbc = rng.uniform(0.1, 1, (N, N)); Gca = rng.uniform(0.1, 1, (N, N))
W = np.zeros((3 * N, 3 * N))                      # weighted adjacency, order [a | b | c]
W[:N, N:2*N] = Gab;  W[N:2*N, 2*N:] = Gbc;  W[2*N:, :N] = Gca
W = W + W.T
L = np.diag(W.sum(1)) - W                         # Laplacian: I = L V
Va = rng.normal(size=N)
# drive a, hold c at virtual ground, let b float (zero net current)
ia, ib, ic = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)
Vb = np.linalg.solve(L[ib, ib], -L[ib, ia] @ Va)  # KCL on floating b wires
V = np.concatenate([Va, Vb, np.zeros(N)])
Ic_full = -(L @ V)[ic]                            # current flowing INTO the c terminals
Db = np.diag(Gab.sum(0) + Gbc.sum(1))
Ic_formula = (Gca + Gbc.T @ np.linalg.inv(Db) @ Gab.T) @ Va
print("2. floating-b readout matches (Gca + Gcb Db^-1 Gba) Va:", np.allclose(Ic_full, Ic_formula))

# ---- 3. three-terminal case: channel a_i -> b_j, gated by c_k ---------------
# device current = G_ij * kappa(Vc_k) * (Va_i - Vb_j); b lines at virtual ground
def tri_read(G, x, kappa):
    y = np.zeros(N)
    for i, j, k in nodes:
        y[j] += G[i, j] * kappa[k] * x[i]
    return y
x = rng.normal(size=N); kappa = rng.normal(size=N)
y = tri_read(np.ones((N, N)), x, kappa)
print("3. uniform G: b-currents == 'same'-padded cross-correlation of x with the c-voltage kernel:",
      np.allclose(y, np.correlate(x, kappa, mode="same")))
# symmetric role swap: drive a and b, collect on c (needs a multiplying element)
bvec = rng.normal(size=N)
z = np.zeros(N)
for i, j, k in nodes: z[k] += x[i] * bvec[j]
print("   drive a and b, read c == full cross-correlation, central lags:",
      np.allclose(z, np.correlate(x, bvec, mode="full")[N-1-OFF:N+OFF]))

# ---- figure -----------------------------------------------------------------
fig, ax = plt.subplots(1, 2, figsize=(11, 5))
cm = plt.cm.viridis(np.linspace(0.1, 0.95, N))
ea, eb = np.array([0.5, -np.sqrt(3) / 2]), np.array([1.0, 0.0])   # lattice steps
pos = lambda i, j: i * eb + j * (-ea)        # a_i lines run along ea, b_j lines along eb
for i, j, k in nodes:
    ax[0].scatter(*pos(i, j), s=420, color=cm[k], zorder=3, edgecolor="k")
    ax[0].text(*pos(i, j), f"{i}{j}", ha="center", va="center", color="w", fontsize=9, zorder=4)
for n in range(N):
    pa = [pos(n, j) for j in range(N) if 0 <= n - j + OFF < N]
    pb = [pos(i, n) for i in range(N) if 0 <= i - n + OFF < N]
    pc = [pos(i, i - n + OFF) for i in range(N) if 0 <= i - n + OFF < N]
    for p, col in ((pa, "crimson"), (pb, "goldenrod"), (pc, "limegreen")):
        p = np.array(p); ax[0].plot(p[:, 0], p[:, 1], color=col, lw=2.5, zorder=1)
ax[0].set_aspect("equal"); ax[0].axis("off")
ax[0].set_title("Tri-grid: node label = ij, colour = c-line index k")
M = np.full((N, N), np.nan)
for i, j, k in nodes: M[i, j] = k
ax[1].imshow(M, cmap="viridis", vmin=-0.5, vmax=N - 0.4)
for i in range(N):
    for j in range(N):
        ax[1].text(j, i, f"c{i-j+OFF}" if not np.isnan(M[i, j]) else "—", ha="center", va="center",
                   color="w" if not np.isnan(M[i, j]) else "gray")
ax[1].set_xlabel("j  (b-line)"); ax[1].set_ylabel("i  (a-line)")
ax[1].set_title("Same thing as a matrix: each c-line is a diagonal")
plt.tight_layout(); plt.savefig("trigrid_structure.png", dpi=130)
