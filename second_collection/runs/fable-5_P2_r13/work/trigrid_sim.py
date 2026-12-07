"""
Tri-grid (three wire families at 60 deg) -- numerical verification.

Geometry convention (matches the sketch):
  family a : lines a_0..a_{N-1}   (pink)
  family b : lines b_0..b_{N-1}   (yellow)
  family c : lines c_0..c_{2N-2}  (green, the 'diagonal' family)
  Vertex (i,j) lies on a_i, b_j and on c_k with  k = i + j   (concurrency).

Regime 1: passive two-terminal memristors pairwise at each vertex
          (devices a-b, a-c, b-c). Drive a and b, sense c through a
          finite sense resistance R_s. Claim: as R_s -> 0 (ideal TIA),
          I_c = G_ac^T V_a + G_bc^T V_b  (fused multiply-add), and the
          a-b devices do NOT corrupt the c readout.

Regime 2: three-terminal gated device at each vertex: channel a_i -> c_{i+j},
          transconductance modulated linearly by gate line b_j.
          Claim: I_c(k) = sum_{i+j=k} g_ij * x_i * y_j  -- a programmable
          CONVOLUTION of two live vectors (polynomial multiplication when
          g_ij is uniform). Reading on b instead gives correlation.
"""
import numpy as np
rng = np.random.default_rng(42)
N = 5

# ---------------- Regime 1: passive pairwise devices ----------------
Nc = 2 * N - 1
G_ab = rng.uniform(1e-6, 1e-4, (N, N))          # S, device at each vertex
G_ac = np.zeros((N, Nc)); G_bc = np.zeros((N, Nc))
for i in range(N):
    for j in range(N):
        k = i + j
        G_ac[i, k] += rng.uniform(1e-6, 1e-4)   # a_i -- c_{i+j} device
        G_bc[j, k] += rng.uniform(1e-6, 1e-4)   # b_j -- c_{i+j} device

Va = rng.uniform(-0.2, 0.2, N)
Vb = rng.uniform(-0.2, 0.2, N)

def solve_c_currents(R_sense):
    """Nodal analysis: a,b are ideal driven lines; each c line is one node
    tied to ground through R_sense (TIA input impedance)."""
    # KCL at c_k: sum_i G_ac[i,k](Va_i - Vc_k) + sum_j G_bc[j,k](Vb_j - Vc_k)
    #             = Vc_k / R_sense
    diag = G_ac.sum(axis=0) + G_bc.sum(axis=0) + 1.0 / R_sense
    rhs = G_ac.T @ Va + G_bc.T @ Vb
    Vc = rhs / diag
    return Vc / R_sense          # current into the TIA

I_ideal = G_ac.T @ Va + G_bc.T @ Vb
for Rs in [1e3, 1e1, 1e-2]:
    I = solve_c_currents(Rs)
    err = np.max(np.abs(I - I_ideal)) / np.max(np.abs(I_ideal))
    print(f"Regime 1: R_sense = {Rs:8.2e} ohm   max rel. error vs "
          f"G_ac^T Va + G_bc^T Vb : {err:.2e}")
print("  (a-b devices never enter the c-node KCL -> no sneak corruption,")
print("   they only load the a/b drivers.)\n")

# ---------------- Regime 2: gated three-terminal devices ----------------
x = rng.uniform(-1, 1, N)        # live signal on family a
y = rng.uniform(-1, 1, N)        # live signal on family b (gates)
g = rng.uniform(0.5, 1.5, (N, N))  # programmed transconductance weights

# circuit-level sum: device at vertex (i,j) injects g_ij * x_i * y_j into c_{i+j}
I_c = np.zeros(Nc)
for i in range(N):
    for j in range(N):
        I_c[i + j] += g[i, j] * x[i] * y[j]

conv = np.convolve(x, y)                    # uniform-g reference
I_c_uniform = np.zeros(Nc)
for i in range(N):
    for j in range(N):
        I_c_uniform[i + j] += x[i] * y[j]

print("Regime 2: uniform g -> I_c vs np.convolve(x,y): max |diff| =",
      f"{np.max(np.abs(I_c_uniform - conv)):.2e}")

# reading on family b instead (channel a->b gated by c carrying signal z):
z = rng.uniform(-1, 1, Nc)
I_b = np.zeros(N)
for i in range(N):
    for j in range(N):
        I_b[j] += x[i] * z[i + j]
corr = np.correlate(z, x, mode='valid')     # cross-correlation
print("Regime 2: read on b          vs np.correlate(z,x): max |diff| =",
      f"{np.max(np.abs(I_b - corr)):.2e}")

# polynomial multiplication check
px = np.array([1., 2., 0., -1., 3.])        # 1 + 2t - t^3 + 3t^4
py = np.array([2., -1., 1., 0., 1.])
I_poly = np.zeros(Nc)
for i in range(N):
    for j in range(N):
        I_poly[i + j] += px[i] * py[j]
print("Regime 2: polynomial product coeffs match:",
      np.allclose(I_poly, np.convolve(px, py)))
print("          coefficients read off the c-lines:", I_poly)
