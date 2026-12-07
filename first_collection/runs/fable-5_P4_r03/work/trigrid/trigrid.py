"""
Tri-grid (triangular memristor crossbar) — circuit analysis.

Geometry: three wire families
  a-lines  i = 0..N-1   (inputs, driven voltages Va_i)
  c-lines  j = 0..N-1   (inputs, driven voltages Vc_j)
  b-lines  k = 0..2N-2  (outputs, read at virtual ground through sense resistor)
Concurrency: a_i, c_j, b_k meet at one node  <=>  k = i + j.

At each node (i,j) up to three two-terminal devices (delta):
  g_ab[i,j] between a_i and b_{i+j}
  g_cb[i,j] between c_j and b_{i+j}
  g_ac[i,j] between a_i and c_j          (direct input-input coupling)

PART 1 — passive version, full nodal solve with sense resistors on b-lines.
  Claim: I_b = A @ Va + C @ Vc   (superposition; A, C banded by geometry)

PART 2 — gated version: the a-b device at node (i,j) is a 3-terminal element
  whose conductance is controlled by the c-line: g_ab[i,j] = beta * Vc_j.
  Claim: I_b[k] = beta * sum_{i+j=k} Va_i * Vc_j = beta * (Va ⊛ Vc)[k]
  i.e. the tri-grid computes the CONVOLUTION of two live input vectors
  in a single shot. Verify against np.convolve.
"""
import numpy as np

rng = np.random.default_rng(7)
N = 5
K = 2 * N - 1  # number of b-lines for the full grid (9)

# ---------------- PART 1: passive tri-grid, nodal solve ----------------
g_ab = rng.uniform(0.1, 1.0, (N, N)) * 1e-3   # siemens (memristor range ~kΩ-10kΩ)
g_cb = rng.uniform(0.1, 1.0, (N, N)) * 1e-3
g_ac = rng.uniform(0.1, 1.0, (N, N)) * 1e-3

Va = rng.uniform(-0.2, 0.2, N)
Vc = rng.uniform(-0.2, 0.2, N)
R_s = 1.0  # ohm, sense resistor (approximate virtual ground)

# Unknowns: Vb_k. KCL at each b-line:
#   sum_{i+j=k} [ g_ab(Va_i - Vb_k) + g_cb(Vc_j - Vb_k) ] = Vb_k / R_s
# (b-lines don't couple to each other directly with ideal wires -> diagonal)
Gdiag = np.zeros(K)
rhs = np.zeros(K)
for i in range(N):
    for j in range(N):
        k = i + j
        Gdiag[k] += g_ab[i, j] + g_cb[i, j]
        rhs[k] += g_ab[i, j] * Va[i] + g_cb[i, j] * Vc[j]
Vb = rhs / (Gdiag + 1.0 / R_s)
I_b_solved = Vb / R_s                      # measured output currents

# Ideal prediction: I_b = A @ Va + C @ Vc with banded A, C
A = np.zeros((K, N)); C = np.zeros((K, N))
for i in range(N):
    for j in range(N):
        A[i + j, i] += g_ab[i, j]
        C[i + j, j] += g_cb[i, j]
I_b_ideal = A @ Va + C @ Vc

print("PART 1 — passive tri-grid")
print("  max |I_solved - (A Va + C Vc)| =",
      f"{np.max(np.abs(I_b_solved - I_b_ideal)):.3e}  (A)")
print("  relative error:",
      f"{np.max(np.abs(I_b_solved - I_b_ideal)) / np.max(np.abs(I_b_ideal)):.3e}")
print("  band structure of A (nonzero pattern, rows=b-lines k, cols=a-lines i):")
for k in range(K):
    print("    k=%d  %s" % (k, "".join("x" if A[k, i] != 0 else "." for i in range(N))))

# Superposition check: drive only Va, then only Vc, sum == both driven
def solve(Va_, Vc_):
    rhs_ = np.zeros(K)
    for i in range(N):
        for j in range(N):
            k = i + j
            rhs_[k] += g_ab[i, j] * Va_[i] + g_cb[i, j] * Vc_[j]
    return (rhs_ / (Gdiag + 1.0 / R_s)) / R_s

sup = solve(Va, np.zeros(N)) + solve(np.zeros(N), Vc)
print("  superposition holds to", f"{np.max(np.abs(sup - I_b_solved)):.3e}",
      "-> passive version is strictly LINEAR (block-matrix equivalent)")

# ---------------- PART 2: gated tri-grid = one-shot convolution ----------------
print("\nPART 2 — gated tri-grid (3-terminal devices, gate = c-line)")
beta = 1e-3  # transconductance-ish scale
Va2 = rng.uniform(0.0, 0.5, N)   # signal 1
Vc2 = rng.uniform(0.0, 0.5, N)   # signal 2 (applied to the gates)

I_b_gated = np.zeros(K)
for i in range(N):
    for j in range(N):
        g = beta * Vc2[j]              # conductance controlled by third wire
        I_b_gated[i + j] += g * Va2[i]  # current into virtual-ground b-line

conv_ref = beta * np.convolve(Va2, Vc2)
print("  I_b (circuit)  :", np.array2string(I_b_gated, precision=5))
print("  beta*convolve  :", np.array2string(conv_ref, precision=5))
print("  max abs diff   :", f"{np.max(np.abs(I_b_gated - conv_ref)):.3e}")

# Polynomial-multiplication sanity check: (1+x)^2 * (1+x)^2 = (1+x)^4
pa = np.array([1, 2, 1, 0, 0], float)   # (1+x)^2 on a-lines
pc = np.array([1, 2, 1, 0, 0], float)   # (1+x)^2 on c-lines
out = np.zeros(K)
for i in range(N):
    for j in range(N):
        out[i + j] += pa[i] * pc[j]
print("  poly demo: (1+x)^2 * (1+x)^2 read off the b-lines ->", out[:5].astype(int),
      " (binomials of (1+x)^4:", np.array([1, 4, 6, 4, 1]), ")")
