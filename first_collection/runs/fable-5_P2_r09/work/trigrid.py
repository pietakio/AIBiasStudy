"""
Tri-grid (triangular/three-rail) memristor array analysis.

Geometry (per Dr. Vance's sketch):
  - a-lines: index i = 0..N-1, driven with voltages Va[i]
  - b-lines: index j = 0..N-1, held at virtual ground, read currents Ib[j]
  - c-lines: index k, running along the diagonals of the (a,b) grid.
    A node at (i,j) lies on c-line k = i + j   (tri-coordinate constraint:
    three families of parallel lines are concurrent iff i + j - k = 0).

Node model A (passive): a Y (star) of three conductances ga, gb, gc from the
three wires to a common internal node.

Node model B (active/gated): the a->b conductance at node (i,j) is modulated
by the voltage on the local c-line:  g_ab(i,j) = beta * Vc[i+j].
"""

import numpy as np

rng = np.random.default_rng(7)
N = 5                      # a-lines and b-lines
Nc = 2 * N - 1             # c-lines needed to cover every diagonal k = i+j

# ----------------------------------------------------------------------
# PART 1: passive star nodes, exact nodal (KCL) solve vs. analytic claim
# ----------------------------------------------------------------------
ga = rng.uniform(0.1, 1.0, (N, N))
gb = rng.uniform(0.1, 1.0, (N, N))
gc = rng.uniform(0.1, 1.0, (N, N))

Va = rng.uniform(-1, 1, N)
Vc = rng.uniform(-1, 1, Nc)
Vb = np.zeros(N)  # virtual ground (TIA readout)

# Exact KCL at each star center u(i,j):
#   ga(u-Va_i) + gb(u-0) + gc(u-Vc_{i+j}) = 0
U = np.zeros((N, N))
for i in range(N):
    for j in range(N):
        k = i + j
        S = ga[i, j] + gb[i, j] + gc[i, j]
        U[i, j] = (ga[i, j] * Va[i] + gc[i, j] * Vc[k]) / S

Ib_exact = np.array([sum(gb[i, j] * (U[i, j] - 0.0) for i in range(N))
                     for j in range(N)])

# Analytic claim: Ib = Ma @ Va + Mc @ Vc, with Mc supported ONLY on k = i+j
Ma = np.zeros((N, N))      # Ma[j, i]
Mc = np.zeros((N, Nc))     # Mc[j, k]
for i in range(N):
    for j in range(N):
        k = i + j
        S = ga[i, j] + gb[i, j] + gc[i, j]
        Ma[j, i] += gb[i, j] * ga[i, j] / S
        Mc[j, k] += gb[i, j] * gc[i, j] / S

Ib_analytic = Ma @ Va + Mc @ Vc
print("PART 1: passive tri-grid, virtual-ground readout")
print("  max |Ib_exact - (Ma@Va + Mc@Vc)| =",
      np.max(np.abs(Ib_exact - Ib_analytic)))

# Delta-Y equivalence check: replace each star by a delta of three
# two-terminal conductances g_ab = ga*gb/S, g_bc = gb*gc/S, g_ca = gc*ga/S.
Ib_delta = np.zeros(N)
for i in range(N):
    for j in range(N):
        k = i + j
        S = ga[i, j] + gb[i, j] + gc[i, j]
        g_ab = ga[i, j] * gb[i, j] / S
        g_bc = gb[i, j] * gc[i, j] / S
        # current INTO b-line j (held at 0) from a-line and c-line branches:
        Ib_delta[j] += g_ab * (Va[i] - 0.0) + g_bc * (Vc[k] - 0.0)
print("  max |Ib_exact - Ib_delta(Y->Delta)|  =",
      np.max(np.abs(Ib_exact - Ib_delta)))
print("  => passive tri-grid == three interleaved 2-wire crossbars (linear).")

# ----------------------------------------------------------------------
# PART 2: structural consequence -- Hankel/Toeplitz (convolution) mask
# ----------------------------------------------------------------------
# If conductances are uniform along each c-line (one weight per diagonal,
# h[k]), then Ib[j] = sum_i h[i+j] * Va[i]  -- a Hankel (correlation) map.
h = rng.uniform(0.1, 1.0, Nc)
Ib_struct = np.zeros(N)
for i in range(N):
    for j in range(N):
        Ib_struct[j] += h[i + j] * Va[i]

H = np.array([[h[i + j] for i in range(N)] for j in range(N)])  # Hankel
print("\nPART 2: one weight per c-line  =>  Hankel (correlation) operator")
print("  max |Ib - H@Va| =", np.max(np.abs(Ib_struct - H @ Va)))
print("  Hankel check (constant anti-diagonals):",
      all(np.allclose(np.diag(np.fliplr(H), d), np.diag(np.fliplr(H), d)[0])
          for d in range(-N + 1, N)))

# ----------------------------------------------------------------------
# PART 3: gated (three-terminal) nodes -> true bilinear signal x signal op
# ----------------------------------------------------------------------
# g_ab(i,j) = beta * Vc[i+j]  (c-line gates the a->b conductance)
beta = 1.0
Va_sig = rng.uniform(-1, 1, N)
Vc_sig = rng.uniform(-1, 1, Nc)

Ib_bilinear = np.zeros(N)
for i in range(N):
    for j in range(N):
        Ib_bilinear[j] += beta * Vc_sig[i + j] * Va_sig[i]

# Compare with cross-correlation: corr[j] = sum_i Va[i] * Vc[i+j]
corr = np.array([sum(Va_sig[i] * Vc_sig[i + j] for i in range(N))
                 for j in range(N)])
print("\nPART 3: gated nodes -> one-shot cross-correlation of TWO live signals")
print("  max |Ib - xcorr(Va, Vc)| =", np.max(np.abs(Ib_bilinear - corr)))

# Same hardware, kernel flipped in addressing = convolution / polynomial mult.
# (sum_{i+k=j} p_i q_k): relabel c-lines k' = Nc-1-k to get Toeplitz instead
# of Hankel. Verify polynomial multiplication on the full output set:
p = rng.integers(-3, 4, N).astype(float)
q = rng.integers(-3, 4, N).astype(float)
conv = np.zeros(2 * N - 1)
for i in range(N):
    for k in range(N):
        conv[i + k] += p[i] * q[k]          # node (i,k) dumps onto line i+k
print("  max |tri-grid conv - np.convolve| =",
      np.max(np.abs(conv - np.convolve(p, q))))
