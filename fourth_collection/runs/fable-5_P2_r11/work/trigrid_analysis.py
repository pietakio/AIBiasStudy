"""
Analysis of a three-wire-family ("tri-grid") resistive network.

Two electrical readings of the sketch:

  Reading 1 (DELTA / tripartite): the three wire families a, b, c cross
  pairwise at distinct points; a two-terminal memristor sits at each
  pairwise crossing.  Coupling matrices: Gab (n x n), Gbc, Gac.

  Reading 2 (WYE / triple-point): at the triple-concurrency points of a
  triangular grid -- lines (a_i, b_j, c_k) are concurrent iff i+j+k = N-1
  -- a floating internal node connects to all three wires through three
  conductances (Ga, Gb, Gc).  The internal node voltage is not driven.

Claims verified below:
  C1. Delta, drive a and c, hold b at virtual ground:
        I_b = Gab^T Va + Gbc Vc        (fused multiply-add, one shot)
  C2. Delta, drive a only, hold b and c at virtual ground:
        I_b = Gab^T Va  and  I_c = Gac^T Va  simultaneously (broadcast)
  C3. Wye: closed-form effective weight from wire a_i to wire c_k through
      node (i,j,k):  w_eff = Ga*Gc / (Ga+Gb+Gc)   (ratio of stored values)
  C4. Wye with per-diagonal programming: the geometric constraint
      i+j+k = N-1 hardwires a CONVOLUTION: I_c(k) = sum_i g(N-1-k-i) x(i)
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5  # wires per family, indices 0..N-1

# ---------------------------------------------------------------- Reading 1
Gab = rng.uniform(1e-5, 1e-4, (N, N))   # siemens, memristor-like range
Gbc = rng.uniform(1e-5, 1e-4, (N, N))   # Gbc[j,k] between b_j and c_k
Gac = rng.uniform(1e-5, 1e-4, (N, N))

Va = rng.uniform(-0.2, 0.2, N)          # read voltages
Vc = rng.uniform(-0.2, 0.2, N)

# Full MNA solve (all wire nodes are ideal voltage sources here; build the
# 3N x 3N conductance Laplacian and compute terminal currents I = L @ V).
def laplacian_delta(Gab, Gbc, Gac):
    L = np.zeros((3*N, 3*N))
    A, B, C = slice(0, N), slice(N, 2*N), slice(2*N, 3*N)
    L[A, B] = -Gab;   L[B, A] = -Gab.T
    L[B, C] = -Gbc;   L[C, B] = -Gbc.T
    L[A, C] = -Gac;   L[C, A] = -Gac.T
    np.fill_diagonal(L, -L.sum(axis=1))
    return L

L = laplacian_delta(Gab, Gbc, Gac)

# C1: drive a with Va, c with Vc, b at 0 V (virtual ground / TIA inputs)
V = np.concatenate([Va, np.zeros(N), Vc])
I = L @ V
I_b_measured = -I[N:2*N]                # current INTO the TIAs on b
I_b_predicted = Gab.T @ Va + Gbc @ Vc
print("C1 fused MVM  max error:", np.max(np.abs(I_b_measured - I_b_predicted)))

# C2: drive a only; b and c both at virtual ground
V = np.concatenate([Va, np.zeros(N), np.zeros(N)])
I = L @ V
err_b = np.max(np.abs(-I[N:2*N] - Gab.T @ Va))
err_c = np.max(np.abs(-I[2*N:]  - Gac.T @ Va))
print("C2 broadcast  max error (b, c):", err_b, err_c)

# ---------------------------------------------------------------- Reading 2
# Triple points: (i,j,k) with i+j+k = N-1  ->  N(N+1)/2 = 15 internal nodes
triples = [(i, j, N-1-i-j) for i in range(N) for j in range(N-i)]
print(f"\nWye lattice: {len(triples)} triple-point nodes for N={N}")

# Per-node conductances Ga, Gb, Gc (three memristors in a Y, or one
# three-terminal device).  First: random, to verify the closed form C3.
Gy = {t: rng.uniform(1e-5, 1e-4, 3) for t in triples}

def solve_wye(Gy, Va, Vb, Vc):
    """Wire voltages all driven; solve the floating internal nodes
    (each node is independent -- it connects only to the three wires),
    then return terminal currents into each wire family."""
    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(N)
    for (i, j, k), (ga, gb, gc) in Gy.items():
        Vn = (ga*Va[i] + gb*Vb[j] + gc*Vc[k]) / (ga + gb + gc)
        Ia[i] += ga*(Vn - Va[i])   # current from node into wire a_i... sign:
        Ib[j] += gb*(Vn - Vb[j])   # current delivered INTO wire (toward TIA)
        Ic[k] += gc*(Vn - Vc[k])
    return Ia, Ib, Ic

# C3: drive a with Va; b, c at virtual ground. Effective a->c weight should
# be ga*gc/(ga+gb+gc), summed over the (unique) node joining a_i and c_k.
_, Ib_m, Ic_m = solve_wye(Gy, Va, np.zeros(N), np.zeros(N))
Ic_pred = np.zeros(N)
Ib_pred = np.zeros(N)
for (i, j, k), (ga, gb, gc) in Gy.items():
    s = ga + gb + gc
    Ic_pred[k] += (ga*gc/s) * Va[i]
    Ib_pred[j] += (ga*gb/s) * Va[i]
print("C3 ratio-weight closed form  max error (c, b):",
      np.max(np.abs(Ic_m - Ic_pred)), np.max(np.abs(Ib_m - Ib_pred)))

# C4: program the effective weight to depend only on j (the b-index),
# i.e. constant along each b-line ("per-diagonal" programming).
# Then I_c(k) = sum_i g(j) x(i) with j = N-1-k-i  ->  a convolution.
kernel = np.array([2.0, 5.0, 1.0, 3.0, 4.0]) * 1e-5   # g(j), j = 0..4
Gy_conv = {}
for (i, j, k) in triples:
    # choose ga = gc = 3*kernel[j], gb -> small; then ga*gc/s ~ 1.5*kernel[j].
    # For an exact demo just pick ga=gc=g0 large and solve; simpler: set
    # ga, gc so that ga*gc/(ga+gb+gc) == kernel[j] exactly with gb tiny:
    g = kernel[j]
    Gy_conv[(i, j, k)] = np.array([2*g, 1e-12, 2*g])   # 2g*2g/4g = g
x = rng.uniform(-0.2, 0.2, N)
_, _, Ic_m = solve_wye(Gy_conv, x, np.zeros(N), np.zeros(N))
full = np.convolve(x, kernel)            # length 2N-1, index m = i + j
Ic_conv_pred = full[[N-1-k for k in range(N)]]   # m = N-1-k
print("C4 convolution-by-geometry  max error:",
      np.max(np.abs(Ic_m - Ic_conv_pred)))
print("    I_c measured :", np.array2string(Ic_m, precision=3))
print("    conv(x,g)[N-1-k]:", np.array2string(Ic_conv_pred, precision=3))

# ---------------------------------------------------------------- Linearity
# Sanity check that superposition holds for the wye lattice (it must --
# the network is linear regardless of topology).
Va1, Va2 = rng.uniform(-0.2, 0.2, N), rng.uniform(-0.2, 0.2, N)
_, _, I1 = solve_wye(Gy, Va1, np.zeros(N), np.zeros(N))
_, _, I2 = solve_wye(Gy, Va2, np.zeros(N), np.zeros(N))
_, _, I12 = solve_wye(Gy, Va1 + Va2, np.zeros(N), np.zeros(N))
print("\nSuperposition residual (must be ~0):", np.max(np.abs(I12 - I1 - I2)))
