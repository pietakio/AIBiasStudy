"""Sanity checks for the tri-grid (three wire families at 60 degrees) idea.

Indexing follows the sketch: node R_ij sits on wires a_i and b_j, and the
c wire through it has index k = i - j + 2 (so c0 passes R02, R13, R24 and
c4 passes R20, R31, R42).  Only nodes with 0 <= k <= 4 are triple points.
"""
import numpy as np

rng = np.random.default_rng(0)
n = 5
off = (n - 1) // 2
nodes = [(i, j, i - j + off) for i in range(n) for j in range(n) if 0 <= i - j + off < n]
print(f"triple points: {len(nodes)} of {n*n} a-b crossings (formula (3n^2+1)/4 = {(3*n*n+1)//4})")

A, B, C = 0, n, 2 * n            # terminal offsets in the 3n-vector [Va, Vb, Vc]


def laplacian_delta(gab, gbc, gca):
    """Three independent two-terminal devices per triple point."""
    L = np.zeros((3 * n, 3 * n))
    for (i, j, k) in nodes:
        for p, q, g in ((A + i, B + j, gab[i, j]), (B + j, C + k, gbc[i, j]), (C + k, A + i, gca[i, j])):
            L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g
    return L


def currents_star(ga, gb, gc, V):
    """One floating junction per triple point with a resistive leg to each wire.
    Solved by brute-force nodal analysis (no Y-Delta shortcut)."""
    I = np.zeros(3 * n)
    for (i, j, k) in nodes:
        g = np.array([ga[i, j], gb[i, j], gc[i, j]])
        t = np.array([A + i, B + j, C + k])
        vmid = g @ V[t] / g.sum()          # KCL at the floating junction
        I[t] += g * (V[t] - vmid)
    return I


# ---- 1. passive star == passive delta (so both are just I = L V) -------------
ga, gb, gc = (rng.uniform(0.1, 1.0, (n, n)) for _ in range(3))
s = ga + gb + gc
L = laplacian_delta(ga * gb / s, gb * gc / s, gc * ga / s)
V = rng.normal(size=3 * n)
print("star vs Y-Delta-equivalent delta, max |dI|:", np.abs(currents_star(ga, gb, gc, V) - L @ V).max())

# superposition: no a*b cross term can exist in any passive linear version
Va = np.r_[rng.normal(size=n), np.zeros(2 * n)]
Vb = np.r_[np.zeros(n), rng.normal(size=n), np.zeros(n)]
cross = L @ (Va + Vb) - L @ Va - L @ Vb
print("cross term I(a+b) - I(a) - I(b), max:", np.abs(cross).max())

# band structure of the a-b block
Gab = -L[A:A + n, B:B + n]
print("support of G_ab (banded, |i-j| <= 2):\n", (Gab > 0).astype(int))

# ---- 2. floating middle family: Kron reduction (Schur complement) ------------
keep = np.r_[A:A + n, C:C + n]
flt = np.r_[B:B + n]
Lred = L[np.ix_(keep, keep)] - L[np.ix_(keep, flt)] @ np.linalg.solve(L[np.ix_(flt, flt)], L[np.ix_(flt, keep)])
Vk = rng.normal(size=2 * n)
Vfull = np.zeros(3 * n); Vfull[keep] = Vk
Vfull[flt] = -np.linalg.solve(L[np.ix_(flt, flt)], L[np.ix_(flt, keep)] @ Vk)
print("floating-b network vs Schur complement, max |dI|:", np.abs((L @ Vfull)[keep] - Lred @ Vk).max(),
      "| b currents:", np.abs((L @ Vfull)[flt]).max())

# ---- 3. multiplicative node: I_node = W_ij * a_i * b_j dumped onto c_k -------
a, b = rng.normal(size=n), rng.normal(size=n)
W = np.ones((n, n))
Ic = np.zeros(n)
for (i, j, k) in nodes:
    Ic[k] += W[i, j] * a[i] * b[j]
ref = np.correlate(a, b, mode="full")[(n - 1) - off:(n - 1) + off + 1]
print("gated tri-grid output :", np.round(Ic, 4))
print("np.correlate lags -2..2:", np.round(ref, 4))

# full coverage needs 2n-1 c wires; flipping b's order turns correlation into convolution
Ic_full = np.zeros(2 * n - 1)
for i in range(n):
    for j in range(n):
        Ic_full[i + j] += a[i] * b[j]          # k = i + j when b is indexed in reverse
print("full-coverage (2n-1 c wires) == polynomial product:", np.allclose(Ic_full, np.convolve(a, b)))

# ---- 4. a purely two-terminal route to the product: square-law leg on a star -
# junction sits at (a_i + b_j)/2 with c at virtual ground; leg to c conducts ~ v^2
quad = np.zeros(n); sq_a = np.zeros(n); sq_b = np.zeros(n)
for (i, j, k) in nodes:
    quad[k] += ((a[i] + b[j]) / 2) ** 2
    sq_a[k] += a[i] ** 2 / 4
    sq_b[k] += b[j] ** 2 / 4
print("square-law star, after removing a^2 and b^2 terms == corr/2:", np.allclose(quad - sq_a - sq_b, ref / 2))
