"""
Tri-grid (three-line-family) crossbar analysis.

Part 1: Passive two-terminal devices, tripartite connection model.
        Verify: with b-lines held at virtual ground, the read-out current is
        I_b = Gab^T Va + Gbc Vc, *independent* of the a-c devices, and the
        same array supports three rotation modes.

Part 2: Three-terminal (gated) crosspoint devices on the triangular grid.
        The planarity constraint k = i + j forces a Hankel structure =>
        the array computes a one-shot sliding-window CORRELATION of two
        *live* voltage vectors. Verify against numpy.
"""
import numpy as np

rng = np.random.default_rng(7)

# ---------------------------------------------------------------- Part 1
print("=" * 64)
print("Part 1: passive tripartite tri-grid, ideal lines, b at virtual GND")
print("=" * 64)
n = 5
Gab = rng.uniform(0.1, 1.0, (n, n))   # device between a_i and b_j
Gbc = rng.uniform(0.1, 1.0, (n, n))   # device between b_j and c_k
Gac = rng.uniform(0.1, 1.0, (n, n))   # device between a_i and c_k
Va = rng.uniform(-1, 1, n)
Vc = rng.uniform(-1, 1, n)

def solve_full_network(Gab, Gbc, Gac, Va_src, Vb_src, Vc_src):
    """Full MNA solve, treating each line as one node. Sources force node
    voltages; returns the current each source must sink/supply.
    Node order: a0..a4, b0..b4, c0..c4. All nodes are forced here (every
    line is either driven or held by a TIA virtual ground)."""
    N = 3 * n
    Y = np.zeros((N, N))
    def stamp(p, q, g):
        Y[p, p] += g; Y[q, q] += g; Y[p, q] -= g; Y[q, p] -= g
    for i in range(n):
        for j in range(n):
            stamp(i,       n + j,   Gab[i, j])
            stamp(n + j,   2*n + i, Gbc[j, i])   # note index roles
            stamp(i,       2*n + j, Gac[i, j])
    V = np.concatenate([Va_src, Vb_src, Vc_src])
    I_into_nodes = -Y @ V          # current delivered INTO each node by net
    return I_into_nodes

I = solve_full_network(Gab, Gbc, Gac, Va, np.zeros(n), Vc)
Ib_full = I[n:2*n]                             # current into the b TIAs
Ib_pred = Gab.T @ Va + Gbc @ Vc                # claimed closed form
print("I_b  (full MNA solve):", np.round(Ib_full, 4))
print("Gab^T Va + Gbc Vc    :", np.round(Ib_pred, 4))
print("match:", np.allclose(Ib_full, Ib_pred))

# Perturb ONLY the a-c devices and re-solve: I_b should not change.
Gac2 = rng.uniform(0.1, 1.0, (n, n))
I2 = solve_full_network(Gab, Gbc, Gac2, Va, np.zeros(n), Vc)
print("I_b invariant under arbitrary change of Gac:",
      np.allclose(I2[n:2*n], Ib_full))

# Mode rotation: ground the a-family instead, drive b and c.
Vb = rng.uniform(-1, 1, n)
I3 = solve_full_network(Gab, Gbc, Gac, np.zeros(n), Vb, Vc)
Ia_full = I3[:n]
Ia_pred = Gab @ Vb + Gac @ Vc
print("Rotation mode (read a): match:", np.allclose(Ia_full, Ia_pred))

# ---------------------------------------------------------------- Part 2
print()
print("=" * 64)
print("Part 2: gated (3-terminal) crosspoints, k = i + j constraint")
print("=" * 64)
# Node (i, j) of the rhombus: a_i and b_j cross there, and the c-line
# passing through that same node is c_{i+j}. Full coverage of an n x n
# rhombus therefore needs 2n-1 c-lines.
n = 8
g0 = 1e-4                       # transconductance scale per cell
Va = rng.uniform(0.0, 1.0, n)            # drive on a-lines
Vc = rng.uniform(0.0, 1.0, 2*n - 1)      # gate voltages on c-lines

# Cell (i,j): conductance g0 * Vc[i+j] between a_i and b_j (triode-like,
# small-signal linear in the gate). b_j at virtual ground.
Ib = np.zeros(n)
for j in range(n):
    for i in range(n):
        Ib[j] += g0 * Vc[i + j] * Va[i]

# Reference: sliding-window correlation of Va against Vc
ref = g0 * np.array([Va @ Vc[j:j + n] for j in range(n)])
print("I_b (array)      :", np.round(Ib / g0, 4))
print("correlation (ref):", np.round(ref / g0, 4))
print("match:", np.allclose(Ib, ref))

# Same hardware, one operand reversed => convolution (poly multiplication).
# Array primitive: Ib[j] = sum_i Va[i] * Vc[i+j]   (correlation, lags >= 0)
# conv[j] = sum_i pa[i] pc[j-i].  Substitute i -> NA-1-i:
#   conv[j] = sum_i pa_rev[i] * pc[(i+j) - (NA-1)]
# i.e. drive a-lines with pa REVERSED, place pc on c-lines starting at
# line index k = NA-1 (zeros elsewhere), read conv[j] directly on b_j.
pa = rng.integers(1, 5, 4).astype(float)         # poly A coeffs
pc = rng.integers(1, 5, 4).astype(float)         # poly C coeffs
NA, m = len(pa), len(pa) + len(pc) - 1           # product has m coeffs
Vc_poly = np.zeros(NA - 1 + m)                   # c-lines needed
Vc_poly[NA - 1:NA - 1 + len(pc)] = pc
pa_rev = pa[::-1]
Ib2 = np.array([pa_rev @ Vc_poly[j:j + NA] for j in range(m)])
print("array conv coeffs:", Ib2)
print("np.convolve      :", np.convolve(pa, pc))
print("match:", np.allclose(Ib2, np.convolve(pa, pc)))
