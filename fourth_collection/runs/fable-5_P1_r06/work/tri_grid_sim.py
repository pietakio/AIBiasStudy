"""
Simulation of a "tri-grid": three families of wires (a, b, c) on a triangular
lattice. Junction (i,j) is the point where line a_i, line b_j and line c_{i+j}
all concur (the defining property of a triangular grid of lines).

Junction model: a 3-way "star" -- each of the three wires connects to a common
center node m_ij through its own memristive conductance ga[i,j], gb[i,j], gc[i,j].
(A purely planar film at the crossing would instead give three independent
pairwise 'delta' conductances; star and delta are equivalent per-junction via
the Y-Delta transform, but behave differently when a terminal is grounded.)

Operating convention (matches the drawing): a-lines driven with voltages Va,
b-lines held at virtual ground and their currents I_b measured, c-lines either
driven, grounded, or left floating.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
N = 5                      # a-lines and b-lines
K = 2 * N - 1              # c-lines, index k = i + j in 0..8

ga = rng.uniform(0.1, 1.0, (N, N))   # wire a_i  -> center of junction (i,j)
gb = rng.uniform(0.1, 1.0, (N, N))   # wire b_j  -> center
gc = rng.uniform(0.1, 1.0, (N, N))   # wire c_{i+j} -> center


def solve(Va, c_mode="grounded", Vc=None):
    """Full nodal analysis. Returns currents flowing into the b-lines (held at 0 V).
    c_mode: 'driven' (potentials Vc), 'grounded' (0 V), 'floating' (KCL on each c-line).
    Unknowns: N*N junction-center potentials, plus K c-line potentials if floating.
    """
    nm = N * N
    nun = nm + (K if c_mode == "floating" else 0)
    A = np.zeros((nun, nun))
    rhs = np.zeros(nun)
    if Vc is None:
        Vc = np.zeros(K)

    def midx(i, j):
        return i * N + j

    # KCL at each junction center:
    # ga*(Va_i - m) + gb*(0 - m) + gc*(Vc_k - m) = 0
    for i in range(N):
        for j in range(N):
            k = i + j
            r = midx(i, j)
            A[r, r] += ga[i, j] + gb[i, j] + gc[i, j]
            rhs[r] += ga[i, j] * Va[i]
            if c_mode == "driven":
                rhs[r] += gc[i, j] * Vc[k]
            elif c_mode == "grounded":
                pass  # Vc = 0
            else:  # floating: Vc_k is unknown nm + k
                A[r, nm + k] -= gc[i, j]

    # KCL on each floating c-line: sum_j gc*(m_ij - Vc_k) = 0
    if c_mode == "floating":
        for k in range(K):
            r = nm + k
            for j in range(max(0, k - N + 1), min(N, k + 1)):
                i = k - j
                A[r, midx(i, j)] += gc[i, j]
                A[r, r] -= gc[i, j]

    x = np.linalg.solve(A, rhs)
    m = x[:nm].reshape(N, N)
    Ib = np.array([sum(gb[i, j] * m[i, j] for i in range(N)) for j in range(N)])
    return Ib


def solve_drive_b(Vb):
    """Reciprocity test: drive the b-lines, sense the a-lines (0 V), c grounded."""
    m = np.zeros((N, N))
    for i in range(N):
        for j in range(N):
            m[i, j] = gb[i, j] * Vb[j] / (ga[i, j] + gb[i, j] + gc[i, j])
    Ia = np.array([sum(ga[i, j] * m[i, j] for j in range(N)) for i in range(N)])
    return Ia


def probe_matrix(fun, n):
    return np.column_stack([fun(e) for e in np.eye(n)])


# ---------- analytic predictions ----------
S = ga + gb + gc
M_ba_pred = np.zeros((N, N))              # I_b = M_ba @ Va  (c grounded)
for i in range(N):
    for j in range(N):
        M_ba_pred[j, i] = ga[i, j] * gb[i, j] / S[i, j]   # divisive gating by gc!

M_bc_pred = np.zeros((N, K))              # c->b coupling (c driven)
for i in range(N):
    for j in range(N):
        M_bc_pred[j, i + j] = gb[i, j] * gc[i, j] / S[i, j]

# Floating c: per-junction star->delta, then each c-line contributes a rank-1 update
G_ac = ga * gc / S
G_bc = gb * gc / S
dM_pred = np.zeros((N, N))
ranks = []
for k in range(K):
    u = np.zeros(N)  # over b-index j
    v = np.zeros(N)  # over a-index i
    d = 0.0
    for j in range(max(0, k - N + 1), min(N, k + 1)):
        i = k - j
        u[j] = G_bc[i, j]
        v[i] = G_ac[i, j]
        d += G_ac[i, j] + G_bc[i, j]
    dM_pred += np.outer(u, v) / d
    ranks.append(np.linalg.matrix_rank(np.outer(u, v)))

# ---------- numerical checks ----------
M_ba = probe_matrix(lambda V: solve(V, "grounded"), N)
err1 = np.max(np.abs(M_ba - M_ba_pred))
print(f"[1] grounded-c MVM:  I_b = M_ba Va, M_ba[j,i] = ga*gb/(ga+gb+gc)   err={err1:.2e}")

Va = rng.standard_normal(N)
Vc = rng.standard_normal(K)
Ib_full = solve(Va, "driven", Vc)
Ib_sup = solve(Va, "driven", np.zeros(K)) + solve(np.zeros(N), "driven", Vc)
Ib_pred = M_ba_pred @ Va + M_bc_pred @ Vc
err2a = np.max(np.abs(Ib_full - Ib_sup))
err2b = np.max(np.abs(Ib_full - Ib_pred))
print(f"[2] driven-c one-shot: I_b = M_ba Va + M_bc Vc  superpos err={err2a:.2e}, pred err={err2b:.2e}")

M_ab = probe_matrix(solve_drive_b, N)
err3 = np.max(np.abs(M_ab - M_ba.T))
print(f"[3] reciprocity: drive b / sense a gives M_ba^T (free transpose)   err={err3:.2e}")

M_float = probe_matrix(lambda V: solve(V, "floating"), N)
err4 = np.max(np.abs(M_float - (M_ba_pred + dM_pred)))
print(f"[4] floating-c: M_eff = M_ba + sum_k u_k v_k^T / d_k (rank-1 per rail) err={err4:.2e}")
print(f"    per-rail update ranks: {ranks},  rank(dM_total) = {np.linalg.matrix_rank(dM_pred)}")

# gating curve: sweep gc at junction (2,2), watch effective weight M_ba[2,2]
gcs = np.linspace(0, 10, 200)
w = ga[2, 2] * gb[2, 2] / (ga[2, 2] + gb[2, 2] + gcs)
gc_saved = gc[2, 2]
test_pts = []
for g in [0.0, 1.0, 5.0, 10.0]:
    gc[2, 2] = g
    S222 = ga[2, 2] + gb[2, 2] + g
    Mt = probe_matrix(lambda V: solve(V, "grounded"), N)
    test_pts.append((g, Mt[2, 2]))
gc[2, 2] = gc_saved
err5 = max(abs(mv - ga[2, 2] * gb[2, 2] / (ga[2, 2] + gb[2, 2] + g)) for g, mv in test_pts)
print(f"[5] divisive gating: w_eff(2,2) = ga*gb/(ga+gb+gc), swept gc          err={err5:.2e}")

# ---------- figure ----------
fig, ax = plt.subplots(2, 2, figsize=(11, 9))
im0 = ax[0, 0].imshow(M_ba, cmap="viridis")
ax[0, 0].set_title("M_ba : a→b weights (c grounded)\n$w = g_a g_b/(g_a{+}g_b{+}g_c)$ — gated by $g_c$")
ax[0, 0].set_xlabel("a-line i"); ax[0, 0].set_ylabel("b-line j")
plt.colorbar(im0, ax=ax[0, 0], shrink=0.8)

im1 = ax[0, 1].imshow(M_bc_pred, cmap="viridis", aspect="auto")
ax[0, 1].set_title("M_bc : c→b coupling (c driven)\nsupport fixed on $k=i{+}j$ → Toeplitz/convolution structure")
ax[0, 1].set_xlabel("c-line k"); ax[0, 1].set_ylabel("b-line j")
plt.colorbar(im1, ax=ax[0, 1], shrink=0.8)

im2 = ax[1, 0].imshow(dM_pred, cmap="magma")
ax[1, 0].set_title("ΔM from floating c-rails\n$\\sum_k u_k v_k^T/d_k$ — one rank-1 update per rail")
ax[1, 0].set_xlabel("a-line i"); ax[1, 0].set_ylabel("b-line j")
plt.colorbar(im2, ax=ax[1, 0], shrink=0.8)

ax[1, 1].plot(gcs, w, lw=2)
gpts = [p[0] for p in test_pts]; wpts = [p[1] for p in test_pts]
ax[1, 1].plot(gpts, wpts, "o", ms=8, label="full nodal solve")
ax[1, 1].set_title("Third-terminal gating of one synapse")
ax[1, 1].set_xlabel("$g_c$ at junction (2,2)"); ax[1, 1].set_ylabel("effective weight $w_{22}$")
ax[1, 1].legend()

fig.suptitle("Tri-grid (triangular 3-family crossbar): verified operating modes", fontsize=13)
fig.tight_layout()
fig.savefig("tri_grid_modes.png", dpi=130)
print("saved tri_grid_modes.png")
