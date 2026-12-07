"""
Tri-grid (triangular / 3-wire-family) memristor array — circuit-level verification.

Geometry (matches Rachel's sketch):
  - a-lines (red)    : index i = 0..N-1, driven with input voltages x_i
  - b-lines (yellow) : index j = 0..N-1, grounded (readout) OR floating (hidden layer)
  - c-lines (green)  : index k = i + j = 0..2N-2, virtual ground, read currents
  A node (i,j) exists for all i,j; the green line through it is k = i+j.
  Each node carries up to three memristors: G_ab, G_ac, G_bc (a delta).

We solve the actual nodal (KCL) equations for the wire network and compare
against the closed-form predictions.
"""
import numpy as np

rng = np.random.default_rng(42)
N = 5
K = 2 * N - 1  # number of green lines for full anti-diagonal coverage


def solve_grid(G_ab, G_ac, G_bc, x, b_floating=False):
    """Full nodal analysis. Wires are ideal (each wire = one circuit node).
    Returns (u_b  = yellow-line voltages, I_b = currents into yellow lines
    if grounded, I_c = currents into green lines)."""
    if not b_floating:
        u = np.zeros(N)
    else:
        # KCL at each floating yellow line j: total current in = 0
        A = np.zeros((N, N))
        rhs = np.zeros(N)
        for j in range(N):
            for i in range(N):
                A[j, j] += G_ab[i, j] + G_bc[i, j]   # devices to a_i and to c_{i+j}
                rhs[j] += G_ab[i, j] * x[i]          # green side is at 0 V
        u = np.linalg.solve(A, rhs)

    I_b = np.zeros(N)
    I_c = np.zeros(K)
    for i in range(N):
        for j in range(N):
            k = i + j
            I_c[k] += G_ac[i, j] * x[i] + G_bc[i, j] * u[j]
            I_b[j] += G_ab[i, j] * (x[i] - u[j]) + G_bc[i, j] * (0 - u[j]) * 0
            # (when grounded, u=0 and I_b is just the MVM; bc device carries 0 A)
    return u, I_b, I_c


# ---------------------------------------------------------------------------
# DEMO 1 — one input, TWO simultaneous transforms (b and c both grounded)
# ---------------------------------------------------------------------------
print("=" * 70)
print("DEMO 1: drive red x, ground yellow & green -> two readouts at once")
print("=" * 70)
G_ab = rng.uniform(0.1, 1.0, (N, N))   # conductances in mS (positive;
G_ac = rng.uniform(0.1, 1.0, (N, N))   #  signed weights = differential pairs)
G_bc = rng.uniform(0.1, 1.0, (N, N))
x = rng.uniform(0.0, 0.5, N)           # input voltages (V)

u, I_b, I_c = solve_grid(G_ab, G_ac, G_bc, x, b_floating=False)
I_b_pred = G_ab.T @ x                                  # ordinary MVM
I_c_pred = np.zeros(K)
for i in range(N):
    for j in range(N):
        I_c_pred[i + j] += G_ac[i, j] * x[i]           # anti-diagonal transform
print("yellow currents  = classic MVM  :", np.allclose(I_b, I_b_pred))
print("green  currents  = anti-diag sum:", np.allclose(I_c, I_c_pred))

# ---------------------------------------------------------------------------
# DEMO 2 — native convolution: program G_ac[i,j] = h[j]
# ---------------------------------------------------------------------------
print()
print("=" * 70)
print("DEMO 2: program G_ac[i,j] = h[j]  ->  green reads out  h * x")
print("=" * 70)
h = rng.uniform(0.1, 1.0, N)
G_ac_conv = np.tile(h, (N, 1))         # every red line sees the same taps
_, _, I_c = solve_grid(G_ab, G_ac_conv, G_bc, x, b_floating=False)
conv = np.convolve(x, h)               # ground truth, length 2N-1
print("I_c           :", np.array2string(I_c, precision=4))
print("np.convolve   :", np.array2string(conv, precision=4))
print("match:", np.allclose(I_c, conv))

# ---------------------------------------------------------------------------
# DEMO 3 — yellow layer FLOATING: passive two-layer network with skip path
# ---------------------------------------------------------------------------
print()
print("=" * 70)
print("DEMO 3: float the yellow layer -> physics composes two matrices")
print("=" * 70)
u, _, I_c = solve_grid(G_ab, G_ac, G_bc, x, b_floating=True)

# Closed-form prediction:
#   u_j  = [ (G_ab^T x)_j ] / D_j ,  D_j = sum_i (G_ab[i,j] + G_bc[i,j])
#   I_c  = P_ac x  +  S u
# where P_ac[k,i] = G_ac[i, k-i]  (skip path, anti-diagonal placement)
#       S[k,j]    = G_bc[k-j, j]  (second-layer weights)
D = G_ab.sum(axis=0) + G_bc.sum(axis=0)
u_pred = (G_ab.T @ x) / D
P_ac = np.zeros((K, N))
S = np.zeros((K, N))
for i in range(N):
    for j in range(N):
        P_ac[i + j, i] += G_ac[i, j]
        S[i + j, j] += G_bc[i, j]
I_c_pred = P_ac @ x + S @ (np.diag(1.0 / D) @ (G_ab.T @ x))
print("hidden voltages match closed form :", np.allclose(u, u_pred))
print("I_c = [skip + S D^-1 G_ab^T] x    :", np.allclose(I_c, I_c_pred))
print()
print("  -> one physical relaxation computes  A x + S D^{-1} B x")
print("     i.e. a residual two-layer linear network, no interstage ADC/DAC.")

# ---------------------------------------------------------------------------
# DEMO 4 — three projections of one stored image (Radon flavour)
# ---------------------------------------------------------------------------
print()
print("=" * 70)
print("DEMO 4: unit drive on red, read yellow & green -> row sums AND")
print("        anti-diagonal sums of the stored conductance 'image'")
print("=" * 70)
ones = np.ones(N)
_, I_b, I_c = solve_grid(G_ab, G_ac, G_bc, ones, b_floating=False)
print("yellow = column sums of G_ab :", np.allclose(I_b, G_ab.sum(axis=0)))
print("green  = anti-diag sums G_ac :", np.allclose(
    I_c, np.array([sum(G_ac[i, k - i] for i in range(N) if 0 <= k - i < N)
                   for k in range(K)])))
