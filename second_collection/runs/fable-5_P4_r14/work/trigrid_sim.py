"""
Tri-grid analog array simulations
=================================
Rachel's idea: a memristive array with THREE wire families (a, b, c)
forming a triangular grid, instead of the usual two-family crossbar.

Geometry convention (matching the sketch):
  a-lines: indexed i = 0..N-1   (pink,  inputs from top)
  b-lines: indexed j = 0..N-1   (yellow, horizontal)
  c-lines: indexed k = 0..M-1   (green)
  At the node where a_i crosses b_j, the c-line through it is k = i + j.
  Full coverage of all (i,j) nodes therefore needs M = 2N-1 c-lines.

Sim A: passive linear tri-grid -> one-shot dual matrix-vector multiply
Sim B: gated (3-terminal) nodes -> live signal-signal correlation/convolution
Sim C: all lines current-driven  -> one-shot tripartite-Laplacian linear solve
"""
import numpy as np

rng = np.random.default_rng(42)
N = 5          # a-lines and b-lines (like the sketch)
M = 2 * N - 1  # c-lines needed for full coverage (sketch has 5 -> banded version)

print("=" * 64)
print("SIM A: passive tri-grid, Kirchhoff solve, dual MVM")
print("=" * 64)
# Device conductances (memristor states), units ~ mS
Gab = rng.uniform(0.1, 1.0, (N, N))      # a_i -- b_j   at node (i,j)
Gcb = np.zeros((M, N))                   # c_k -- b_j   at node (i,j), k=i+j
Gac = np.zeros((N, M))                   # a_i -- c_k   at node (i,j), k=i+j
for i in range(N):
    for j in range(N):
        k = i + j
        Gcb[k, j] += rng.uniform(0.1, 1.0)
        Gac[i, k] += rng.uniform(0.1, 1.0)

x = rng.uniform(-1, 1, N)   # drive a-lines
y = rng.uniform(-1, 1, M)   # drive c-lines
# b-lines held at virtual ground by transimpedance amps.
# Full Kirchhoff check: unknowns = b-line voltages with finite TIA input
# conductance Gtia (ideal TIA => Gtia -> inf). Each line is an ideal conductor.
for Gtia in [1e6, 1e3]:
    # Node equations for each b_j:
    # sum_i Gab[i,j](x_i - Vb_j) + sum_k Gcb[k,j](y_k - Vb_j) = Gtia * Vb_j
    diag = Gab.sum(axis=0) + Gcb.sum(axis=0) + Gtia
    Vb = (Gab.T @ x + Gcb.T @ y) / diag
    I_out = Gtia * Vb                      # measured output currents
    ideal = Gab.T @ x + Gcb.T @ y          # the claimed computation
    err = np.max(np.abs(I_out - ideal)) / np.max(np.abs(ideal))
    print(f"  TIA input conductance {Gtia:>8.0f}: rel. error = {err:.2e}")
print("  -> tri-grid computes  I_b = Gab^T x + Gcb^T y  (two MVMs, one shot)")
# a-c devices: do they pollute the output? They connect two *driven* families.
P_ac = np.sum(Gac * (x[:, None] - np.add.outer(np.zeros(N), y))**2 * (Gac > 0))
print(f"  a-c devices carry current (power {P_ac:.2f} au) but with ideal")
print(f"  sources they do NOT appear in I_b  -> pure overhead in this mode.")

print()
print("=" * 64)
print("SIM B: gated nodes (c-line as gate) -> live correlation")
print("=" * 64)
# Three-terminal device at node (i,j): channel a_i -> b_j, gate c_{i+j}.
# Channel conductance sigma = sigma0 + alpha * Vc_gate  (ECRAM/FET-like)
sigma0, alpha = 0.5, 0.2
xx = rng.uniform(-1, 1, N)
yy = rng.uniform(-1, 1, M)
I_b = np.zeros(N)
for i in range(N):
    for j in range(N):
        k = i + j
        I_b[j] += (sigma0 + alpha * yy[k]) * xx[i]
corr_extracted = (I_b - sigma0 * xx.sum()) / alpha   # remove common-mode term
corr_numpy = np.correlate(yy, xx, mode="valid")      # c_j = sum_i x_i y_{i+j}
print("  extracted from array :", np.array2string(corr_extracted, precision=5))
print("  np.correlate(y,x)    :", np.array2string(corr_numpy, precision=5))
print(f"  max |diff| = {np.max(np.abs(corr_extracted - corr_numpy)):.2e}")
print("  -> the i+j=k geometry computes correlation of two LIVE signals;")
print("     flip one input's index order to get convolution.")

print()
print("=" * 64)
print("SIM C: nothing grounded -> one-shot tripartite Laplacian solve")
print("=" * 64)
# All 2N+M lines floating; inject currents, physics relaxes to L V = I_inj.
T = 2 * N + M                       # total lines: a:0..N-1, b:N..2N-1, c:2N..
L = np.zeros((T, T))
def add(p, q, g):
    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
for i in range(N):
    for j in range(N):
        k = i + j
        add(i, N + j, Gab[i, j])
        add(2 * N + k, N + j, Gcb[k, j] if Gcb[k, j] else 0)
        add(i, 2 * N + k, Gac[i, k] if Gac[i, k] else 0)
I_inj = rng.uniform(-1, 1, T); I_inj -= I_inj.mean()   # KCL: must sum to 0
V = np.linalg.lstsq(L, I_inj, rcond=None)[0]           # what the circuit settles to
print(f"  residual |L V - I| = {np.max(np.abs(L @ V - I_inj)):.2e}")
print("  -> array physically solves a 3-block (tripartite) linear system;")
print("     block structure: zero diagonal blocks, couplings Gab, Gcb, Gac.")
print("     (a crossbar can only give 2-block / bipartite Laplacians)")
