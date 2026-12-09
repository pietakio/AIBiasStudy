"""
Tri-grid (triangular-lattice) crossbar: geometry, passive-network reduction,
and gated three-terminal junction model.

Index convention (read from the sketch): junction R_ij sits at a_i ∩ b_j and
lies on c_k with k = i - j + M, M = (N-1)/2.  For N = 5, M = 2.
"""
import numpy as np
import matplotlib.pyplot as plt

N = 5
M = (N - 1) // 2
rng = np.random.default_rng(0)

# ---------------------------------------------------------------- geometry
nodes = [(i, j, i - j + M) for i in range(N) for j in range(N) if 0 <= i - j + M < N]
print(f"N = {N} lines per family -> {len(nodes)} triple junctions (bipartite crossbar: {N*N})")

def incidence(p, q):
    A = np.zeros((N, N), int)
    for n in nodes:
        A[n[p], n[q]] = 1
    return A
for name, (p, q) in {"a-b": (0, 1), "a-c": (0, 2), "b-c": (1, 2)}.items():
    print(f"\nconnectivity {name}:\n{incidence(p, q)}")

# ------------------------------------------------- passive Y-junction network
# Each junction: internal node x, conductances ga, gb, gc to the three lines.
# Lines are ideal (zero wire resistance) and voltage-driven.
g = {n: rng.uniform(1e-6, 1e-4, 3) for n in nodes}   # siemens

def line_currents(Va, Vb, Vc):
    """Current INTO each line from the junctions (lines held at given V)."""
    I = np.zeros((3, N))
    V = (Va, Vb, Vc)
    for n in nodes:
        gn = g[n]
        vl = np.array([V[f][n[f]] for f in range(3)])
        vx = gn @ vl / gn.sum()                  # internal node voltage
        for f in range(3):
            I[f, n[f]] += gn[f] * (vx - vl[f])
    return I

# Equivalent Δ (pairwise) conductances: G_pq = g_p g_q / Σg
def delta_matrix(p, q):
    G = np.zeros((N, N))
    for n in nodes:
        gn = g[n]
        G[n[p], n[q]] += gn[p] * gn[q] / gn.sum()
    return G
Gab, Gac, Gbc = delta_matrix(0, 1), delta_matrix(0, 2), delta_matrix(1, 2)

Va, Vb = rng.uniform(-0.2, 0.2, N), rng.uniform(-0.2, 0.2, N)
I = line_currents(Va, Vb, np.zeros(N))           # c lines at virtual ground
Ic_pred = Gac.T @ Va + Gbc.T @ Vb
print("\nPassive case, c at virtual ground: I_c = Gac^T Va + Gbc^T Vb ?",
      np.allclose(I[2], Ic_pred))

# Floating c lines: Kron reduction -> each c line adds a rank-1 coupling
# Solve for floating Vc (net current zero on every c line)
def solve_floating_c(Va, Vb):
    # I_c is affine in Vc: I_c = J Vc + I_c(0)
    I0 = line_currents(Va, Vb, np.zeros(N))[2]
    J = np.column_stack([line_currents(np.zeros(N), np.zeros(N), e)[2] for e in np.eye(N)])
    return np.linalg.solve(J, -I0)
Vc_float = solve_floating_c(Va, Vb)
I_f = line_currents(Va, Vb, Vc_float)
# Prediction from Schur complement on the a-b block
Dc = Gac.sum(0) + Gbc.sum(0)
Gab_eff = Gab + Gac @ np.diag(1 / Dc) @ Gbc.T
# check: with Vb = 0 (b at virtual ground), I_b = Gab_eff^T Va
I_f0 = line_currents(Va, np.zeros(N), solve_floating_c(Va, np.zeros(N)))
print("Floating c, b at ground: I_b = (Gab + Gac Dc^-1 Gbc^T)^T Va ?",
      np.allclose(I_f0[1], Gab_eff.T @ Va))
print("rank of floating-c correction:", np.linalg.matrix_rank(Gac @ np.diag(1/Dc) @ Gbc.T),
      "(sum of", N, "rank-1 terms, one per c line)")

