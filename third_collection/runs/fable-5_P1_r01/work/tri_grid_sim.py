"""
Tri-grid (triangular) memristor crossbar simulation.

Geometry: nodes (i,j), i,j = 0..N-1 (rhombus region, like the drawing).
Three wire families:
  a_i : one family of parallel lines (indexed by i), N lines
  b_j : second family (indexed by j), N lines
  c_k : third family along the anti-diagonals, k = i + j, so 2N-1 lines

At each triple junction (i,j,k=i+j) we can place up to three memristors:
  g_ab[i,j]  between a_i and b_j
  g_ca[k,i]  between c_k and a_i   (exists only where line c_k meets a_i)
  g_cb[k,j]  between c_k and b_j

We solve the full Kirchhoff problem with a generic graph Laplacian and
compare against closed-form predictions for three operating modes:

  MODE 1: c lines grounded      ->  I_b = G_ba V_a                (plain MVM)
  MODE 2: c lines driven        ->  I_b = G_ba V_a + G_bc V_c     (fused dual MVM)
  MODE 3: c lines FLOATING      ->  I_b = (G_ba + G_bc D^-1 G_ca) V_a
                                     (Schur complement / passive 2-layer product)
b lines are always held at virtual ground (read currents there).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5
Nc = 2 * N - 1  # 9 anti-diagonal lines needed to hit every junction

# ---- device conductances (memristor states), with planar support masks ----
G_ab = rng.uniform(0.1, 1.0, (N, N))          # full: every a_i crosses every b_j

mask_ca = np.zeros((Nc, N), dtype=bool)        # c_k meets a_i iff 0 <= k-i <= N-1
mask_cb = np.zeros((Nc, N), dtype=bool)
for k in range(Nc):
    for i in range(N):
        if 0 <= k - i <= N - 1:
            mask_ca[k, i] = True
            mask_cb[k, i] = True               # same band structure for b

G_ca = rng.uniform(0.1, 1.0, (Nc, N)) * mask_ca
G_cb = rng.uniform(0.1, 1.0, (Nc, N)) * mask_cb

# ---- build full Laplacian over all terminals: a(0..4) b(5..9) c(10..18) ----
Nt = N + N + Nc
def idx_a(i): return i
def idx_b(j): return N + j
def idx_c(k): return 2 * N + k

L = np.zeros((Nt, Nt))
def add(u, v, g):
    L[u, u] += g; L[v, v] += g; L[u, v] -= g; L[v, u] -= g

for i in range(N):
    for j in range(N):
        add(idx_a(i), idx_b(j), G_ab[i, j])
for k in range(Nc):
    for i in range(N):
        if G_ca[k, i] > 0: add(idx_c(k), idx_a(i), G_ca[k, i])
        if G_cb[k, i] > 0: add(idx_c(k), idx_b(i), G_cb[k, i])

V_a = rng.uniform(-1, 1, N)

A = idx_a(np.arange(N)); B = idx_b(np.arange(N)); C = idx_c(np.arange(Nc))

def solve_currents_at_b(V_a, V_c=None):
    """Full Kirchhoff solve. V_c=None means c floats (KCL solved there)."""
    V = np.zeros(Nt)
    V[A] = V_a
    if V_c is None:
        known = np.concatenate([A, B])
        Vk = np.concatenate([V_a, np.zeros(N)])
        Vc = np.linalg.solve(L[np.ix_(C, C)], -L[np.ix_(C, known)] @ Vk)
        V[C] = Vc
    else:
        V[C] = V_c
    I = L @ V                       # externally injected current at each node
    return -I[B], V[C]              # current flowing INTO the virtual-ground TIAs

# ================= MODE 1: c grounded -> plain MVM =================
I1, _ = solve_currents_at_b(V_a, V_c=np.zeros(Nc))
I1_pred = G_ab.T @ V_a
print("MODE 1 (c grounded):   max |error| =", np.max(np.abs(I1 - I1_pred)))

# ================= MODE 2: c driven -> fused y = A x + B u =========
V_c_drive = rng.uniform(-1, 1, Nc)
I2, _ = solve_currents_at_b(V_a, V_c=V_c_drive)
I2_pred = G_ab.T @ V_a + G_cb.T @ V_c_drive
print("MODE 2 (c driven):     max |error| =", np.max(np.abs(I2 - I2_pred)))

# ================= MODE 3: c floating -> Schur complement ==========
I3, V_c_float = solve_currents_at_b(V_a, V_c=None)
D = np.diag(G_ca.sum(axis=1) + G_cb.sum(axis=1))
M_schur = G_ab.T + G_cb.T @ np.linalg.inv(D) @ G_ca
I3_pred = M_schur @ V_a
print("MODE 3 (c floating):   max |error| =", np.max(np.abs(I3 - I3_pred)))
print("  floating c voltages are weighted averages (harmonic):",
      np.allclose(V_c_float, np.linalg.inv(D) @ G_ca @ V_a))

# ---- low-rank demo: only r=2 lines in third family (non-planar stack) ----
r = 2
G_ca_r = rng.uniform(0.1, 1.0, (r, N))
G_cb_r = rng.uniform(0.1, 1.0, (r, N))
D_r = np.diag(G_ca_r.sum(1) + G_cb_r.sum(1))
M_r = G_ab.T + G_cb_r.T @ np.linalg.inv(D_r) @ G_ca_r
print(f"\nLow-rank mode: rank of (M_eff - G_ba) with r={r} floating lines:",
      np.linalg.matrix_rank(M_r - G_ab.T))

# =========================== figure ===========================
fig, axs = plt.subplots(1, 3, figsize=(13, 4))
vmax = max(np.abs(G_ab.T).max(), np.abs(M_schur).max())
for ax, Mx, title in [
    (axs[0], G_ab.T, "Mode 1: $M_{eff} = G_{ba}$\n(c grounded — plain MVM)"),
    (axs[1], M_schur, "Mode 3: $M_{eff} = G_{ba} + G_{bc}D^{-1}G_{ca}$\n(c floating — Schur complement)"),
    (axs[2], M_schur - G_ab.T, "Difference: the 'free' second layer\n$G_{bc}D^{-1}G_{ca}$ (matrix product!)"),
]:
    im = ax.imshow(Mx, cmap="viridis", vmin=0, vmax=vmax)
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("input a-line"); ax.set_ylabel("output b-line")
    plt.colorbar(im, ax=ax, fraction=0.046)
fig.suptitle("Tri-grid crossbar: the boundary condition on the third wire family selects the computation",
             fontsize=11)
fig.tight_layout()
fig.savefig("tri_grid_modes.png", dpi=140)
print("\nsaved tri_grid_modes.png")
