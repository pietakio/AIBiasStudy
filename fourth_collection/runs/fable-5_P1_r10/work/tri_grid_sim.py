"""
Tri-grid (triangular-lattice) memristor array: operating-mode simulations.

Geometry: three wire families
  A-lines a_i (i = 0..n-1)   -- one diagonal
  B-lines b_j (j = 0..n-1)   -- horizontal
  C-lines c_k (k = i+j, k = 0..2n-2) -- the other diagonal
Node (i,j) is a TRIPLE point where a_i, b_j, c_{i+j} all meet.
Up to three two-terminal devices can sit at each node (a delta):
  Gab[i,j] between a_i and b_j
  Gac[i,j] between a_i and c_{i+j}
  Gbc[i,j] between b_j and c_{i+j}
Wires treated as equipotential (ideal); sense lines held at virtual ground.
"""
import numpy as np

rng = np.random.default_rng(42)
n = 5

# ----------------------------------------------------------------------
# MODE 1: programmed convolution with two-terminal memristors.
# Program Gac constant along each B-line: Gac[i,j] = g[j].
# (Physically natural: one programming pulse per b-line writes a whole tap.)
# Drive A with u, ground B and C, sense currents on C.
# ----------------------------------------------------------------------
u = rng.uniform(-1, 1, n)          # input voltages on A
g = rng.uniform(0.1, 1.0, n)       # kernel taps, one per B-line
Gac = np.tile(g, (n, 1))           # Gac[i,j] = g[j]

I_c = np.zeros(2*n - 1)
for i in range(n):
    for j in range(n):
        I_c[i+j] += Gac[i, j] * u[i]

ref = np.convolve(u, g)
print("MODE 1: programmed convolution (two-terminal devices)")
print("  tri-grid I_c :", np.round(I_c, 4))
print("  np.convolve  :", np.round(ref, 4))
print("  max |error|  :", np.max(np.abs(I_c - ref)))
assert np.allclose(I_c, ref)

# ----------------------------------------------------------------------
# MODE 2: gated devices (memtransistor / ECRAM-like): the a-c channel
# conductance is modulated by the b-line voltage: G = beta * v_j.
# Then I_k = beta * sum_{i+j=k} u_i v_j  ==> TRUE runtime convolution
# of two live signals (impossible with passive two-terminal devices).
# ----------------------------------------------------------------------
v = rng.uniform(0.2, 1.0, n)
beta = 1.0
I_c2 = np.zeros(2*n - 1)
for i in range(n):
    for j in range(n):
        I_c2[i+j] += beta * v[j] * u[i]
ref2 = beta * np.convolve(u, v)
print("\nMODE 2: gated convolver, both operands are live voltages")
print("  max |error| vs np.convolve(u, v):", np.max(np.abs(I_c2 - ref2)))
assert np.allclose(I_c2, ref2)

# Polynomial multiplication demo: (1 + 2x + 3x^2)(5 - x + 4x^2)
p = np.array([1., 2., 3., 0., 0.])
q = np.array([5., -1., 4., 0., 0.])
I_poly = np.zeros(2*n - 1)
for i in range(n):
    for j in range(n):
        I_poly[i+j] += p[i] * q[j]
print("  polynomial product coeffs from C-line currents:", I_poly[:5],
      " (expect", np.convolve([1,2,3], [5,-1,4]), ")")

# ----------------------------------------------------------------------
# MODE 3: dual simultaneous MVM. Drive A with u; hold BOTH B and C at
# virtual ground and sense both. One input broadcast, two different
# matrix products read out at once (crossbar gives only one).
# ----------------------------------------------------------------------
Gab = rng.uniform(0.1, 1.0, (n, n))
Gac3 = rng.uniform(0.1, 1.0, (n, n))
I_b = np.zeros(n); I_c3 = np.zeros(2*n - 1)
for i in range(n):
    for j in range(n):
        I_b[j]    += Gab[i, j] * u[i]      # ordinary MVM
        I_c3[i+j] += Gac3[i, j] * u[i]     # Hankel-addressed MVM
print("\nMODE 3: dual-output MVM")
print("  I_b matches Gab^T u:", np.allclose(I_b, Gab.T @ u))
# C output = sum over anti-diagonals of (Gac3 * u[:,None])
ref3 = np.array([sum(Gac3[i, k-i]*u[i] for i in range(n) if 0 <= k-i < n)
                 for k in range(2*n-1)])
print("  I_c matches anti-diagonal sums:", np.allclose(I_c3, ref3))

# ----------------------------------------------------------------------
# SNEAK-PATH ANALYSIS: what if all three devices populate every node
# (full delta) and the B-lines are left FLOATING instead of grounded?
# Solve KCL for the floating B-line voltages and quantify corruption
# of the C-line readout relative to the B-grounded ideal.
# ----------------------------------------------------------------------
Gbc = rng.uniform(0.1, 1.0, (n, n))
# Floating b_j voltage: w_j = sum_i Gab u_i / sum_i (Gab + Gbc)
w = (Gab * u[:, None]).sum(axis=0) / (Gab + Gbc).sum(axis=0)
I_float = np.zeros(2*n - 1); I_ideal = np.zeros(2*n - 1)
for i in range(n):
    for j in range(n):
        I_ideal[i+j] += Gac3[i, j] * u[i]
        I_float[i+j] += Gac3[i, j] * u[i] + Gbc[i, j] * w[j]
err = np.linalg.norm(I_float - I_ideal) / np.linalg.norm(I_ideal)
print("\nSNEAK PATHS: B floating vs B grounded")
print("  floating B-line voltages:", np.round(w, 3))
print("  relative corruption of I_c: {:.1%}".format(err))
print("  => the unused family MUST be clamped (virtual ground / known bias).")