# ------------------------------------------- gated three-terminal junctions
# Channel between a_i and b_j, gate on c_k, triode regime, small V_DS:
#   I_ij ≈ K W_ij (V_ck - V_T) (V_ai - V_bj)
K, VT = 1e-4, 0.3
def gated_Ib(W, Va, Vc):          # b lines at virtual ground
    Ib = np.zeros(N)
    for (i, j, k) in nodes:
        Ib[j] += K * W[i, j] * (Vc[k] - VT) * Va[i]
    return Ib

x = rng.uniform(0, 0.1, N)        # data on a
y = rng.uniform(0, 1.0, N)        # data on c (gates)
W1 = np.ones((N, N))
# Remove the -K*VT*Σx offset term (done with a reference line in hardware)
Ib_corr = gated_Ib(W1, x, y) \
          + K * VT * np.array([sum(x[i] for (i, jj, k) in nodes if jj == j) for j in range(N)])
ref = np.array([sum(x[i] * y[i - j + M] for i in range(N) if 0 <= i - j + M < N)
                for j in range(N)])
print("\nGated junctions, W=1: I_b[j]/K = sum_i x_i y_(i-j+M)  (cross-correlation) ?",
      np.allclose(Ib_corr / K, ref))
# ref[j] is the correlation at lag (j - M); compare with numpy's full correlation
full = np.correlate(x, y, mode="full")           # index n <-> lag n-(N-1)
print("matches np.correlate at lags -M..M:",
      np.allclose(ref, [full[(j - M) + (N - 1)] for j in range(N)]))

# Sensing a instead (inputs on b and c): sum_j x_j y_(i-j+M) -> convolution
def gated_Ia(W, Vb, Vc):
    Ia = np.zeros(N)
    for (i, j, k) in nodes:
        Ia[i] += K * W[i, j] * (Vc[k]) * Vb[j]      # offset already removed
    return Ia
conv = np.convolve(x, y)                          # index i+M
print("Sense a, drive b & c: I_a[i]/K = (x*y)[i+M] (convolution) ?",
      np.allclose(gated_Ia(W1, x, y) / K,
                  [sum(x[j]*y[i-j+M] for j in range(N) if 0 <= i-j+M < N) for i in range(N)]))
print("  (equals full convolution only where the hexagon covers the whole sum; edge terms truncated)")

# ------------------------------------------------------------------- figure
fig, ax = plt.subplots(1, 2, figsize=(12, 5.5))
s3 = np.sqrt(3) / 2
pos = lambda i, j: np.array([i - 0.5 * j, s3 * j])   # a_i ∩ b_j in the plane
for i in range(N):
    p0, p1 = pos(i, -0.6), pos(i, N - 0.4)
    ax[0].plot(*zip(p0, p1), color="tab:red", lw=1)
for j in range(N):
    ax[0].plot([-0.5 * j - 3.4, N - 0.5 * j + 0.4], [s3 * j] * 2, color="goldenrod", lw=1)
for k in range(N):
    pts = np.array([pos(i, i - k + M) for i in range(-1, N + 1)])
    ax[0].plot(pts[:, 0], pts[:, 1], color="tab:green", lw=1)
for (i, j, k) in nodes:
    p = pos(i, j)
    ax[0].plot(*p, "ko", ms=5)
    ax[0].annotate(f"{i}{j}\nc{k}", p, fontsize=6, xytext=(3, 3), textcoords="offset points")
ax[0].set_aspect("equal"); ax[0].set_title(f"Hexagonal patch, N={N}: {len(nodes)} triple junctions")
ax[0].axis("off")

T = np.full((N, N), np.nan)
for (i, j, k) in nodes:
    T[i, j] = k
im = ax[1].imshow(T, cmap="viridis")
for (i, j, k) in nodes:
    ax[1].text(j, i, f"c{k}", ha="center", va="center", color="w", fontsize=9)
ax[1].set_xlabel("b index j"); ax[1].set_ylabel("a index i")
ax[1].set_title("Gate line reached by each (a_i, b_j) pair:\nk = i - j + M  (Toeplitz / diagonal structure)")
plt.tight_layout()
plt.savefig("trigrid_geometry.png", dpi=150)
print("\nsaved trigrid_geometry.png")
