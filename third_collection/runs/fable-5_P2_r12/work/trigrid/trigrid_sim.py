"""
Tri-grid (triangular lattice) resistive network analysis.

Geometry: three line families a_i, b_j, c_k. Triple junctions occur where
i + j + k = M (trilinear coordinates on a triangular lattice).
With N lines per family and M = N - 1, the junction set is
  {(i,j,k) : i,j,k >= 0, i+j+k = N-1},  |junctions| = N(N+1)/2.

Device model at each junction: a conductance star (g_a, g_b, g_c) from an
internal node to the three lines. Lines are ideal wires (each line = one
electrical node). b-lines are held at virtual ground (transimpedance read),
a-lines driven with x, c-lines driven with y.

Experiments:
  E1: verify exact superposition  I_b = A x + C y  and extract A, C.
  E2: compare extracted A, C with star->delta prediction
        G_ab = g_a g_b / (g_a+g_b+g_c), etc.
  E3: show the support (sparsity pattern) of A forced by the finite geometry.
  E4: convolution demo with per-b-line device values (passive, programmed).
  E5: bilinear demo: ACTIVE 3-terminal device (triode-like transconductance
      gated by the b-line voltage) -> output on c = convolution of the two
      LIVE input vectors on a and b. Impossible for passive linear devices.
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5
M = N - 1
junctions = [(i, j, M - i - j) for i in range(N) for j in range(N) if M - i - j >= 0]
print(f"N = {N} lines/family, junctions with i+j+k={M}: {len(junctions)} (= N(N+1)/2 = {N*(N+1)//2})")

# random positive star conductances per junction (arb. units, ~ memristor G states)
g = {n: rng.uniform(0.1, 1.0, 3) for n in junctions}  # (g_a, g_b, g_c)

def solve_Ib(x, y):
    """Currents into the N virtually-grounded b-lines. Exact nodal solution:
    each star's internal node sees fixed line potentials, so it solves locally."""
    Ib = np.zeros(N)
    for (i, j, k) in junctions:
        ga, gb, gc = g[(i, j, k)]
        Vn = (ga * x[i] + gb * 0.0 + gc * y[k]) / (ga + gb + gc)
        Ib[j] += gb * (Vn - 0.0)
    return Ib

# ---- E1: superposition / extract effective A, C ----------------------------
A = np.column_stack([solve_Ib(e, np.zeros(N)) for e in np.eye(N)])   # I_b = A x (y=0)
C = np.column_stack([solve_Ib(np.zeros(N), e) for e in np.eye(N)])   # I_b = C y (x=0)

errs = []
for _ in range(200):
    x, y = rng.normal(size=N), rng.normal(size=N)
    errs.append(np.max(np.abs(solve_Ib(x, y) - (A @ x + C @ y))))
print(f"\nE1  max |I_b - (A x + C y)| over 200 random drives: {max(errs):.3e}  (superposition exact)")

# ---- E2: star -> delta prediction ------------------------------------------
A_pred, C_pred = np.zeros((N, N)), np.zeros((N, N))
for (i, j, k) in junctions:
    ga, gb, gc = g[(i, j, k)]
    s = ga + gb + gc
    A_pred[j, i] += ga * gb / s     # effective a_i -> b_j conductance
    C_pred[j, k] += gc * gb / s     # effective c_k -> b_j conductance
print(f"E2  ||A - A_pred||_max = {np.max(np.abs(A - A_pred)):.3e},  "
      f"||C - C_pred||_max = {np.max(np.abs(C - C_pred)):.3e}  (star-delta exact)")

# ---- E3: support pattern forced by geometry ---------------------------------
def pat(Mx):
    return "\n".join("  " + " ".join("#" if abs(v) > 1e-12 else "." for v in row) for row in Mx)
print("\nE3  support of A (rows j, cols i)  — entry exists iff i+j <= N-1:")
print(pat(A))
print("    => finite tri-grid realizes ANTI-TRIANGULAR-support matrices only;")
print("       a hexagonal region (longer b-lines, 2N-1 of them) is needed for full support.")

# ---- E4: passive convolution: device value set per b-line -------------------
# Drive a with x, hold b-lines at a bias (acting as 'kernel rails'), read I on c.
# Simplest passive variant: two-terminal device a->c at each junction with
# conductance h[j] set by which b-line the junction lies on (b used only to
# program/select). Then I_c[k] = sum_{i+j = M-k} h[j] x[i]  -> correlation.
h = np.array([0.9, 0.5, 0.2, 0.0, 0.0])   # kernel along b-index (len-3 kernel padded)
x = rng.normal(size=N)
Ic = np.zeros(N)
for (i, j, k) in junctions:
    Ic[k] += h[j] * x[i]                   # device G = h[j], c at virtual ground
ref = np.array([sum(h[j] * x[i] for i in range(N) for j in range(N)
                    if i + j == M - k) for k in range(N)])
conv_full = np.convolve(x, h[:3])          # x * h, length N+2
print("\nE4  passive Toeplitz mode: I_c[k] = sum_{i+j=M-k} h[j] x[i]")
print(f"    I_c                = {np.round(Ic, 4)}")
print(f"    reversed I_c       = {np.round(Ic[::-1], 4)}")
print(f"    np.convolve(x,h)[:N] = {np.round(conv_full[:N], 4)}   (match up to index reversal/truncation)")
print(f"    max err vs direct sum: {np.max(np.abs(Ic - ref)):.3e}")

# ---- E5: ACTIVE junction -> true bilinear computation ------------------------
# Triode-like 3-terminal device: I(a->c) = K * V_b * V_a  (gate on b-line).
# Then I_c[k] = K * sum_{i+j=M-k} V_b[j] * V_a[i]  == K * (x (*) w)[M-k]
# with BOTH vectors applied as live voltages — no programming step.
K = 1.0
xa = rng.normal(size=N)
wb = rng.normal(size=N)
Ic2 = np.zeros(N)
for (i, j, k) in junctions:
    Ic2[k] += K * wb[j] * xa[i]
conv = np.convolve(xa, wb)                 # length 2N-1; tri-grid sees i+j <= M part
print("\nE5  active (gated) junctions: I_c[M-m] = K * conv(x_a, w_b)[m] for m = 0..M")
print(f"    I_c reversed       = {np.round(Ic2[::-1], 4)}")
print(f"    np.convolve(xa,wb)[:N] = {np.round(conv[:N], 4)}")
print(f"    max err: {np.max(np.abs(Ic2[::-1] - conv[:N])):.3e}")
print("    => live vector-vector convolution/outer-product-diagonal-sums in one shot;")
print("       a passive 2-family crossbar cannot do this without programming w first.")
