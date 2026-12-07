"""
Tri-grid memristor fabric simulation
------------------------------------
Three wire families A (inputs), B (outputs, virtual ground), C (floating).
Memristors at pairwise crossings:
    G_ab[i,j] : between a_i and b_j   (set to ~off / HRS here)
    G_bc[j,k] : between b_j and c_k   (programmed with target matrix P)
    G_ca[k,i] : between c_k and a_i   (programmed with target matrix Q, row-scaled)

Claim: with C floating, the measured A->B transfer matrix is
    M = G_ab^T + G_bc @ inv(D_c) @ G_ca
where D_c[k] = sum of all conductances attached to wire c_k.
With row-scaling s_k on Q chosen so that s_k/(s_k*r_k + c_k) = t (const),
    M ≈ t * (P @ Q)   -- an exact matrix-matrix product, one passive step.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N = 5  # 5 wires per family, like the sketch

# --- target matrices to multiply (nonnegative = programmable as conductances, in mS) ---
P = rng.uniform(0.1, 1.0, (N, N))   # programmed into G_bc
Q = rng.uniform(0.1, 1.0, (N, N))   # programmed into G_ca (after row scaling)

# --- calibration: choose row scales s_k so the current-divider is uniform ---
r = Q.sum(axis=1)          # row sums of Q  (conductance Q adds to wire c_k)
c = P.sum(axis=0)          # column sums of P (conductance P adds to wire c_k)
t = 0.5 / r.max()          # any t < 1/max(r_k) works
s = t * c / (1 - t * r)    # solves s_k/(s_k r_k + c_k) = t
G_ca = (s[:, None] * Q)    # programmed conductances C-A
G_bc = P.copy()            # programmed conductances B-C
G_ab = np.full((N, N), 1e-6)  # A-B devices parked in high-resistance (off) state

# ---------------- full brute-force circuit solve (no Schur shortcuts) ----------------
# Node ordering: [a_0..a_4, b_0..b_4, c_0..c_4]; build full 15x15 Laplacian.
L = np.zeros((3 * N, 3 * N))
def add_edge(L, m, n, g):
    L[m, m] += g; L[n, n] += g; L[m, n] -= g; L[n, m] -= g
for i in range(N):
    for j in range(N):
        add_edge(L, i, N + j, G_ab[i, j])          # a_i -- b_j
for j in range(N):
    for k in range(N):
        add_edge(L, N + j, 2 * N + k, G_bc[j, k])  # b_j -- c_k
for k in range(N):
    for i in range(N):
        add_edge(L, 2 * N + k, i, G_ca[k, i])      # c_k -- a_i

A_idx = np.arange(N); B_idx = np.arange(N, 2 * N); C_idx = np.arange(2 * N, 3 * N)

def measure_column(e):
    """Drive A with voltage vector e (volts), B at virtual ground, C floating.
    Solve KCL for the floating C nodes, return currents flowing into B."""
    V = np.zeros(3 * N)
    V[A_idx] = e
    # KCL at floating C nodes: L_CC V_c + L_CA V_a + L_CB V_b = 0
    L_CC = L[np.ix_(C_idx, C_idx)]
    rhs = -L[np.ix_(C_idx, A_idx)] @ V[A_idx]      # V_b = 0
    V[C_idx] = np.linalg.solve(L_CC, rhs)
    I_b = -(L[np.ix_(B_idx, A_idx)] @ V[A_idx] + L[np.ix_(B_idx, C_idx)] @ V[C_idx])
    return I_b  # current delivered into the virtual-ground outputs

# Extract measured transfer matrix column by column (unit voltage probes)
M_measured = np.column_stack([measure_column(np.eye(N)[:, i]) for i in range(N)])

# ---------------- analytic predictions ----------------
D_c = G_ca.sum(axis=1) + G_bc.sum(axis=0)             # total conductance on each c wire
M_schur = G_ab.T + G_bc @ np.diag(1.0 / D_c) @ G_ca   # Schur-complement formula
M_target = t * (P @ Q)                                # calibrated ideal product

err_schur = np.abs(M_measured - M_schur).max()
err_prod = np.abs(M_measured - M_target).max() / np.abs(M_target).max()

print(f"Schur formula vs brute-force circuit solve : max |err| = {err_schur:.3e}")
print(f"Measured M vs t*(P@Q) after calibration    : rel err   = {err_prod:.3e}")
print(f"(t = {t:.4f}; residual is only the parked G_ab = 1 uS off-state leakage)")

# Rotate the kaleidoscope: float B instead -> computes a *different* product on same fabric
L_BB = L[np.ix_(B_idx, B_idx)]
def measure_col_floatB(e):
    V = np.zeros(3 * N); V[A_idx] = e
    V[B_idx] = np.linalg.solve(L_BB, -L[np.ix_(B_idx, A_idx)] @ V[A_idx])
    return -(L[np.ix_(C_idx, A_idx)] @ V[A_idx] + L[np.ix_(C_idx, B_idx)] @ V[B_idx])
M2 = np.column_stack([measure_col_floatB(np.eye(N)[:, i]) for i in range(N)])
D_b = G_ab.sum(axis=0) + G_bc.sum(axis=1)
M2_pred = G_ca + G_bc.T @ np.diag(1.0 / D_b) @ G_ab.T
print(f"Float-B mode (same fabric, different product): max |err| = "
      f"{np.abs(M2 - M2_pred).max():.3e}")

# ---------------- figure ----------------
fig, axes = plt.subplots(1, 4, figsize=(14, 3.4))
panels = [(P, "P  (stored in B–C layer)"),
          (Q, "Q  (stored in C–A layer)"),
          (M_measured / t, "circuit output  M/t"),
          (P @ Q, "ideal product  P·Q")]
for ax, (mat, title) in zip(axes, panels):
    im = ax.imshow(mat, cmap="viridis")
    ax.set_title(title, fontsize=10)
    ax.set_xticks(range(N)); ax.set_yticks(range(N))
    fig.colorbar(im, ax=ax, fraction=0.046)
fig.suptitle("Tri-grid, floating-C mode: passive one-step analog matrix–matrix product",
             fontsize=12)
fig.tight_layout()
fig.savefig("trigrid_product.png", dpi=140)
print("saved trigrid_product.png")
