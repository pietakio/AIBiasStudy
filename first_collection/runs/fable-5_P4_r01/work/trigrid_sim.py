"""
Tri-grid (three wire families a, b, c) resistive network simulation.
Verifies, by brute-force Kirchhoff solution, what the network computes in
several operating modes. Rachel's triangular-grid idea, 2026-12-01.

Model: each wire is an ideal node (wire resistance ignored for now).
Devices: conductance Gab[i,j] between a_i and b_j, etc.
"""
import numpy as np

rng = np.random.default_rng(42)

def build_laplacian(Gab, Gac, Gbc):
    """Full network Laplacian over nodes [a(0..Na), b, c]."""
    Na, Nb = Gab.shape
    _, Nc = Gac.shape
    L = np.zeros((Na + Nb + Nc, Na + Nb + Nc))
    A = np.zeros_like(L)
    A[:Na, Na:Na+Nb] = Gab
    A[:Na, Na+Nb:]   = Gac
    A[Na:Na+Nb, Na+Nb:] = Gbc
    A = A + A.T
    L = np.diag(A.sum(axis=1)) - A
    return L

def solve_currents(L, Na, Nb, Nc, Va, float_c=False):
    """Drive a-lines with voltages Va. b-lines at virtual ground.
    c-lines either at virtual ground or floating (zero injected current).
    Returns currents flowing INTO the measurement amps at b (and c if grounded)."""
    N = Na + Nb + Nc
    ia = slice(0, Na); ib = slice(Na, Na+Nb); ic = slice(Na+Nb, N)
    V = np.zeros(N)
    V[ia] = Va
    if not float_c:
        # all of b,c clamped to 0; currents into them = -L[b,:] @ V etc.
        I = L @ V
        return -I[ib], -I[ic], V[ic]
    else:
        # c floats: solve L[c,c] Vc + L[c,a] Va = 0
        Vc = np.linalg.solve(L[ic, ic], -L[ic, ia] @ Va)
        V[ic] = Vc
        I = L @ V
        return -I[ib], None, Vc

# ---------------- setup ----------------
Na, Nb, Nc = 6, 6, 6
Gab = rng.uniform(0.1, 1.0, (Na, Nb))   # conductances in mS, say
Gac = rng.uniform(0.1, 1.0, (Na, Nc))
Gbc = rng.uniform(0.1, 1.0, (Nb, Nc))
Va  = rng.uniform(-1, 1, Na)            # input vector (volts)

L = build_laplacian(Gab, Gac, Gbc)

print("=" * 64)
print("MODE 1: drive a, ground b AND c  ->  two MVMs simultaneously")
print("=" * 64)
Ib, Ic, _ = solve_currents(L, Na, Nb, Nc, Va, float_c=False)
err_b = np.max(np.abs(Ib - Gab.T @ Va))
err_c = np.max(np.abs(Ic - Gac.T @ Va))
print(f"  I_b vs Gab^T v : max err = {err_b:.3e}")
print(f"  I_c vs Gac^T v : max err = {err_c:.3e}")
print("  -> one input broadcast, two different matrices, one shot.")

print()
print("=" * 64)
print("MODE 2: drive a, ground b, FLOAT c  ->  Schur complement")
print("=" * 64)
Ib_f, _, Vc = solve_currents(L, Na, Nb, Nc, Va, float_c=True)
Dc = np.diag(Gac.sum(axis=0) + Gbc.sum(axis=0))
M_pred = Gab.T + Gbc @ np.linalg.inv(Dc) @ Gac.T
err = np.max(np.abs(Ib_f - M_pred @ Va))
print(f"  I_b vs (Gab^T + Gbc Dc^-1 Gac^T) v : max err = {err:.3e}")
print("  -> passive two-stage transform with divisive normalization.")

print()
print("=" * 64)
print("MODE 3: 'hardware low-rank' - kill Gab (off-state), few c lines")
print("=" * 64)
# N x N effective matrix built from two skinny factors through r floating c-lines
N_big, r = 16, 3
W1 = rng.uniform(0.1, 1.0, (N_big, r))     # a-to-c devices
W2 = rng.uniform(0.1, 1.0, (N_big, r))     # b-to-c devices
G_off = 1e-6                               # a-b devices in deep off state
Gab0 = np.full((N_big, N_big), G_off)
L2 = build_laplacian(Gab0, W1, W2)
x = rng.uniform(-1, 1, N_big)
Ib2, _, _ = solve_currents(L2, N_big, N_big, r, x, float_c=True)
Dc2 = np.diag(W1.sum(axis=0) + W2.sum(axis=0))
M_eff = W2 @ np.linalg.inv(Dc2) @ W1.T
err2 = np.max(np.abs(Ib2 - M_eff @ x)) / np.max(np.abs(M_eff @ x))
s = np.linalg.svd(M_eff, compute_uv=False)
print(f"  effective {N_big}x{N_big} matrix from only 2*{N_big}*{r}={2*N_big*r} active devices")
print(f"  relative err vs factored prediction: {err2:.3e}")
print(f"  singular values of M_eff: {np.round(s, 4)}")
print(f"  numerical rank: {np.sum(s > 1e-10 * s[0])}  (<= r = {r})")

print()
print("=" * 64)
print("MODE 4: triangular-geometry readout = convolution structure")
print("=" * 64)
# Concurrent geometry: a_i and c_k cross at node column j = k - i.
# Program the a-c devices with a shared kernel w depending only on j = k - i:
# then I_c = w * v  (discrete convolution) read directly on the c ports.
Nn = 8
w = rng.uniform(0.1, 1.0, Nn)                       # kernel on relative index
GacT = np.zeros((Nn, 2 * Nn - 1))                    # c has 2N-1 lines k=i+j
for i in range(Nn):
    for j in range(Nn):
        GacT[i, i + j] = w[j]
Gab4 = np.full((Nn, Nn), 1e-12)                      # a-b off
Gbc4 = np.full((Nn, 2 * Nn - 1), 1e-12)              # b-c off
L4 = build_laplacian(Gab4, GacT, Gbc4)
v = rng.uniform(-1, 1, Nn)
_, Ic4, _ = solve_currents(L4, Nn, Nn, 2 * Nn - 1, v, float_c=False)
conv = np.convolve(v, w)
print(f"  I_c vs numpy.convolve(v, w): max err = {np.max(np.abs(Ic4 - conv)):.3e}")
print("  -> diagonal (i+j=k) wiring makes the c-ports read out a convolution.")
