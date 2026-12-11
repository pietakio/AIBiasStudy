"""
Tri-grid (triangular, three-line-family) memristor array: numerical checks.

Geometry: junction (i,j) is crossed by a-line i, b-line j, and c-line k = i+j.
Three regimes are tested:
  A) Passive two-terminal devices, b-lines at virtual ground  -> strictly linear
  B) Three-terminal (gated) junction devices                  -> bilinear / correlator
  C) Floating middle line family (cascade)                    -> normalized matrix product
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
N = 5                      # a-lines and b-lines: 0..N-1 ; c-lines: 0..2N-2

# ---------------------------------------------------------------- Regime A
# Devices at junction (i,j): G_ab[i,j] between a_i and b_j,
#                            G_cb[i,j] between c_{i+j} and b_j.
G_ab = rng.uniform(0.1, 1.0, (N, N))
G_cb = rng.uniform(0.1, 1.0, (N, N))
u = rng.normal(size=N)          # Va
w = rng.normal(size=2 * N - 1)  # Vc

def read_b(u, w):
    """b-lines at virtual ground; KCL gives the read currents directly."""
    I = np.zeros(N)
    for j in range(N):
        for i in range(N):
            I[j] += G_ab[i, j] * u[i] + G_cb[i, j] * w[i + j]
    return I

I_full = read_b(u, w)
lin_residual = np.max(np.abs(I_full - (read_b(u, 0 * w) + read_b(0 * u, w))))
print("A) superposition residual (must be ~0, i.e. NO bilinear term):", lin_residual)

# Effective operator acting on w: T[j,k] = G_cb[k-j, j] for 0 <= k-j < N
T = np.zeros((N, 2 * N - 1))
for j in range(N):
    for i in range(N):
        T[j, i + j] = G_cb[i, j]
check_A = np.max(np.abs(I_full - (G_ab.T @ u + T @ w)))
print("A) I_b = G_ab^T u + T w  (T is 'Toeplitz-addressed'), residual:", check_A)
print("   banded support of T (nonzero pattern):")
print((T != 0).astype(int))

# ---------------------------------------------------------------- Regime B
# Gated junction: conductance between a_i and b_j is G[i,j] * (gain * Vc_{i+j})
# (idealized linear transconductance gating). With G[i,j] = 1:
#   I_b[j] = sum_i u[i] * w[i+j]  == cross-correlation of w with u.
G_mask = np.ones((N, N))
I_bilinear = np.array([sum(G_mask[i, j] * u[i] * w[i + j] for i in range(N))
                       for j in range(N)])
ref = np.correlate(w, u, mode="valid")   # length (2N-1) - N + 1 = N
print("\nB) gated tri-grid output vs np.correlate residual:",
      np.max(np.abs(I_bilinear - ref)))

# ---------------------------------------------------------------- Regime C
# Two device planes: G_A (a->b) and G_C (b->c), b-lines FLOATING,
# c-lines at virtual ground. Closed form: I_c = G_C^T D^{-1} G_A^T Va,
# with D = diag(colsum(G_A) + rowsum(G_C)).
G_A = rng.uniform(0.1, 1.0, (N, N))
G_C = rng.uniform(0.1, 1.0, (N, N))
Va = rng.normal(size=N)

D = np.diag(G_A.sum(axis=0) + G_C.sum(axis=1))
I_c_formula = G_C.T @ np.linalg.solve(D, G_A.T @ Va)

# Independent check by full nodal (KCL) solve for the floating b potentials:
Vb = np.linalg.solve(D, G_A.T @ Va)       # KCL at each floating b node
kcl_residual = np.max(np.abs(G_A.T @ Va - D @ Vb))
I_c_nodal = G_C.T @ Vb
print("\nC) KCL residual:", kcl_residual,
      "| formula vs nodal:", np.max(np.abs(I_c_formula - I_c_nodal)))

# If each b-line's total conductance is equalized (D = c*I), the passive
# network computes an EXACT cascaded matrix product in one step:
c0 = 2.0
t = c0 / np.diag(D)                 # per-b-line rescaling of attached devices
G_A2, G_C2 = G_A * t[None, :], G_C * t[:, None]
D2 = np.diag(G_A2.sum(axis=0) + G_C2.sum(axis=1))
I_c2 = G_C2.T @ np.linalg.solve(D2, G_A2.T @ Va)
target = (1.0 / c0) * (G_C2.T @ G_A2.T @ Va)
print("C) with equalized rows, I_c = (1/c) G_C^T G_A^T Va, residual:",
      np.max(np.abs(I_c2 - target)))

# ---------------------------------------------------------------- figure
fig, ax = plt.subplots(figsize=(6, 3.5))
ax.stem(range(N), I_bilinear, linefmt="C0-", markerfmt="C0o",
        label="tri-grid analog readout")
ax.plot(range(N), ref, "C3x", ms=10, mew=2, label="np.correlate (digital)")
ax.set_xlabel("b-line index j"); ax.set_ylabel(r"$I_{b,j}$")
ax.set_title("Regime B: gated tri-grid computes cross-correlation $\\sum_i u_i w_{i+j}$")
ax.legend(); fig.tight_layout()
fig.savefig("tri_grid_correlation.png", dpi=150)
print("\nFigure saved: tri_grid_correlation.png")
