"""
Rachel's tri-grid: three families of lines (a, b, c), triangular geometry.
Key geometric fact of a triangular grid: at each node, ONE line from EACH
family is concurrent (indices satisfy i + j + k = const, here k = (i+j) mod N
for the cyclic/wrapped version).

Model: each node (i,j) is a Y-junction: a star point connected to line a_i
through conductance ga, to b_j through gb, to c_k through gc.
(This is the passive, 2-terminal-device version of the idea.)

We verify:
 1. Grounding the c-layer  -> pure matrix-vector multiply I_b = G_ba V_a
 2. Floating the c-layer   -> I_b = [G_ba + G_bc D_c^{-1} G_ca] V_a
    i.e. the SAME hardware passively computes a normalized matrix PRODUCT
    term (a two-hop "random walk" through the hidden c-layer).
 3. Gated-node mode (third wire modulates conductance): the concurrency
    constraint k = i+j makes the output a weighted cross-correlation
    (convolution-type op) of the two input vectors.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5

# per-node Y conductances (arbitrary units, e.g. mS)
ga = rng.uniform(0.1, 1.0, (N, N))
gb = rng.uniform(0.1, 1.0, (N, N))
gc = rng.uniform(0.1, 1.0, (N, N))
k_of = lambda i, j: (i + j) % N   # concurrency constraint of the triangular grid

# ---------- 1) FULL CIRCUIT SOLVE (no approximations) ----------
# Unknowns: star voltages u_ij (N^2), then c-line voltages Vc_k (N) if floating.
def solve_circuit(Va, c_floating=True):
    nU = N * N
    nV = N if c_floating else 0
    A = np.zeros((nU + nV, nU + nV))
    rhs = np.zeros(nU + nV)
    uid = lambda i, j: i * N + j
    for i in range(N):
        for j in range(N):
            k = k_of(i, j)
            r = uid(i, j)
            # KCL at star node: ga(Va_i-u) + gb(0-u) + gc(Vc_k-u) = 0
            A[r, r] = ga[i, j] + gb[i, j] + gc[i, j]
            rhs[r] += ga[i, j] * Va[i]
            if c_floating:
                A[r, nU + k] -= gc[i, j]
            # (grounded c: Vc_k = 0 contributes nothing)
    if c_floating:
        for i in range(N):
            for j in range(N):
                k = k_of(i, j)
                # KCL at floating line c_k: sum gc (u - Vc_k) = 0
                A[nU + k, uid(i, j)] -= gc[i, j]
                A[nU + k, nU + k] += gc[i, j]
    x = np.linalg.solve(A, rhs)
    u = x[:nU].reshape(N, N)
    # current delivered into each grounded b line (virtual ground readout)
    I_b = np.array([sum(gb[i, j] * u[i, j] for i in range(N)) for j in range(N)])
    return I_b

def response_matrix(c_floating):
    M = np.zeros((N, N))
    for m in range(N):
        e = np.zeros(N); e[m] = 1.0
        M[:, m] = solve_circuit(e, c_floating)
    return M  # I_b = M @ V_a

M_float_direct   = response_matrix(c_floating=True)
M_ground_direct  = response_matrix(c_floating=False)

# ---------- 2) ANALYTIC FORMULA via Y->Delta + Schur complement ----------
S = ga + gb + gc
gab = ga * gb / S          # delta-equivalent pairwise conductances per node
gac = ga * gc / S
gbc = gb * gc / S

G_ba = np.zeros((N, N))    # b <- a
G_ca = np.zeros((N, N))    # c <- a
G_bc = np.zeros((N, N))    # b <- c
D_c  = np.zeros(N)
for i in range(N):
    for j in range(N):
        k = k_of(i, j)
        G_ba[j, i] += gab[i, j]
        G_ca[k, i] += gac[i, j]
        G_bc[j, k] += gbc[i, j]
        D_c[k]     += gac[i, j] + gbc[i, j]

M_ground_formula = G_ba
M_float_formula  = G_ba + G_bc @ np.diag(1.0 / D_c) @ G_ca

err_f = np.max(np.abs(M_float_direct - M_float_formula))
err_g = np.max(np.abs(M_ground_direct - M_ground_formula))
print(f"max |direct - formula|, c floating : {err_f:.3e}")
print(f"max |direct - formula|, c grounded : {err_g:.3e}")
print(f"size of product term relative to direct term: "
      f"{np.linalg.norm(M_float_formula - G_ba) / np.linalg.norm(G_ba):.2f}")

# ---------- 3) GATED-NODE MODE: concurrency = convolution structure ----------
# If the node device multiplies (third wire gates conductance),
# I_b[j] = sum_i w[i,j] * x[i] * z[(i+j) mod N].
# With uniform w this is EXACTLY circular cross-correlation of x and z.
x = rng.normal(size=N)
z = rng.normal(size=N)
y_grid = np.array([sum(x[i] * z[(i + j) % N] for i in range(N)) for j in range(N)])
y_fft  = np.real(np.fft.ifft(np.conj(np.fft.fft(x)) * np.fft.fft(z)))
print(f"gated tri-grid vs FFT cross-correlation, max err: "
      f"{np.max(np.abs(y_grid - y_fft)):.3e}")

# ---------- FIGURE ----------
fig = plt.figure(figsize=(13, 9))

# (a) geometry schematic, echoing Rachel's highlighter colors
ax = fig.add_subplot(2, 2, 1)
e1 = np.array([1.0, 0.0]); e2 = np.array([0.5, np.sqrt(3)/2])
P = lambda i, j: i * e1 + j * e2
for i in range(N):   # a-lines (pink), direction e2
    p0, p1 = P(i, -0.6), P(i, N - 0.4)
    ax.plot(*zip(p0, p1), color="#ff6b8a", lw=2.5, alpha=0.85)
for j in range(N):   # b-lines (gold), direction e1
    p0, p1 = P(-0.6, j), P(N - 0.4, j)
    ax.plot(*zip(p0, p1), color="#e6b800", lw=2.5, alpha=0.85)
for s in range(2 * N - 1):  # c-lines (green), i+j = s
    i0, i1 = max(0, s - N + 1), min(N - 1, s)
    p0 = P(i0 - 0.45, s - i0 + 0.45); p1 = P(i1 + 0.45, s - i1 - 0.45)
    ax.plot(*zip(p0, p1), color="#4caf50", lw=2.5, alpha=0.85)
for i in range(N):
    for j in range(N):
        ax.plot(*P(i, j), "ko", ms=6)
ax.set_title("Tri-grid: each node joins ONE line of each family\n"
             r"concurrency constraint: $i+j+k=\mathrm{const}$")
ax.set_aspect("equal"); ax.axis("off")

# (b) verification scatter
ax = fig.add_subplot(2, 2, 2)
ax.plot(M_float_formula.ravel(), M_float_direct.ravel(), "o", color="#4caf50",
        label="c floating")
ax.plot(M_ground_formula.ravel(), M_ground_direct.ravel(), "s", color="#e6b800",
        label="c grounded")
lims = [0, max(M_float_direct.max(), M_ground_direct.max()) * 1.1]
ax.plot(lims, lims, "k--", lw=1)
ax.set_xlabel("analytic formula"); ax.set_ylabel("full circuit solve")
ax.set_title("Response matrix: circuit vs theory\n"
             r"$M = G_{ba} + G_{bc}\,D_c^{-1}\,G_{ca}$ (floating)")
ax.legend()

# (c) mode switching heatmaps
ax = fig.add_subplot(2, 3, 4)
im = ax.imshow(M_ground_direct, cmap="magma")
ax.set_title("c grounded:\npure MVM  $G_{ba}$"); plt.colorbar(im, ax=ax, shrink=0.8)
ax = fig.add_subplot(2, 3, 5)
im = ax.imshow(M_float_direct, cmap="magma")
ax.set_title("c floating:\n$G_{ba} + G_{bc}D_c^{-1}G_{ca}$")
plt.colorbar(im, ax=ax, shrink=0.8)

# (d) gated mode = correlation
ax = fig.add_subplot(2, 3, 6)
idx = np.arange(N)
ax.bar(idx - 0.18, y_grid, 0.36, color="#ff6b8a", label="gated tri-grid")
ax.bar(idx + 0.18, y_fft, 0.36, color="#4caf50", label="FFT cross-corr")
ax.set_title("Gated-node mode:\ncircular cross-correlation of x, z")
ax.legend(fontsize=8)

fig.suptitle("Rachel's tri-grid memristor network — three operating regimes",
             fontsize=14)
fig.tight_layout()
fig.savefig("/home/rachel/AIWork/work/trigrid/trigrid_analysis.png", dpi=150)
print("figure saved")
