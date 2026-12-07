"""
Tri-grid (triangular memristor crossbar) — numerical verification.

Geometry: three wire families a_i, b_j, c_k. Triple intersection points
at (i,j,k) with i+j+k = N, i,j,k >= 0  (triangular-coordinate lines).

Tests:
 1. Delta reading (3 independent memristors per vertex):
    - Mode 1: drive A, ground B & C  ->  I_b = G^BA V_a, I_c = G^CA V_a
    - Mode 2: drive A & B, ground C  ->  I_c = G^CA V_a + G^CB V_b (exact?)
    - Sneak check: drive A, read B, leave C *floating* -> quantify error
 2. Y reading (3-terminal star per vertex): solve full KCL with internal
    nodes, check effective matrix  G^BA_ji = g_a g_b / (g_a+g_b+g_c).
 3. Gated-junction reading: I_ck = gamma * sum_{i+j=N-k} Va_i Vb_j
    -> compare against numpy.convolve (polynomial product).
"""
import numpy as np

rng = np.random.default_rng(7)
N = 6                      # lines indexed 0..N per family
L = N + 1                  # number of lines per family
verts = [(i, j, N - i - j) for i in range(L) for j in range(L) if N - i - j >= 0]
print(f"{L} lines/family, {len(verts)} triple-point vertices\n")

# ---------------------------------------------------------------- Delta model
# independent conductances per vertex (mS-ish scale)
g_ab = {v: rng.uniform(0.1, 1.0) for v in verts}
g_bc = {v: rng.uniform(0.1, 1.0) for v in verts}
g_ca = {v: rng.uniform(0.1, 1.0) for v in verts}

# effective matrices (note triangular support: device exists iff i+j<=N)
G_BA = np.zeros((L, L)); G_CA = np.zeros((L, L)); G_CB = np.zeros((L, L))
for (i, j, k) in verts:
    G_BA[j, i] = g_ab[(i, j, k)]
    G_CA[k, i] = g_ca[(i, j, k)]
    G_CB[k, j] = g_bc[(i, j, k)]

Va = rng.uniform(-0.2, 0.2, L)        # read voltages (below write threshold)
Vb = rng.uniform(-0.2, 0.2, L)

# Mode 1: drive A; B,C at virtual ground. Currents are direct sums (no free nodes).
Ib = G_BA @ Va
Ic = G_CA @ Va
print("Mode 1 (drive A, read B & C): I_b = G^BA Va and I_c = G^CA Va  [by construction]")
print("   -> two MVMs, one input vector, simultaneously.\n")

# Mode 2: drive A and B, read C.
Ic2 = G_CA @ Va + G_CB @ Vb
# physically: current into c_k = sum over its vertices of g_ca*Va_i + g_bc*Vb_j
Ic2_phys = np.zeros(L)
for (i, j, k) in verts:
    Ic2_phys[k] += g_ca[(i, j, k)] * Va[i] + g_bc[(i, j, k)] * Vb[j]
print("Mode 2 (drive A & B, read C):  max |I_c - (G^CA Va + G^CB Vb)| =",
      f"{np.abs(Ic2_phys - Ic2).max():.3e}")
print("   (A<->B devices carry source-to-source current only; outputs exact)\n")

# Sneak-path test: drive A, read B, family C left FLOATING (unknown Vc).
# KCL on each floating c_k:  sum_a g_ca (Vc_k - Va_i) + sum_b g_bc (Vc_k - 0) = 0
A_mat = np.zeros((L, L)); rhs = np.zeros(L)
for (i, j, k) in verts:
    A_mat[k, k] += g_ca[(i, j, k)] + g_bc[(i, j, k)]
    rhs[k]      += g_ca[(i, j, k)] * Va[i]
Vc_float = np.linalg.solve(A_mat, rhs)
Ib_float = np.zeros(L)
for (i, j, k) in verts:
    Ib_float[j] += g_ab[(i, j, k)] * Va[i] + g_bc[(i, j, k)] * Vc_float[k]
err = np.linalg.norm(Ib_float - Ib) / np.linalg.norm(Ib)
print(f"Sneak test (C floating instead of clamped): relative error in I_b = {err:.1%}")
print("   -> design rule: the unused family must be clamped to virtual ground.\n")

# -------------------------------------------------------------------- Y model
# one 3-terminal star per vertex; internal node u. Full KCL solve.
ga = {v: rng.uniform(0.1, 1.0) for v in verts}
gb = {v: rng.uniform(0.1, 1.0) for v in verts}
gc = {v: rng.uniform(0.1, 1.0) for v in verts}
# drive A, ground B & C; internal node: u = ga*Va_i / (ga+gb+gc)
Ib_Y = np.zeros(L)
for (i, j, k) in verts:
    u = ga[(i, j, k)] * Va[i] / (ga[(i, j, k)] + gb[(i, j, k)] + gc[(i, j, k)])
    Ib_Y[j] += gb[(i, j, k)] * u
G_BA_Y = np.zeros((L, L))
for (i, j, k) in verts:
    s = ga[(i, j, k)] + gb[(i, j, k)] + gc[(i, j, k)]
    G_BA_Y[j, i] = ga[(i, j, k)] * gb[(i, j, k)] / s
print("Y-junction model: max |I_b - G^BA_eff Va| =",
      f"{np.abs(Ib_Y - G_BA_Y @ Va).max():.3e}")
print("   with G^BA_eff[j,i] = ga*gb/(ga+gb+gc): 3 params serve 3 matrix entries")
print("   -> matrices become *coupled* (parameter sharing) in the Y reading.\n")

# ------------------------------------------------------- gated junction model
# vertex current into c_k:  gamma * Vb_j * Va_i   (Vc at virtual ground)
gamma = 1.0
x = rng.uniform(-1, 1, L)   # live signal on A
y = rng.uniform(-1, 1, L)   # live signal on B
Ic_gated = np.zeros(L)
for (i, j, k) in verts:
    Ic_gated[k] += gamma * x[i] * y[j]
conv = np.convolve(x, y)          # length 2L-1, conv[m] = sum_{i+j=m} x_i y_j
expected = conv[N - np.arange(L)]  # I_ck picks out m = N-k
print("Gated-junction mode: max |I_c - (x*y)[N-k]| =",
      f"{np.abs(Ic_gated - expected).max():.3e}")
print("   -> the tri-grid computes the CONVOLUTION of two live inputs,")
print("      one shot, zero weight writes. (i+j+k=N does the work.)")
