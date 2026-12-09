"""
Tri-grid (three-layer triangular) memristor array: numerical analysis.

Geometry
--------
Three wire families a_i, b_j, c_k (i,j,k = 0..N-1) at 60 degrees, equal pitch.
Node coordinates: crossing (a_i, b_j) lies on line c_k iff i + j + k = M (const).
Equivalently: the c-lines are the anti-diagonals of the (i,j) crossbar.

Part 1: LINEAR devices (two-terminal conductances at pairwise crossings).
        Full nodal analysis with finite transimpedance (TIA) input resistance
        on the b-lines, including parasitic a-c devices. Claim to verify:
        the tri-grid computes the block MVM   I_b = G_ab^T V_a + G_cb^T V_c
        (superposition => nothing beyond linear maps), with error set by R_tia.

Part 2: THREE-TERMINAL devices at the triple junctions (c-line gates the a-b
        conductance, ECRAM/floating-gate style):
            I(i,j) = g_ij * (1 + alpha * Vc_k) * Va_i,   k = M - i - j
        Differential read (two reads: z and -z on the c-lines) isolates the
        bilinear term. Claim to verify: with uniform g the output b-currents
        are the CONVOLUTION (x * z), hard-wired by the i+j+k=M geometry.
"""
import numpy as np

rng = np.random.default_rng(7)
np.set_printoptions(precision=4, suppress=True)

# ----------------------------------------------------------------------
# Part 1: linear tri-grid = block matrix-vector multiply (and nothing more)
# ----------------------------------------------------------------------
N = 5
G_ab = rng.uniform(10e-6, 100e-6, (N, N))   # device conductances a_i -> b_j
G_cb = rng.uniform(10e-6, 100e-6, (N, N))   # device conductances c_k -> b_j
G_ac = rng.uniform(10e-6, 100e-6, (N, N))   # parasitic a-c devices (load only)

V_a = rng.uniform(-0.2, 0.2, N)             # input vector x
V_c = rng.uniform(-0.2, 0.2, N)             # second input vector z

ideal = G_ab.T @ V_a + G_cb.T @ V_c         # target: y = A^T x + C^T z

print("=" * 68)
print("Part 1: linear tri-grid, full nodal analysis (b-lines on TIAs)")
print("=" * 68)
for R_tia in [0.0, 1.0, 10.0, 100.0]:
    # Unknowns: b-line voltages. KCL at each b_j:
    #   sum_i G_ab[i,j] (Va_i - Vb_j) + sum_k G_cb[k,j] (Vc_k - Vb_j) = Vb_j / R_tia
    # a-c devices connect two driven lines -> load the drivers only.
    D = np.diag(G_ab.sum(axis=0) + G_cb.sum(axis=0))
    rhs = G_ab.T @ V_a + G_cb.T @ V_c
    if R_tia == 0.0:
        V_b = np.zeros(N)
        I_b = rhs                                   # exact virtual ground
    else:
        V_b = np.linalg.solve(D + np.eye(N) / R_tia, rhs)
        I_b = V_b / R_tia
    err = np.linalg.norm(I_b - ideal) / np.linalg.norm(ideal)
    print(f"  R_tia = {R_tia:6.1f} ohm   rel. error vs block-MVM = {err:.2e}")

print("\n  -> Linear devices: output is exactly I_b = G_ab^T Va + G_cb^T Vc.")
print("     Superposition holds; no computation beyond a (block) linear map.")

# Sanity check: a 2N-input ordinary crossbar reproduces it identically
G_flat = np.vstack([G_ab, G_cb])                     # (2N, N)
assert np.allclose(G_flat.T @ np.concatenate([V_a, V_c]), ideal)
print("     Equivalent 2N x N two-layer crossbar check: PASS")

# ----------------------------------------------------------------------
# Part 2: three-terminal junctions -> geometry-hard-wired convolution
# ----------------------------------------------------------------------
print("\n" + "=" * 68)
print("Part 2: gated (3-terminal) junctions at triple points, i+j+k = M")
print("=" * 68)
M = N - 1                     # triple-point constant; k = M - i - j, wrap for demo
alpha = 0.5                   # gate transconductance coefficient (1/V)
g0 = 50e-6
g = np.full((N, N), g0)       # uniform weights -> pure convolution

x = rng.uniform(-0.2, 0.2, N)             # drive on a-lines
z = rng.uniform(-0.2, 0.2, N)             # drive on c-line gates

def read(xv, zv):
    """b-line currents with gated junction model I = g_ij (1 + a*Vc_k) Va_i."""
    I = np.zeros(N)
    for i in range(N):
        for j in range(N):
            k = M - i - j
            if 0 <= k < N:                 # device exists only at triple points
                I[j] += g[i, j] * (1.0 + alpha * zv[k]) * xv[i]
    return I

# Differential read removes the ungated (linear) term:
I_diff = 0.5 * (read(x, z) - read(x, -z)) / (alpha * g0)

# Ideal convolution restricted to the same index support:
conv_full = np.convolve(x, z)              # length 2N-1, index m = i + k
ideal_conv = np.array([conv_full[M - j] if 0 <= M - j < 2 * N - 1 else 0.0
                       for j in range(N)])

print("  b-line output (differential read):", I_diff)
print("  np.convolve(x, z)[M - j]        :", ideal_conv)
print(f"  max abs deviation: {np.max(np.abs(I_diff - ideal_conv)):.2e}")
assert np.allclose(I_diff, ideal_conv)
print("\n  -> With multiplicative triple junctions the tri-grid computes")
print("     y_j = sum_{i+k = M-j} g * x_i * z_k   == convolution, by GEOMETRY.")

# Non-uniform g: weighted bilinear form y_j = sum_i g_ij x_i z_{M-i-j}
g = rng.uniform(10e-6, 100e-6, (N, N))
I2 = 0.5 * (read(x, z) - read(x, -z)) / alpha
ref = np.array([sum(g[i, j] * x[i] * z[M - i - j]
                    for i in range(N) if 0 <= M - i - j < N) for j in range(N)])
assert np.allclose(I2, ref)
print("     Non-uniform g: programmable *windowed* convolution kernel: PASS")
