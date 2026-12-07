"""
Tri-grid (three-line-family) memristive network: nodal analysis.

Geometry (rhombic patch, matching the sketch):
  A-lines: index i = 0..N-1   (one diagonal family)
  B-lines: index j = 0..N-1   (second diagonal family)
  C-lines: index k = i + j, k = 0..2N-2  (third family; anti-diagonals)

Node model (passive mode): at each (i,j) crossing there is an internal node u
connected to lines a_i, b_j, c_{i+j} through conductances ga, gb, gc.

Modes demonstrated:
  1. Passive, B and C held at virtual ground, drive A:
       -> simultaneous MVMs  I_b = Y_ba V_a  and  I_c = Y_ca V_a
       -> with ga*gc/(sum g) programmed as h_j (indep. of i), I_c is a
          CONVOLUTION of V_a with h (anti-diagonal gather is topological).
  2. Passive, C left floating (no TIA on C): quantify sneak/loading error.
  3. Active (gated three-terminal device, ideal multiplier):
       node injects current gamma * V_a,i * V_b,j into line c_{i+j}
       -> I_c = gamma * (V_a conv V_b): single-shot polynomial multiplication
          of two LIVE input vectors (impossible in a passive 2-family crossbar).
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5
K = 2 * N - 1  # number of C-lines on the rhombic patch

# --- random device conductances (in units of g0), one Y-triple per node ---
ga = rng.uniform(0.2, 1.0, (N, N))
gb = rng.uniform(0.2, 1.0, (N, N))
gc = rng.uniform(0.2, 1.0, (N, N))

Va = rng.uniform(-1, 1, N)  # input vector on A-lines


# ---------------------------------------------------------------- Mode 1 ---
def virtual_ground_solve(ga, gb, gc, Va):
    """B and C lines at 0 V (TIA virtual grounds). Returns (I_b, I_c)."""
    s = ga + gb + gc
    u = ga * Va[:, None] / s          # internal node voltages u_ij
    I_b = (gb * u).sum(axis=0)        # current into each b_j
    I_c = np.zeros(K)
    for i in range(N):
        for j in range(N):
            I_c[i + j] += gc[i, j] * u[i, j]
    return I_b, I_c


I_b, I_c = virtual_ground_solve(ga, gb, gc, Va)

# effective weights
W = ga * gb / (ga + gb + gc)   # Y_ba equivalent (standard MVM path)
Wc = ga * gc / (ga + gb + gc)  # weight feeding the C gather

I_b_pred = W.T @ Va
I_c_pred = np.zeros(K)
for i in range(N):
    for j in range(N):
        I_c_pred[i + j] += Wc[i, j] * Va[i]

print("Mode 1: dual simultaneous outputs from one array")
print("  max|I_b - W^T Va|          =", np.max(np.abs(I_b - I_b_pred)))
print("  max|I_c - antidiag gather| =", np.max(np.abs(I_c - I_c_pred)))

# --- convolution sub-demo: program Wc(i,j) = h_j  (replicate kernel over i) ---
h = np.array([0.5, -0.3, 0.8, 0.1, -0.6])
# choose ga=gb=1, solve gc from  gc/(2+gc) * 1 = h'_j with h' scaled positive
h_pos = h - h.min() + 0.1            # conductances must be positive
h_scaled = 0.4 * h_pos / h_pos.max() # keep gc/(2+gc) in valid range (<1)
gc_conv = 2 * h_scaled / (1 - h_scaled)
ga_c = np.ones((N, N)); gb_c = np.ones((N, N))
gc_c = np.tile(gc_conv, (N, 1))      # kernel replicated along i
_, I_c2 = virtual_ground_solve(ga_c, gb_c, gc_c, Va)
conv_ref = np.convolve(Va, h_scaled)
print("\nMode 1b: convolution readout on C-lines")
print("  max|I_c - convolve(Va, h')| =", np.max(np.abs(I_c2 - conv_ref)))


# ---------------------------------------------------------------- Mode 2 ---
# C-lines floating: full nodal analysis incl. internal nodes and C-line nodes.
# Unknowns: u_ij (N*N) and Vc_k (K).  B grounded, A driven.
nU, nC = N * N, K
M = np.zeros((nU + nC, nU + nC))
rhs = np.zeros(nU + nC)
for i in range(N):
    for j in range(N):
        n = i * N + j
        k = i + j
        s = ga[i, j] + gb[i, j] + gc[i, j]
        M[n, n] = s
        M[n, nU + k] = -gc[i, j]
        rhs[n] = ga[i, j] * Va[i]
        # KCL at floating c_k line node
        M[nU + k, nU + k] += gc[i, j]
        M[nU + k, n] -= gc[i, j]
sol = np.linalg.solve(M, rhs)
u_float = sol[:nU].reshape(N, N)
I_b_float = (gb * u_float).sum(axis=0)
err = np.linalg.norm(I_b_float - I_b) / np.linalg.norm(I_b)
print("\nMode 2: C-family floating instead of virtual-grounded")
print("  relative change in I_b (sneak/loading through C) = %.1f%%" % (100 * err))


# ---------------------------------------------------------------- Mode 3 ---
# Gated three-terminal device at each node: I into c_{i+j} = Va_i * Vb_j
Vb_in = rng.uniform(-1, 1, N)
I_c_bilinear = np.zeros(K)
for i in range(N):
    for j in range(N):
        I_c_bilinear[i + j] += Va[i] * Vb_in[j]
print("\nMode 3: gated (three-terminal) devices, two live inputs")
print("  max|I_c - convolve(Va, Vb)| =",
      np.max(np.abs(I_c_bilinear - np.convolve(Va, Vb_in))))
print("  -> single-shot polynomial multiplication p_a(x)*p_b(x)")
